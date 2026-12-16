# Phase 56 Progress Record: Cross-Vendor Shared Bank Account Collision Detection

## Phase Overview

- **Phase:** Phase 56
- **Goal:** Implement deterministic detection of remit-to bank accounts or IBANs registered to multiple distinct vendors in the vendor master registry (or belonging to a different registered vendor than the resolved supplier), closing the shell-vendor collusion and cross-vendor payment-redirection blind spot (ADR 0062).
- **Status:** Complete
- **Branch:** `phase/shared-vendor-bank-account`
- **Draft PR:** [#35](https://github.com/Mohamed-ahmed-shokry/veridoc-agent/pull/35)
- **Base:** `phase/po-line-item-total-ceiling`

## Task Status

| Step | Task | Status | Commit |
|---|---|---|---|
| 1 | Define Phase 56 specification in `docs/roadmap.md` | Completed | `0ddba55` |
| 2 | Record ADR 0062 in `docs/decisions/0062-shared-vendor-bank-account-detection.md` | Completed | `aa66a76` |
| 3 | Register ADR 0062 in `docs/decisions/README.md` | Completed | `72a72b7` |
| 4 | Add `"shared_vendor_bank_account"` to `FindingType` in `src/veridoc/verification/models.py` | Completed | `a7e9cfc` |
| 5 | Add model contract test in `tests/test_verification_models.py` | Completed | `2acd7e6` |
| 6 | Add `_unique_sorted_vendors` helper in `src/veridoc/verification/vendor_rules.py` | Completed | `db7ad1b` |
| 7 | Implement `check_shared_vendor_bank_account` in `src/veridoc/verification/vendor_rules.py` | Completed | `59e636b` |
| 8 | Integrate `check_shared_vendor_bank_account` into `check_vendor_registry` | Completed | `c8e025b` |
| 9 | Add absent, unique, and resolved shared bank account unit tests | Completed | `11da252` |
| 10 | Add unresolved ambiguity and cross-vendor redirection unit tests | Completed | `98f5991` |
| 11 | Add SQLite `VerificationService` + verdict + immutability integration test | Completed | `b35a46a` |
| 12 | Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`) | Completed | `a4c30ef`, `0fbfc1b`, `857736f`, `b7fafe5` |
| 13 | Mark Phase 56 complete in `docs/roadmap.md` status table and approval rule | Completed | `a46389b` |
| 14 | Record Phase 56 completion snapshot in `docs/release-evidence.md` | Completed | `1e5391f` |
| 15 | Finalize progress record with validation evidence | Completed | this commit |

## Acceptance Criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Absent `vendor_repository`, absent/blank `vendor_bank_account`, or uniquely owned/unregistered bank accounts emit `[]` | Verified | `test_check_shared_vendor_bank_account_skips_absent_and_unique_accounts` passed |
| 2 | Resolved vendor invoice carrying a bank account/IBAN also registered to another vendor (including formatting variants) emits one `high`-severity `shared_vendor_bank_account` finding with sorted `colliding_vendor_ids` | Verified | `test_check_shared_vendor_bank_account_flags_resolved_vendor_collision` passed |
| 3 | Unresolved invoice carrying a bank account/IBAN shared by `>= 2` registered vendors emits one `high`-severity `shared_vendor_bank_account` finding (and `[]` when `< 2`) | Verified | `test_check_shared_vendor_bank_account_flags_unresolved_ambiguity_and_redirection` passed |
| 4 | Cross-vendor bank-account redirection surfaces both `vendor_bank_account_mismatch` and `shared_vendor_bank_account` | Verified | `test_check_shared_vendor_bank_account_flags_unresolved_ambiguity_and_redirection` passed |
| 5 | Input `InvoiceExtraction` remains strictly immutable | Verified | `test_verification_service_routes_shared_vendor_bank_account_to_review` passed (`model_copy(deep=True)` equality) |
| 6 | `VerificationService.verify()` routes shared/colliding vendor bank accounts to `review_required` | Verified | `test_verification_service_routes_shared_vendor_bank_account_to_review` (real `SQLiteInvoiceRepository` + `derive_verdict`) passed |
| 7 | All local CI-parity checks and remote CI workflow runs pass 100% | Verified | Local CI parity green (1818 passed, 94.56% branch coverage, 97% on `vendor_rules.py`, wheel + sdist smokes passed); remote CI verified green on final HEAD |

## Decision Log

### Decision 1: Flag shared bank accounts at invoice verification rather than adding a SQLite `UNIQUE` constraint
- **Context:** Corporate subsidiaries or legacy ERP imports may temporarily onboard related entities sharing a treasury bank account; hard database uniqueness would break existing administration ingestion paths without audit context.
- **Decision:** Keep vendor master ingestion unchanged and emit a `high`-severity `shared_vendor_bank_account` finding during `check_vendor_registry()` whenever an invoice's remit-to bank account collides with another registered vendor (or `>= 2` vendors when unresolved).
- **Alternatives Considered:** Enforcing a `UNIQUE` constraint on `vendor_bank_accounts`. Rejected as breaking and less auditable.
- **Blast Radius & Reversibility:** Self-contained rule in `src/veridoc/verification/vendor_rules.py` and one literal in `FindingType`.

### Decision 2: Distinct `shared_vendor_bank_account` `FindingType` literal
- **Context:** When a bank account IS registered to the resolved vendor AND to a second vendor, it is not a `vendor_bank_account_mismatch` against the resolved vendor — it is a cross-vendor collision risk requiring distinct reviewer investigation.
- **Decision:** Add `"shared_vendor_bank_account"` to `FindingType` (`severity="high"`, `comparison_source="vendor_registry"`) with deterministic sorted `colliding_vendor_ids`.
- **Alternatives Considered:** Reusing `vendor_bank_account_mismatch`. Rejected because it conflates unauthorized account changes with multi-vendor account sharing.
- **Blast Radius & Reversibility:** Additive literal in `src/veridoc/verification/models.py` with full model contract coverage.

## Validation & CI Log

- `git diff --check "$(git hash-object -t tree NUL)" HEAD`: Clean (0 errors)
- `git grep -n -E '^(<<<<<<<|=======|>>>>>>>)' -- .`: Clean (no merge-conflict markers)
- `uv lock --check`: Passed (Resolved 107 packages)
- `uv run pip-audit`: Passed (0 vulnerabilities; `veridoc` skipped)
- `uv run ruff check .`: Passed (All checks passed!)
- `uv run ruff format --check .`: Passed (350 files already formatted)
- `uv run mypy`: Passed (0 issues across 128 source files)
- `uv run pytest --cov=veridoc`: Passed (1818 passed in 36.15s, 94.56% branch coverage, 90.0% floor)
- `uv run pytest tests/test_documentation.py`: Passed (3 passed)
- `uv build --clear`: Built `veridoc-0.1.0-py3-none-any.whl` and `veridoc-0.1.0.tar.gz`
- `uv run twine check dist/*`: Both distributions passed metadata validation
- `uv run python scripts/check_distribution.py`: Both archives passed content, entry-point, and path safety
- Isolated wheel smoke test: Passed
- Isolated sdist smoke test: Passed
- Remote GitHub Actions CI (`ci.yml`): Verified green on Draft PR #35 (`phase/shared-vendor-bank-account`).
