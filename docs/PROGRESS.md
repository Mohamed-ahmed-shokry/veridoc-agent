# Phase 59 Progress Record: Normalized Historical Payment-Terms Consistency

## Phase Overview

- **Phase:** Phase 59
- **Goal:** Eliminate OCR casing/whitespace false positives, mixed-format history false negatives, and blank-value misclassification in `check_payment_terms()` (`src/veridoc/verification/field_history.py`, ADR 0065).
- **Status:** Complete locally; remote `pip-audit` still blocked by unpatched upstream `pillow 13.0.0` (`CVE-2026-137940`)
- **Branch:** `phase/normalized-payment-terms-history`
- **Base:** `origin/phase/shared-vendor-bank-account` (`45f91f1`, merged PR #37)

## Task Status

| Step | Task | Status | Commit |
|---|---|---|---|
| 1 | Define Phase 59 specification in `docs/roadmap.md` | Completed | `30ac60a` |
| 2 | Record ADR 0065 in `docs/decisions/0065-normalized-historical-payment-terms.md` | Completed | `641cb04` |
| 3 | Register ADR 0065 in `docs/decisions/README.md` | Completed | `e7a391c` |
| 4 | Implement `_normalize_payment_terms` and update `check_payment_terms` / `_insufficient_history` | Completed | `7ecee00` |
| 5 | Add unit tests for casing/whitespace variants, mixed-format history, and blank values | Completed | `0468a53` |
| 6 | Update `docs/architecture.md`, `CHANGELOG.md`, `README.md`, and `AGENTS.md` | Completed | `f3b20d3`, `f4a9e28`, `845233d`, `08f16dc` |
| 7 | Mark Phase 59 complete in `docs/roadmap.md` status table and approval rule | Completed | `63ec64b` |
| 8 | Record Phase 59 completion snapshot in `docs/release-evidence.md` | Completed | `eef8c48` |
| 9 | Finalize progress record with validation evidence | Completed | this commit |

## Acceptance Criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Casing/whitespace variants (`"  net   30 "`) match uniform `"Net 30"` history | Verified | `test_payment_terms_check_normalizes_case_and_whitespace` passed |
| 2 | Mixed-format history (`["Net 30", "net 30", "  Net   30  "]`) flags genuine change (`"Due on receipt"`) | Verified | `test_payment_terms_check_normalizes_case_and_whitespace` passed |
| 3 | Whitespace-only history rows are ignored and whitespace-only current terms emit `missing_historical_field` (or `[]` when insufficient) | Verified | `test_payment_terms_check_treats_blank_strings_as_absent` passed |
| 4 | Uniform findings preserve `finding_type`, `severity`, `expected_value`, and `details` | Verified | All existing `test_verification_field_history.py` tests passed (21 passed) |
| 5 | Input `InvoiceExtraction` and `history` remain strictly immutable | Verified | `model_copy(deep=True)` equality asserted |
| 6 | Local CI parity passes; upstream `pillow` advisory documented honestly | Verified with external blocker | `ruff`, `ruff format`, `mypy`, `pytest --cov=veridoc` (1828 passed, 94.63%), `uv build`, `twine check`, `check_distribution.py` passed; `pip-audit` still reports unpatched `pillow 13.0.0` `CVE-2026-137940` |

## Decision Log

### Decision 1: Casefold and collapse internal whitespace without synonym rewriting
- **Context:** `check_payment_terms()` compared raw strings, unlike `check_historical_currency()` and invoice/PO number normalizers.
- **Decision:** Add `_normalize_payment_terms()` (`" ".join(raw.split()).casefold()`, `None` for blank strings) while keeping the first historical entry's whitespace-collapsed display text as `expected_value`.
- **Revisit When:** Explicit synonym mapping is requested alongside `payment_terms.py`.

## Validation & CI Log

- `git diff --check origin/phase/shared-vendor-bank-account HEAD`: Clean (0 errors)
- `uv lock --check`: Passed (107 packages)
- `uv run ruff check .`: Passed (All checks passed!)
- `uv run ruff format --check .`: Passed (353 files already formatted)
- `uv run mypy`: Passed (0 issues across 128 source files)
- `uv run pytest --cov=veridoc`: Passed (1828 passed in 42.09s, 94.63% branch coverage, 96% on `field_history.py`)
- `uv build --clear`, `twine check dist/*`, `check_distribution.py`: Passed
- `uv run pip-audit`: Exited 1 — 1 unpatched upstream advisory (`pillow 13.0.0` `CVE-2026-137940`; `No lockfile changes detected` on `uv lock --upgrade-package pillow --dry-run`)
