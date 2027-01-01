# 0065: Normalized historical payment-terms consistency

## Status

Accepted

## Context

`check_payment_terms()` in `veridoc.verification.field_history` checks whether a vendor's invoice `payment_terms` match a consistent historical baseline. Unlike `check_historical_currency()`, `normalize_invoice_number()`, and `normalize_purchase_order_number()`, it compares raw strings directly (`len(set(historical_terms)) != 1` and `invoice.payment_terms == expected_terms`).

This creates three deterministic defects on realistic OCR output:
1. **False positives**: `"net  30"` or `" Net 30 "` against uniform `"Net 30"` history emits a spurious `medium`-severity `payment_terms_changed` finding.
2. **False negatives**: History containing formatting variants such as `["Net 30", "net 30", "Net  30"]` appears inconsistent (`len(set(...)) == 3`), suppressing the rule and missing genuine changes such as `"Due on receipt"`.
3. **Blank-value misclassification**: Whitespace-only strings (`"   "`) are treated as valid observations instead of absent values.

## Decision

1. **Pure Normalization Helper**: Add `_normalize_payment_terms(raw_value: str | None) -> str | None` in `veridoc.verification.field_history`. It returns `None` for `None` or whitespace-only strings, and otherwise returns `" ".join(raw_value.split()).casefold()`.
2. **Consistent Application**: Use `_normalize_payment_terms()` when collecting historical payment terms, checking baseline consistency across normalized values, detecting missing current values (`missing_historical_field`), comparing the current invoice against the baseline, and deciding whether `_insufficient_history()` should emit a finding.
3. **Display Value Preservation**: Preserve the first historical entry's whitespace-collapsed display text (`" ".join(raw.split())`) as `expected_value`, keeping existing uniform-history findings byte-for-byte identical.

## Alternatives Considered

- **Natural-language synonym normalization (e.g., `"Net 30"` == `"30 days"`)**: Rejected as overly speculative for this phase; existing `payment_terms.py` handles explicit term parsing separately.
- **Rewriting `payment_terms` at persistence time**: Rejected because persistence must preserve extracted/imported source text faithfully.

## Consequences

- **Positive**: Eliminates OCR casing/whitespace false positives, catches real term changes across mixed-format histories, and handles blank values cleanly.
- **Neutral**: Uniform historical findings keep identical `finding_type`, `severity`, `expected_value`, and `details`.
- **Negative**: None; zero schema, repository, or `FindingType` changes.
