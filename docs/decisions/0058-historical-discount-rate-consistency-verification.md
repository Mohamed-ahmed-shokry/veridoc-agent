# 0058: Historical effective discount rate consistency verification

## Status

Accepted

## Context

Veridoc validates discount monetary bounds (`0 <= discount <= subtotal`, ADR 0033) and historical effective tax rate consistency (ADR 0053). However, when a supplier consistently grants a fixed contractual discount across prior invoices (for example, a 10% volume rebate) and an incoming invoice silently drops the discount to 0% or jumps to an unusual rate while still balancing `subtotal + tax - discount == total` and remaining within 3-sigma of historical grand totals, no deterministic rule currently flags the discount-rate shift.

## Decision

1. **New Finding Type**: Add `historical_discount_rate_mismatch` to `FindingType` in `veridoc.verification.models`.
2. **Exact Decimal Ratio & Tolerance**: Define `DISCOUNT_RATE_TOLERANCE = Decimal("0.005")` (0.5 percentage points) and `DISCOUNT_RATE_PRECISION = Decimal("0.0001")` in `veridoc.verification.field_history`, computing effective discount rate as `(discount / subtotal).quantize(DISCOUNT_RATE_PRECISION)` for `subtotal > 0` and `0 <= discount <= subtotal`.
3. **Exclusion Paths**: Emit `[]` when `invoice.currency`, `invoice.subtotal`, or `invoice.discount` is absent, when `subtotal <= 0`, `discount < 0`, or `discount > subtotal`, when fewer than `MINIMUM_HISTORY_SAMPLE_SIZE` (3) same-currency historical invoices have valid discount rates, when historical rates vary by more than `tolerance` (`max - min > tolerance`), or when `abs(observed_rate - expected_rate) <= tolerance`.
4. **Triggering Path**: Emit one `medium`-severity `historical_discount_rate_mismatch` finding with `comparison_source="vendor_history"`, `historical_sample_size`, formatted percentage `observed_value` / `expected_value`, and structured `details` (`field="discount"`, `currency`, `observed_discount_rate`, `expected_discount_rate`, `tolerance`).
5. **Service Integration**: Invoke `check_historical_discount_rate(invoice, history)` in `VerificationService.verify()` immediately after `check_historical_tax_rate(invoice, history)`, routing discount-rate anomalies to `review_required`.

## Alternatives Considered

- **Exact equality (`tolerance = 0`)**: Rejected because standard two-decimal currency rounding introduces minor effective-rate variance on smaller subtotals.
- **Flagging mixed-discount vendors via z-score**: Rejected because suppliers running occasional promotional discounts legitimately exhibit variable discount rates and are better left unflagged unless their history is consistently single-rate.

## Consequences

- **Positive**: Dropped contractual rebates and unexpected discount-rate shifts for consistent-discount vendors are deterministically flagged for human review.
- **Neutral**: Variable-discount vendors, low-history vendors, and invoices omitting `discount` pass without false positives.
- **Negative**: None; pure `Decimal` function over already-loaded vendor history with zero schema changes.
