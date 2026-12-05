# 0059: Historical purchase-order presence consistency verification

## Status

Accepted

## Context

Veridoc enforces comprehensive purchase-order reconciliation (`check_purchase_order`, `check_purchase_order_ceiling`, cumulative line-item quantity ceilings, normalized PO matching, and derived unit-price reconciliation) whenever an incoming invoice supplies `purchase_order_number`. However, if a vendor whose prior same-currency invoices always reference a purchase order submits an invoice omitting `purchase_order_number` (either intentionally to bypass PO authorization checks or due to an OCR extraction miss), every PO reconciliation rule skips and the invoice can receive an unearned `clear` verdict.

## Decision

1. **Reuse `missing_historical_field` Finding Type**: Emit `finding_type="missing_historical_field"` (already defined in `veridoc.verification.models` and used by `check_payment_terms`) with `severity="medium"`, `comparison_source="vendor_history"`, `historical_sample_size`, `observed_value=None`, `expected_value="purchase_order_number"`, and `details={"field": "purchase_order_number", "currency": invoice.currency}`.
2. **Strict Unanimity Guard**: Implement `check_historical_purchase_order_presence(invoice, history)` in `veridoc.verification.field_history`. Emit `[]` when `invoice.currency` is absent, when `invoice.purchase_order_number` is present and non-blank, when fewer than `MINIMUM_HISTORY_SAMPLE_SIZE` (3) comparable same-currency historical invoices exist, or when any comparable historical invoice omits a non-blank `purchase_order_number`.
3. **Service Integration**: Invoke `check_historical_purchase_order_presence(invoice, history)` in `VerificationService.verify()` immediately after `check_payment_terms(invoice, history)`, routing PO omissions on PO-consistent vendors to `review_required`.

## Alternatives Considered

- **Introduce a new `FindingType` (e.g., `missing_historical_purchase_order`)**: Rejected because `missing_historical_field` already models the exact domain concept (`details["field"]` distinguishes `payment_terms` vs `purchase_order_number`).
- **Use a majority threshold (e.g., >= 80% of prior invoices) instead of 100% unanimity**: Rejected because vendors that legitimately mix PO and non-PO invoices (e.g., recurring retainers plus PO-backed hardware orders) would suffer false positives under a fractional threshold.

## Consequences

- **Positive**: Closes the PO-omission bypass vector for suppliers with established PO-only billing history.
- **Neutral**: Mixed PO/non-PO vendors and low-history vendors pass without false positives; existing `missing_historical_field` consumers handle the finding with zero schema changes.
- **Negative**: None; pure function over already-loaded vendor history.
