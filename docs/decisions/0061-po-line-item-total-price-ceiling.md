# 0061: Purchase-order line-item total-price ceiling verification

## Status

Accepted

## Context

Veridoc enforces one-sided purchase-order authorization ceilings on header totals (`invoice.total <= purchase_order.total` and cumulative `sum(prior.total) + invoice.total <= purchase_order.total`, ADR 0026), line-item quantities (single-invoice and cumulative, ADR 0055), and exact or derived line-item unit prices (ADR 0057). However, service, retainer, milestone, and lump-sum purchase-order line items frequently omit `quantity` and `unit_price`, specifying only `total_price`. When a supplier bills a lump-sum PO line item for more than its authorized `total_price` on a single invoice, or splits milestone billings whose cumulative line-item `total_price` exceeds the PO line's authorized amount while keeping the overall invoice total within `purchase_order.total` (or on a PO without a header total), no deterministic rule catches the over-billing.

## Decision

1. **Reuse `purchase_order_mismatch` Finding Type**: Emit `finding_type="purchase_order_mismatch"` with `severity="high"` and `comparison_source="purchase_order"`, mirroring ADR 0026 and ADR 0055. Distinguish single-invoice violations with `details={"field": "line_item_total_price", "line_item_index": index}` and cumulative split-invoice violations with `details={"field": "purchase_order_billed_line_item_total", "line_item_key": key, "prior_invoice_count": prior_count}`.
2. **Single-Invoice Line-Item Total Ceiling (`check_purchase_order`)**: Pass `_comparable_amounts(invoice, purchase_order)` into `_check_line_items`. For each matched PO line item, when amounts are currency-comparable, both `invoice_line_item.total_price` and `purchase_order_line_item.total_price` are present, neither `line_item_quantity` nor `line_item_unit_price` already flagged that line item, and `invoice_line_item.total_price > purchase_order_line_item.total_price`, emit `line_item_total_price`.
3. **Cumulative Line-Item Total Ceiling (`check_purchase_order_ceiling`)**: Mirror ADR 0055 with `_authorized_po_line_totals`, `_prior_po_line_totals`, and `_check_line_item_total_ceilings`. Aggregate authorized `total_price` per canonical `line_item_key` using exact `Decimal` arithmetic, excluding any key where any PO line omits `total_price` (`None`). Aggregate prior billed `total_price` and distinct `prior_invoice_count` across same-PO (normalized via `normalize_purchase_order_number`) compatible-currency historical invoices. Skip keys with `prior_invoice_count == 0` (owned by `check_purchase_order`) and keys already flagged by `_check_line_item_quantity_ceilings` in the same call to avoid duplicate findings.
4. **Service Integration**: `VerificationService.verify()` already invokes both `check_purchase_order` and `check_purchase_order_ceiling`, so both single-invoice and cumulative line-item total-price over-billing route deterministically to `review_required` with zero extra repository queries.

## Alternatives Considered

- **Introduce a new `FindingType` literal**: Rejected to stay consistent with ADR 0026 and ADR 0055, which unify all PO authorization breaches under `purchase_order_mismatch` keyed by `details["field"]`.
- **Emit `line_item_total_price` even when `line_item_quantity` or `line_item_unit_price` already fired**: Rejected because over-billing quantity or unit price mechanically inflates `total_price`; emitting a redundant finding for the same line item creates reviewer noise and breaks existing single-root-cause assertions.

## Consequences

- **Positive**: Lump-sum, milestone, and service PO line-item over-billing is caught deterministically on both single invoices and split invoices even when `quantity` and `unit_price` are absent.
- **Neutral**: Partial billings (`total_price <= po.total_price`), mismatched currencies, and PO lines without `total_price` pass safely without false positives.
- **Negative**: None; pure `Decimal` comparison over already-loaded PO and vendor history with zero schema or repository changes.
