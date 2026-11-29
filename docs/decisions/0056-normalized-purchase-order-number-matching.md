# 0056: Normalized purchase-order number matching

## Status

Accepted

## Context

Phase 16 (ADR 0026) introduced canonical invoice-number normalization (`normalize_invoice_number`: NFKC normalization, Unicode dash-folding to `-`, whitespace removal, and casefolding) so OCR and formatting variants (`INV-001` vs `inv – 001`) map to one duplicate-detection identity while keeping stored strings verbatim and preserving structural distinctions (`INV001` vs `INV-001`). Purchase-order numbers, however, still compare verbatim in two critical paths:

1. `SQLiteInvoiceRepository.get_purchase_order` queries `WHERE vendor_key = ? AND purchase_order_number = ?`. When OCR or an extractor emits `PO – 001`, `po-001`, or fullwidth `ＰＯ－００１` for a stored `PO-001`, lookup misses and `check_purchase_order` emits a false-positive `high`-severity `purchase_order_mismatch`.
2. `check_purchase_order_ceiling` and `_prior_po_line_quantities` compare `prior.purchase_order_number != invoice.purchase_order_number` verbatim, allowing split invoices using formatting variants of the same PO number to evade cumulative PO total and line-item quantity ceilings.

## Decision

1. **Shared Canonicalizer**: Add `normalize_purchase_order_number(raw_value: str | None) -> str | None` in `veridoc.verification.vendors` using the exact same NFKC, dash-folding, whitespace-removal, and casefold logic as `normalize_invoice_number`.
2. **Zero-Migration Repository Fallback**: Keep the fast indexed exact lookup (`WHERE vendor_key = ? AND purchase_order_number = ?`) in `SQLiteInvoiceRepository.get_purchase_order`. Only when the exact lookup returns no row, scan the vendor's stored purchase orders (`ORDER BY id ASC`) and return the first row whose `normalize_purchase_order_number(candidate)` matches `normalize_purchase_order_number(purchase_order_number)`. Stored PO numbers remain verbatim.
3. **Canonical Ceiling Aggregation**: Compare `normalize_purchase_order_number(prior.purchase_order_number) != canonical_po` in both `check_purchase_order_ceiling` and `_prior_po_line_quantities` in `veridoc.verification.purchase_orders`, so split invoices across formatting variants aggregate under the same cumulative total and line-item quantity ceilings.

## Alternatives Considered

- **Add a `canonical_purchase_order_number` SQLite column via Migration 7**: Rejected because a per-vendor fallback scan on exact-lookup misses requires zero schema changes, preserves verbatim provenance, and keeps the fast path indexed.
- **Strip hyphens so `PO001` matches `PO-001`**: Rejected to stay strictly consistent with ADR 0026, which keeps structurally different identifiers distinct to prevent accidental cross-matching.

## Consequences

- **Positive**: Eliminates false-positive missing-PO findings on OCR/formatting variants (`PO – 001`, `po-001`) and closes the split-billing evasion gap when prior and current invoices format the same PO number differently.
- **Neutral**: Exact matches continue to hit the indexed SQLite query with zero extra work; stored PO strings and database schemas remain unchanged.
- **Negative**: None; fallback scan is bounded to a single vendor's PO rows and executes only when exact lookup misses.
