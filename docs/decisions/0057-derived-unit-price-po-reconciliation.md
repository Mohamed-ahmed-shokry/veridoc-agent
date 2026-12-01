# 0057: Derived unit-price purchase-order reconciliation

## Status

Accepted

## Context

Phase 40 (ADR 0046) introduced `derive_unit_price(quantity, total_price)` to safely compute `total_price / quantity` rounded to 4 decimal places (`0.0001`) when `quantity > 0`, and wired it into historical line-item price outlier checks (`check_line_item_statistics`). However, purchase-order line-item reconciliation (`_check_line_items` in `veridoc.verification.purchase_orders`) still compares `invoice_line_item.unit_price != purchase_order_line_item.unit_price` only when both explicit `unit_price` fields are present. If a supplier submits an invoice omitting `unit_price` (or OCR misses the unit-price column) with `quantity=2` and `total_price=150.00` against a PO authorizing `quantity=10` at `unit_price=50.00` (`total_price=500.00`), the 50% unit-price over-billing bypasses `_check_line_items`, passes single-invoice quantity (`2 <= 10`), and passes the PO total ceiling (`150 <= 500`), clearing vacuously.

## Decision

1. **Pure Effective Unit-Price Helper**: Add `_effective_unit_price(unit_price, quantity, total_price) -> tuple[Decimal | None, bool]` in `veridoc.verification.purchase_orders`. It returns `(unit_price, False)` when explicit; otherwise calls `derive_unit_price(quantity, total_price)` from `veridoc.verification.arithmetic` and returns `(derived, True)` when derivable or `(None, False)` otherwise.
2. **Symmetric Invoice & PO Application**: Use `_effective_unit_price` for both the extracted invoice line item and the matched purchase-order line item inside `_check_line_items`.
3. **Backward-Compatible Finding Contract**: Keep `finding_type="purchase_order_mismatch"`, `severity="high"`, `comparison_source="purchase_order"`, and `details={"field": "line_item_unit_price", "line_item_index": index}`. When the invoice unit price was derived, include `details["derived_unit_price"] = True` (matching Phase 40); when the PO unit price was derived, include `details["derived_purchase_order_unit_price"] = True`. Explicit unit-price comparisons remain byte-for-byte unchanged.
4. **Exact Unit-Price Comparison**: Compare effective `Decimal` values directly (`observed_price != expected_price`), preserving ADR 0026's exact unit-price reconciliation semantics (`Decimal("50.0000") == Decimal("50.00")` is `True`).

## Alternatives Considered

- **Introduce a unit-price rounding tolerance**: Rejected because ADR 0026 explicitly designates unit-price tolerance as a non-goal; PO unit prices are contractual exact figures.
- **Derive only the invoice unit price and ignore PO lines without explicit `unit_price`**: Rejected because POs that store `quantity` and `total_price` without `unit_price` have an equally unambiguous implied unit price.

## Consequences

- **Positive**: Closes the PO unit-price bypass where omitting `unit_price` on an invoice allowed unit-price over-billing under a PO total ceiling to clear vacuously.
- **Neutral**: Explicit unit-price findings remain unchanged; non-derivable lines (`quantity <= 0` or missing `quantity`/`total_price`) continue to skip safely without division exceptions.
- **Negative**: None; reuses the existing `derive_unit_price` helper with zero schema or repository changes.
