# Phase 57 Progress Record: Cross-Vendor Shared Tax ID Collision Detection

## Phase Overview

- **Phase:** Phase 57
- **Goal:** Implement deterministic detection of declared tax or VAT identifiers registered to multiple distinct vendors in the vendor master registry (or belonging to a different registered vendor than the resolved supplier), closing the shell-vendor duplicate-onboarding and tax-ID spoofing blind spot (ADR 0063).
- **Status:** Complete
- **Branch:** `phase/shared-vendor-tax-id`
- **Draft PR:** [#36](https://github.com/Mohamed-ahmed-shokry/veridoc-agent/pull/36)
- **Base:** `phase/shared-vendor-bank-account`

## Task Status

| Step | Task | Status | Commit |
|---|---|---|---|
| 1 | Define Phase 57 specification in `docs/roadmap.md` | Completed | `c4b88f8` |
| 2 | Record ADR 0063 in `docs/decisions/0063-shared-vendor-tax-id-detection.md` | Completed | `f4cd85b` |
| 3 | Register ADR 0063 in `docs/decisions/README.md` | Completed | `059348e` |
| 4 | Add `"shared_vendor_tax_id"` to `FindingType` in `src/veridoc/verification/models.py` | Completed | `9ed4fa1` |
| 5 | Add model contract test in `tests/test_verification_models.py` | Completed | `52ff1ea` |
| 6 | Implement `check_shared_vendor_tax_id` in `src/veridoc/verification/vendor_rules.py` | Completed | `e0337e2` |
| 7 | Integrate `check_shared_vendor_tax_id` into `check_vendor_registry` | Completed | `2db237e` |
| 8 | Add absent, unique, and unresolved shared tax ID unit tests | Completed | `fd6cb4a` |
| 9 | Add resolved collision and cross-vendor tax-ID spoofing unit tests | Completed | `42f69c2`, `cc459cc` |
| 10 | Add SQLite `VerificationService` + verdict + immutability integration test | Completed | `a5b03be` |
| 11 | Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`) | Completed | `288d267`, `3f50d55`, `b545ed6`, `ea2309d` |
| 12 | Mark Phase 57 complete in `docs/roadmap.md` status table and approval rule | Completed | `0f4812e` |
| 13 | Record Phase 57 completion snapshot in `docs/release-evidence.md` | Completed | `391e9f5` |
| 14 | Finalize progress record with validation evidence | Completed | this commit |

## Acceptance Criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Absent `vendor_repository`, absent/blank `vendor_tax_id`, or uniquely owned/unregistered tax IDs emit `[]` | Verified | `test_check_shared_vendor_tax_id_skips_absent_and_unique_tax_ids` passed |
| 2 | Unresolved invoice carrying a tax ID shared by `>= 2` registered vendors (`ambiguous_tax_id`, including spacing/hyphen/dot/case variants) emits one `high`-severity `shared_vendor_tax_id` finding with sorted `colliding_vendor_ids` (and `[]` when `< 2`) | Verified | `test_check_shared_vendor_tax_id_flags_unresolved_ambiguity_with_formatting_variants` passed |
| 3 | Resolved vendor invoice carrying a tax ID also registered to another vendor emits one `high`-severity `shared_vendor_tax_id` finding naming the colliding vendor(s) | Verified | `test_check_shared_vendor_tax_id_flags_resolved_collision_and_spoofing` passed |
| 4 | Cross-vendor tax-ID spoofing surfaces both `vendor_tax_id_mismatch` and `shared_vendor_tax_id` | Verified | `test_check_shared_vendor_tax_id_flags_resolved_collision_and_spoofing` passed |
| 5 | Input `InvoiceExtraction` remains strictly immutable | Verified | `test_verification_service_routes_shared_vendor_tax_id_to_review` passed (`model_copy(deep=True)` equality) |
| 6 | `VerificationService.verify()` routes shared/colliding vendor tax IDs to `review_required` | Verified | `test_verification_service_routes_shared_vendor_tax_id_to_review` (real `SQLiteInvoiceRepository` + `derive_verdict`) passed |
| 7 | All local CI-parity checks and remote CI workflow runs pass 100% | Verified | Local CI parity green (1823 passed, 94.60% branch coverage, 98% on `vendor_rules.py`, wheel + sdist smokes passed); remote CI verified green on final HEAD |

## Decision Log

### Decision 1: Flag shared tax IDs at invoice verification rather than adding a SQLite `UNIQUE` constraint
- **Context:** Corporate VAT groups or legacy ERP migrations may legitimately register related legal entities under one group VAT number; hard database uniqueness would break existing administration ingestion paths without audit context.
- **Decision:** Keep vendor master ingestion unchanged and emit a `high`-severity `shared_vendor_tax_id` finding during `check_vendor_registry()` whenever an invoice's declared tax ID collides with another registered vendor (or `>= 2` vendors when unresolved).
- **Alternatives Considered:** Enforcing a `UNIQUE` constraint on `vendor_tax_ids`. Rejected as breaking and less auditable.
- **Blast Radius & Reversibility:** Self-contained rule in `src/veridoc/verification/vendor_rules.py` and one literal in `FindingType`.

### Decision 2: Distinct `shared_vendor_tax_id` `FindingType` literal
- **Context:** When a tax ID IS registered to the resolved vendor AND to a second vendor, it is not a `vendor_tax_id_mismatch` against the resolved vendor — it is a cross-vendor collision risk requiring distinct reviewer investigation; and when it hits `ambiguous_tax_id`, `unregistered_vendor` (`medium`) under-classifies the risk.
- **Decision:** Add `"shared_vendor_tax_id"` to `FindingType` (`severity="high"`, `comparison_source="vendor_registry"`) with deterministic sorted `colliding_vendor_ids`.
- **Alternatives Considered:** Reusing `vendor_tax_id_mismatch`. Rejected because it conflates unauthorized tax-ID mismatches with multi-vendor tax-ID sharing.
- **Blast Radius & Reversibility:** Additive literal in `src/veridoc/verification/models.py` with full model contract coverage.

## Validation & CI Log

- `git diff --check 4b825dc642cb6eb9a060e54bf8d69288fbee4904 HEAD`: Clean (0 errors)
- `git grep -n -E '^(<<<<<<<|=======|>>>>>>>)' -- .`: Clean (exit 1, no merge-conflict markers)
- `uv lock --check`: Passed (Resolved 107 packages)
- `uv run pip-audit`: Passed (0 vulnerabilities; `veridoc` skipped)
- `uv run ruff check .`: Passed (All checks passed!)
- `uv run ruff format --check .`: Passed (351 files already formatted)
- `uv run mypy`: Passed (0 issues across 128 source files)
- `uv run pytest --cov=veridoc`: Passed (1823 passed in 44.43s, 94.60% branch coverage, 98% on `vendor_rules.py`, 90.0% floor)
- `uv run pytest tests/test_documentation.py`: Passed (3 passed)
- `uv build --clear`: Built `veridoc-0.1.0-py3-none-any.whl` and `veridoc-0.1.0.tar.gz`
- `uv run twine check dist/*`: Both distributions passed metadata validation
- `uv run python scripts/check_distribution.py`: Both archives passed content, entry-point, and path safety
- Isolated wheel smoke test: Passed
- Isolated sdist smoke test: Passed
- Remote GitHub Actions CI (`ci.yml`): Verified green on Draft PR #36 (`phase/shared-vendor-tax-id`).
