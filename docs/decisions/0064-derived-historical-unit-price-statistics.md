# 0064: Derived historical unit-price line-item statistics

## Status

Accepted

## Context

Phase 40 (ADR 0046) introduced `derive_unit_price(quantity, total_price)` to safely compute `total_price / quantity` rounded to 4 decimal places (`0.0001`) when `quantity > 0`, and wired it into the current invoice's unit price inside `check_line_item_statistics` (`veridoc.verification.line_items`). Phase 51 (ADR 0057) extended the same derivation symmetrically to purchase-order line items in `veridoc.verification.purchase_orders`.

However, `check_line_item_statistics` still collects historical unit prices only when `historical_line_item.unit_price is not None`. If a vendor's prior invoices record `quantity` and `total_price` without an explicit `unit_price` column (or OCR misses that column), those historical observations are silently dropped, causing `check_line_item_statistics` to emit `insufficient_history` instead of detecting a unit-price outlier.

## Decision

1. **Pure Historical Unit-Price Helper**: Add `_historical_unit_prices(historical_line_items) -> tuple[list[Decimal], int]` in `veridoc.verification.line_items`. For each historical line item, prefer explicit `unit_price` when present; otherwise call `derive_unit_price(quantity, total_price)` from `veridoc.verification.arithmetic` and count derived observations. Non-derivable items (`quantity is None`, `quantity <= 0`, or `total_price is None`) are skipped safely without raising division exceptions.
2. **Backward-Compatible Finding Contract**: Keep `finding_type="historical_line_item_price_outlier"` (and `"insufficient_history"` when sample size `< 3`), `severity`, `comparison_source="vendor_history"`, and all existing `details` keys unchanged. Only when at least one derived historical unit price contributed (`derived_count > 0`), add `details["derived_historical_unit_price"] = True` and `details["derived_historical_unit_price_count"] = derived_count`.
3. **Explicit-Only Parity**: Comparisons backed exclusively by explicit historical `unit_price` values remain byte-for-byte identical.

## Alternatives Considered

- **Backfill `unit_price` during historical invoice persistence**: Rejected because persistence must store extracted/imported facts faithfully without mutating source records or hiding whether a price was explicit vs derived.
- **Derive historical prices without provenance in `details`**: Rejected because reviewers need to know when a statistical baseline includes derived values (consistent with ADR 0046 and ADR 0057).

## Consequences

- **Positive**: Closes the symmetric blind spot where vendors whose prior invoices omit `unit_price` bypassed historical unit-price outlier detection.
- **Neutral**: Explicit-only historical comparisons are completely unchanged; non-derivable lines continue to skip safely.
- **Negative**: None; reuses the existing `derive_unit_price` helper with zero schema, repository, or `FindingType` changes.
