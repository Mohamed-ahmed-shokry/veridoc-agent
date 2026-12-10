# 0060: Historical credit window consistency verification

## Status

Accepted

## Context

Veridoc checks stated payment terms against due dates (`check_payment_terms_due_date`, ADR 0035), exact string consistency of `payment_terms` (`check_payment_terms`), and the absolute 365-day ceiling (`check_excessive_due_date_window`, ADR 0036). However, when a vendor's invoices omit `payment_terms` or use unparseable wording, and an incoming invoice compresses the credit window `due_date - invoice_date` (for example, 5 days instead of a consistent 30-day history — a classic urgent-payment pressure pattern) or extends it unexpectedly (for example, 90 days instead of 30 days), no deterministic rule currently flags the shift.

## Decision

1. **New Finding Type**: Add `historical_credit_window_mismatch` to `FindingType` in `veridoc.verification.models`.
2. **Credit Window Derivation & Tolerance**: Define `CREDIT_WINDOW_TOLERANCE_DAYS = 3` and `_derive_credit_window_days(invoice_date, due_date)` in `veridoc.verification.field_history`, returning `(due_date - invoice_date).days` when both dates are present and `due_date >= invoice_date`, or `None` otherwise (inverted dates are already handled by `invoice_date_after_due_date`).
3. **Exclusion Paths**: Implement `check_historical_credit_window(invoice, history, *, tolerance_days=CREDIT_WINDOW_TOLERANCE_DAYS)`. Raise `ValueError` for negative `tolerance_days`. Emit `[]` when `invoice.currency` is absent, when the incoming invoice has no valid non-negative credit window, when fewer than `MINIMUM_HISTORY_SAMPLE_SIZE` (3) same-currency historical invoices have valid non-negative credit windows, when historical windows vary by more than `tolerance_days` (`max - min > tolerance_days`), or when `abs(observed_days - expected_days) <= tolerance_days` (where `expected_days` is the mean of historical windows rounded via `Decimal` `ROUND_HALF_UP`).
4. **Directional Severity**: Emit one `historical_credit_window_mismatch` finding with `severity="high"` when `observed_days < expected_days` (accelerated due date) and `severity="medium"` when `observed_days > expected_days` (extended due date), matching ADR 0035's risk asymmetry. Populate `comparison_source="vendor_history"`, `historical_sample_size`, formatted day strings for `observed_value`/`expected_value`, and structured `details` (`field="due_date"`, `currency`, `observed_credit_window_days`, `expected_credit_window_days`, `discrepancy_days`, `tolerance_days`, `is_accelerated`).
5. **Service Integration**: Invoke `check_historical_credit_window(invoice, history)` in `VerificationService.verify()` immediately after `check_payment_terms(invoice, history)`, routing credit-window anomalies to `review_required`.

## Alternatives Considered

- **Exact day equality (`tolerance_days = 0`)**: Rejected because standard weekend business-day rolls (+1/+2 days) and 28/30/31-day calendar-month billing naturally shift credit windows by up to 3 days.
- **Uniform `medium` severity for both directions**: Rejected because sudden due-date acceleration (shortening Net 30 to Net 5) is a stronger fraud/urgency indicator than an extended credit window, consistent with ADR 0035.

## Consequences

- **Positive**: Closes the unstated-terms due-date acceleration and credit-window drift gap for vendors with consistent billing intervals.
- **Neutral**: Variable-terms vendors, low-history vendors, and invoices omitting dates pass without false positives.
- **Negative**: None; pure deterministic function over already-loaded vendor history with zero schema changes.
