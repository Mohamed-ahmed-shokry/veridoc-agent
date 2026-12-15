# 0062: Cross-vendor shared bank account collision detection

## Status

Accepted

## Context

Veridoc validates whether an invoice's remit-to bank account matches the resolved vendor's own approved bank accounts (`check_vendor_bank_account`, Phase 12), checks IBAN Mod-97 checksums (ADR 0041), and verifies cross-field tax/bank country consistency (ADR 0047). However, when two distinct suppliers in the vendor master registry share the same bank account or IBAN — a classic shell-vendor collusion, employee-vendor fraud, or duplicate-onboarding signal — existing checks miss or under-classify the risk:

- If the invoice resolves to Vendor A via exact Tax ID (`exact_tax`), `check_vendor_bank_account` inspects only Vendor A's own bank accounts, sees a match, and emits no finding.
- If the invoice lacks a Tax ID and hits `ambiguous_bank_account` during resolution, `check_vendor_registration` emits only a `medium`-severity `unregistered_vendor` finding, hiding the `high`-severity cross-vendor bank-account collision.
- If an invoice resolved to Vendor A carries a bank account registered to Vendor B, `check_vendor_bank_account` reports a mismatch without identifying that the remit-to coordinates belong to another registered supplier.

## Decision

1. **New `FindingType` Literal (`shared_vendor_bank_account`)**: Add `"shared_vendor_bank_account"` to `FindingType` in `src/veridoc/verification/models.py` with `severity="high"` and `comparison_source="vendor_registry"`.
2. **Deterministic Registry Collision Rule (`check_shared_vendor_bank_account`)**: Add `_unique_sorted_vendors` and `check_shared_vendor_bank_account(resolution, invoice, vendor_repository)` in `src/veridoc/verification/vendor_rules.py`:
   - Return `[]` when `vendor_repository is None`, `invoice.vendor_bank_account` is absent, or `normalize_bank_account(invoice.vendor_bank_account)` is empty.
   - Look up `vendor_repository.find_vendors_by_bank_account(clean_extracted)` and deduplicate/sort by `vendor_id`.
   - When `resolution` resolved to a vendor (`resolution.resolved_vendor_id`), collect all matched vendors whose `vendor_id != resolution.resolved_vendor_id`. If none exist, return `[]`.
   - When `resolution` is absent or unresolved, emit only when `len(unique_vendors) >= 2`.
   - Emit one `high`-severity `shared_vendor_bank_account` finding with `observed_value=invoice.vendor_bank_account`, `expected_value="bank account uniquely owned by one vendor"`, and structured `details` (`extracted_bank_account`, `normalized_bank_account`, `resolved_vendor_id`, `colliding_vendor_ids`, `colliding_vendor_count`, `matched_vendor_count`).
3. **Service Integration**: Invoke `check_shared_vendor_bank_account(resolution, invoice, vendor_repository)` inside `check_vendor_registry()`, so `VerificationService.verify()` deterministically routes shared or cross-vendor bank accounts to `review_required`.

## Alternatives Considered

- **Enforce a SQLite `UNIQUE` constraint on `vendor_bank_accounts`**: Rejected because legitimate corporate groups or legacy ERP migrations may temporarily register related entities with a shared treasury account; flagging at invoice verification preserves existing administration APIs and lets human reviewers adjudicate with full audit evidence.
- **Reuse `vendor_bank_account_mismatch`**: Rejected because a shared bank account that IS on the resolved vendor's approved list is not a mismatch against the resolved vendor — it is a distinct cross-vendor collision risk with different remediation steps.

## Consequences

- **Positive**: Shell-vendor shared-IBAN collisions and cross-vendor bank-account redirections are caught deterministically across both resolved and unresolved invoices, regardless of whitespace/hyphen/case formatting differences.
- **Neutral**: Invoices without a bank account, unregistered bank accounts, and bank accounts uniquely owned by a single vendor pass cleanly with zero false positives.
- **Negative**: One indexed SQLite lookup (`find_vendors_by_bank_account`) per invoice carrying a `vendor_bank_account` when a `VendorRepository` is configured.
