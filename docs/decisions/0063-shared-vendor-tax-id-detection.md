# 0063: Cross-vendor shared tax ID collision detection

## Status

Accepted

## Context

Veridoc validates whether an invoice's declared tax ID matches the resolved vendor's own registered tax records (`check_vendor_tax_id`, Phase 12), checks per-country VAT formats (ADR 0042), and verifies cross-field tax/bank country consistency (ADR 0047). However, when two distinct suppliers in the vendor master registry share the same tax or VAT identifier — a classic shell-vendor collusion, duplicate vendor onboarding, or tax-ID hijacking signal — existing checks miss or under-classify the risk:

- If the invoice carries a tax ID registered to two or more vendors, Priority 1 in `resolve_vendor()` hits `ambiguous_tax_id` and returns `unresolved`; `check_vendor_registration` then emits only a `medium`-severity `unregistered_vendor` finding, hiding the `high`-severity cross-vendor tax-ID collision while bypassing `check_vendor_status`, `check_vendor_bank_account`, `check_vendor_tax_id`, and `check_vendor_name`.
- If a resolved vendor's invoice carries a tax ID that is also registered to another vendor, `check_vendor_tax_id` inspects only the resolved vendor's own tax records, sees a match, and emits no finding.
- If a resolved Vendor A invoice carries a tax ID registered only to Vendor B, `check_vendor_tax_id` reports a mismatch without identifying that the tax identifier belongs to another registered supplier.

## Decision

1. **New `FindingType` Literal (`shared_vendor_tax_id`)**: Add `"shared_vendor_tax_id"` to `FindingType` in `src/veridoc/verification/models.py` with `severity="high"` and `comparison_source="vendor_registry"`.
2. **Deterministic Registry Collision Rule (`check_shared_vendor_tax_id`)**: Add `check_shared_vendor_tax_id(resolution, invoice, vendor_repository)` in `src/veridoc/verification/vendor_rules.py`:
   - Return `[]` when `vendor_repository is None`, `invoice.vendor_tax_id` is absent, or `normalize_tax_id(invoice.vendor_tax_id)` is empty.
   - Look up `vendor_repository.find_vendors_by_tax_id(clean_extracted)` and deduplicate/sort by `vendor_id` via `_unique_sorted_vendors`.
   - When `resolution` resolved to a vendor (`resolution.resolved_vendor_id`), collect all matched vendors whose `vendor_id != resolution.resolved_vendor_id`. If none exist, return `[]`.
   - When `resolution` is absent or unresolved, emit only when `len(unique_vendors) >= 2`.
   - Emit one `high`-severity `shared_vendor_tax_id` finding with `observed_value=invoice.vendor_tax_id`, `expected_value="tax ID uniquely owned by one vendor"`, and structured `details` (`extracted_tax_id`, `normalized_tax_id`, `resolved_vendor_id`, `colliding_vendor_ids`, `colliding_vendor_count`, `matched_vendor_count`).
3. **Service Integration**: Invoke `check_shared_vendor_tax_id(resolution, invoice, vendor_repository)` inside `check_vendor_registry()`, so `VerificationService.verify()` deterministically routes shared or cross-vendor tax IDs to `review_required`.

## Alternatives Considered

- **Enforce a SQLite `UNIQUE` constraint on `vendor_tax_ids`**: Rejected because corporate VAT groups or legacy ERP migrations may legitimately register related legal entities under one group VAT number; flagging at invoice verification preserves existing administration APIs and lets human reviewers adjudicate with full audit evidence.
- **Reuse `vendor_tax_id_mismatch`**: Rejected because a shared tax ID that IS on the resolved vendor's registered list is not a mismatch against the resolved vendor — it is a distinct cross-vendor collision risk with different remediation steps.

## Consequences

- **Positive**: Shell-vendor shared-VAT collisions, duplicate vendor onboarding, and cross-vendor tax-ID spoofing are caught deterministically across both unresolved and resolved invoices, regardless of whitespace/hyphen/dot/case formatting differences.
- **Neutral**: Invoices without a tax ID, unregistered tax IDs, and tax IDs uniquely owned by a single vendor pass cleanly with zero false positives.
- **Negative**: One indexed SQLite lookup (`find_vendors_by_tax_id`) per invoice carrying a `vendor_tax_id` when a `VendorRepository` is configured.
