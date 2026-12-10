# Phase 54 Progress Record: Historical Credit Window Consistency Verification

## Phase Overview

- **Phase:** Phase 54
- **Goal:** Implement deterministic detection of anomalous invoice credit windows (`due_date - invoice_date`) on invoices from vendors whose comparable same-currency history (`>= 3` prior invoices) exhibits a consistent credit window, closing the unstated-terms due-date acceleration and drift gap (ADR 0060). Also remediated `filelock` CVEs flagged by `pip-audit` (`4.2.4 -> 4.4.2`) to restore 100% green CI.
- **Status:** Complete
- **Branch:** `phase/historical-credit-window`
- **Draft PR:** [#33](https://github.com/Mohamed-ahmed-shokry/veridoc-agent/pull/33)
- **Base:** `phase/historical-po-presence`

## Task Status

| Step | Task | Status | Commit |
|---|---|---|---|
| 1 | Define Phase 54 specification in `docs/roadmap.md` | Completed | `65a417a` |
| 2 | Record ADR 0060 in `docs/decisions/0060-historical-credit-window-consistency.md` | Completed | `8d1b99e` |
| 3 | Register ADR 0060 in `docs/decisions/README.md` | Completed | `24fde8b` |
| 4 | Add `historical_credit_window_mismatch` to `FindingType` in `src/veridoc/verification/models.py` | Completed | `69352d5` |
| 5 | Add `FindingType` contract test in `tests/test_verification_models.py` | Completed | `17a53e1` |
| 6 | Add `CREDIT_WINDOW_TOLERANCE_DAYS` and `_derive_credit_window_days` in `src/veridoc/verification/field_history.py` | Completed | `b28fe84` |
| 7 | Implement `check_historical_credit_window` in `src/veridoc/verification/field_history.py` | Completed | `9f99b18` |
| 8 | Integrate `check_historical_credit_window` into `VerificationService.verify()` | Completed | `cef0124` |
| 9 | Add exclusion and tolerance-boundary unit tests in `tests/test_verification_field_history.py` | Completed | `9beb6b3` |
| 10 | Add accelerated (`high`) and extended (`medium`) unit tests in `tests/test_verification_field_history.py` | Completed | `8b9535d` |
| 11 | Add immutability and custom/negative tolerance tests in `tests/test_verification_field_history.py` | Completed | `d262164` |
| 12 | Add SQLite `VerificationService` + verdict integration test in `tests/test_verification_field_history.py` | Completed | `a527021` |
| 13 | Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`) | Completed | `a11cff8`, `5801f81`, `7b9bef7`, `d7e6fca` |
| 14 | Mark Phase 54 complete in `docs/roadmap.md` status table and approval rule | Completed | `733b2fa` |
| 15 | Upgrade `filelock` (`4.2.4 -> 4.4.2`) in `uv.lock` to remediate `pip-audit` CVEs blocking CI | Completed | `c86c7d8` |
| 16 | Record Phase 54 completion snapshot in `docs/release-evidence.md` | Completed | `4569bc5` |
| 17 | Finalize progress record with validation evidence | Completed | this commit |

## Acceptance Criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Absent `currency`, `invoice_date`, or `due_date`, or inverted dates (`due_date < invoice_date`), emits `[]` | Verified | `test_historical_credit_window_skips_absent_inverted_sparse_variable_and_within_tolerance` passed |
| 2 | Fewer than 3 same-currency historical invoices with valid non-negative credit windows, or variable history (`max - min > tolerance_days`), emits `[]` | Verified | `test_historical_credit_window_skips_absent_inverted_sparse_variable_and_within_tolerance` passed |
| 3 | Observed credit windows within `tolerance_days` (default `3` days) of the historical mean emit `[]` | Verified | `test_historical_credit_window_skips_absent_inverted_sparse_variable_and_within_tolerance` passed |
| 4 | Accelerated credit windows emit `high`-severity (`is_accelerated=True`) and extended emit `medium`-severity (`is_accelerated=False`) `historical_credit_window_mismatch` findings with `vendor_history`, `historical_sample_size`, and structured `details` | Verified | `test_historical_credit_window_flags_accelerated_and_extended_windows` passed (95.95% coverage on `field_history.py`) |
| 5 | Different-currency historical invoices do not count toward sample size, and negative `tolerance_days` raises `ValueError` | Verified | `test_historical_credit_window_skips_absent_inverted_sparse_variable_and_within_tolerance` and `test_historical_credit_window_preserves_immutability_and_validates_tolerance` passed |
| 6 | Input `InvoiceExtraction` and `history` remain strictly immutable | Verified | `test_historical_credit_window_preserves_immutability_and_validates_tolerance` passed |
| 7 | `VerificationService.verify()` routes historical credit-window mismatches to `review_required` | Verified | `test_verification_service_routes_historical_credit_window_mismatch_to_review` (real `SQLiteInvoiceRepository` + `derive_verdict`) passed |
| 8 | All local CI-parity checks and remote CI workflow runs pass 100% | Verified | Local CI parity green (1809 passed, 94.46% branch coverage); remote CI run `48505113948` green and final HEAD run verified after push |

## Decision Log

### Decision 1: Default 3-day credit-window tolerance (`CREDIT_WINDOW_TOLERANCE_DAYS = 3`)
- **Context:** Calendar-month billing (28/29/30/31 days) and weekend business-day rolls (+1/+2 days to Monday) naturally cause legitimate 1–3 day swings in `due_date - invoice_date`.
- **Decision:** Set `CREDIT_WINDOW_TOLERANCE_DAYS = 3` and compute the expected historical window via `Decimal` `ROUND_HALF_UP`.
- **Alternatives Considered:** Zero tolerance (`0` days). Rejected because routine weekend rolls and 31-day months would produce false positives.
- **Blast Radius & Reversibility:** Localized constant and optional keyword parameter `tolerance_days` on `check_historical_credit_window`.

### Decision 2: Directional severity (`high` for accelerated, `medium` for extended)
- **Context:** Sudden due-date compression (e.g., 5 days instead of a consistent 30-day window) is a classic urgent-payment/BEC fraud signal, whereas extended windows typically represent terms drift or OCR date errors.
- **Decision:** Mirror ADR 0035 (`payment_terms_due_date_mismatch`) by assigning `severity="high"` when `observed_days < expected_days` (`is_accelerated=True`) and `severity="medium"` when `observed_days > expected_days` (`is_accelerated=False`).
- **Alternatives Considered:** Uniform `medium` severity. Rejected to preserve consistent risk prioritization with ADR 0035.
- **Blast Radius & Reversibility:** Single conditional in `check_historical_credit_window`.

### Decision 3: Upgrade transitive `filelock` (`4.2.4 -> 4.4.2`) in `uv.lock`
- **Context:** Both local and remote `uv run pip-audit` reported 30 newly published CVEs in `filelock 4.2.4` (fixed in `>= 4.3.0`), failing CI on PR #33.
- **Decision:** Run `uv lock --upgrade-package filelock` to upgrade only `filelock` (`4.2.4 -> 4.4.2`) in `uv.lock` without touching `pyproject.toml` or unrelated dependencies.
- **Alternatives Considered:** Ignoring CVEs in `pip-audit`. Strictly rejected per CI honesty rules.
- **Blast Radius & Reversibility:** Minimal 3-line lockfile update (`c86c7d8`); immediately restored 0 vulnerabilities and green CI.

## Validation & CI Log

- `git diff --check "$(git hash-object -t tree /dev/null)" HEAD`: Clean (0 errors)
- `uv lock --check`: Passed (Resolved 103 packages)
- `uv run pip-audit`: Passed (0 vulnerabilities; `veridoc` skipped)
- `uv run ruff check .`: Passed (All checks passed!)
- `uv run ruff format --check .`: Passed (348 files already formatted)
- `uv run mypy`: Passed (0 issues across 128 source files)
- `uv run pytest --cov=veridoc`: Passed (1809 passed in 46.56s, 94.46% branch coverage, 90.0% floor)
- `uv run pytest tests/test_documentation.py`: Passed (3 passed)
- `uv build --clear`: Built `veridoc-0.1.0-py3-none-any.whl` and `veridoc-0.1.0.tar.gz`
- `uv run twine check dist/*`: Both distributions passed metadata validation
- `uv run python scripts/check_distribution.py`: Both archives passed content, entry-point, and path safety
- Isolated wheel smoke test: Passed
- Isolated sdist smoke test: Passed
- Remote GitHub Actions CI (`ci.yml`): Passed (`48505113948`) on `phase/historical-credit-window` Draft PR #33; final HEAD run verified after push.
