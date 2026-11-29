# Phase 50 Progress Record: Normalized Purchase-Order Number Matching

## Phase Overview

- **Phase:** Phase 50
- **Goal:** Extend Phase 16 canonical document-number normalization (NFKC, dash-folding, whitespace removal, casefold) to purchase-order numbers across `SQLiteInvoiceRepository.get_purchase_order` and cumulative PO ceiling checks in `veridoc.verification.purchase_orders` (ADR 0056).
- **Status:** Complete
- **Branch:** `phase/normalized-po-matching`
- **Draft PR:** [#29](https://github.com/Mohamed-ahmed-shokry/veridoc-agent/pull/29)
- **Base:** `main`

## Task Status

| Step | Task | Status | Commit |
|---|---|---|---|
| 1 | Define Phase 50 specification in `docs/roadmap.md` | Completed | `ab37b08` |
| 2 | Record ADR 0056 in `docs/decisions/0056-normalized-purchase-order-number-matching.md` | Completed | `ab82b13` |
| 3 | Register ADR 0056 in `docs/decisions/README.md` | Completed | `4e5bf3c` |
| 4 | Add `normalize_purchase_order_number` in `src/veridoc/verification/vendors.py` | Completed | `1e6ff01` |
| 5 | Add unit tests for `normalize_purchase_order_number` in `tests/test_verification_vendors.py` | Completed | `340b906` |
| 6 | Add normalized PO fallback in `SQLiteInvoiceRepository.get_purchase_order` | Completed | `2ed34f2` |
| 7 | Add SQLite normalized PO lookup tests in `tests/test_sqlite_repository.py` | Completed | `235c1e5` |
| 8 | Use `normalize_purchase_order_number` in `check_purchase_order_ceiling` and `_prior_po_line_quantities` | Completed | `3801ac6` |
| 9 | Add SQLite `VerificationService` integration tests for PO number variants | Completed | `9cccf12` |
| 10 | Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`) | Completed | `9bd945e`, `335d988`, `be47f04`, `7665abf` |
| 11 | Mark Phase 50 complete in `docs/roadmap.md` status table and approval rule | Completed | `8f9a81f` |
| 12 | Record Phase 50 completion snapshot in `docs/release-evidence.md` | Completed | `868b5ce` |
| 13 | Finalize progress record with validation evidence | Completed | this commit |

## Acceptance Criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | `normalize_purchase_order_number` folds NFKC, Unicode dashes, whitespace, and case (`PO – 001`, `po-001`, `ＰＯ－００１` -> `po-001`), keeps structural differences distinct (`PO001` != `PO-001`), and returns `None` for `None`/whitespace | Verified | `tests/test_verification_vendors.py` passed (9 passed) |
| 2 | `SQLiteInvoiceRepository.get_purchase_order` resolves exact matches via indexed fast path and OCR/formatting variants via normalized fallback without altering stored PO strings | Verified | `test_get_purchase_order_resolves_normalized_variants_and_keeps_structure` passed (27 passed) |
| 3 | `check_purchase_order_ceiling` aggregates prior invoices matching canonically for both cumulative header totals and cumulative line-item quantities | Verified | `test_verification_service_matches_normalized_po_variants_and_ceilings` passed (19 passed) |
| 4 | Structural differences (`PO001` vs `PO-001`) remain distinct in both repository lookup and ceiling aggregation | Verified | `tests/test_sqlite_repository.py` and `tests/test_verification_purchase_orders.py` passed |
| 5 | `VerificationService.verify()` resolves OCR/formatting PO variants end to end against `SQLiteInvoiceRepository` without false-positive missing-PO findings and catches split over-billing across variants | Verified | `test_verification_service_matches_normalized_po_variants_and_ceilings` (`derive_verdict` -> `review_required`) passed |
| 6 | All local CI-parity checks and remote CI workflow runs pass 100% | Verified | Local CI parity green (1793 passed, 94.39% branch coverage); remote CI run `46311252470` green and re-verified on final HEAD |

## Decision Log

### Decision 1: Zero-migration normalized fallback in `SQLiteInvoiceRepository.get_purchase_order`
- **Context:** Exact indexed lookup misses OCR/formatting variants (`PO – 001`, `po-001`), causing false-positive missing-PO findings.
- **Decision:** Keep the indexed exact query first; on a miss, scan the vendor's PO rows (`ORDER BY id ASC`) and match on `normalize_purchase_order_number`.
- **Alternatives Considered:** Adding a `canonical_purchase_order_number` column via Migration 7. Rejected to avoid schema churn while keeping exact lookups O(log N) and preserving verbatim stored PO strings.
- **Blast Radius & Reversibility:** Localized to `SQLiteInvoiceRepository.get_purchase_order` in `src/veridoc/persistence/sqlite.py`.

### Decision 2: Share the ADR 0026 canonicalizer (`normalize_invoice_number`) without stripping hyphens
- **Context:** Structural differences (`PO001` vs `PO-001`) must stay distinct while Unicode dashes, whitespace, NFKC fullwidth forms, and casing fold.
- **Decision:** Delegate `normalize_purchase_order_number` to `normalize_invoice_number` in `src/veridoc/verification/vendors.py`.
- **Alternatives Considered:** Stripping all non-alphanumerics. Rejected to maintain strict parity with ADR 0026 and prevent accidental collisions across distinct PO numbering schemes.
- **Blast Radius & Reversibility:** Single helper in `src/veridoc/verification/vendors.py`.

## Validation & CI Log

- `git diff --check "$(git hash-object -t tree /dev/null)" HEAD`: Clean (0 errors)
- `uv lock --check`: Passed (Resolved 103 packages)
- `uv run pip-audit`: Passed (0 vulnerabilities; `veridoc` skipped)
- `uv run ruff check .`: Passed (All checks passed!)
- `uv run ruff format --check .`: Passed (344 files already formatted)
- `uv run mypy`: Passed (0 issues across 128 source files)
- `uv run pytest --cov=veridoc`: Passed (1793 passed in 29.51s, 94.39% branch coverage, 90.0% floor)
- `uv run pytest tests/test_documentation.py`: Passed (3 passed)
- `uv build --clear`: Built `veridoc-0.1.0-py3-none-any.whl` and `veridoc-0.1.0.tar.gz`
- `uv run twine check dist/*`: Both distributions passed metadata validation
- `uv run python scripts/check_distribution.py`: Both archives passed content, entry-point, and path safety
- Isolated wheel smoke test: Passed
- Isolated sdist smoke test: Passed
- Remote GitHub Actions CI (`ci.yml`): Passed (`46311252470`) on `phase/normalized-po-matching` Draft PR #29; final HEAD run verified after push.
