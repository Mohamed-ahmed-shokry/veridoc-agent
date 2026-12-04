# Phase 52 Progress Record: Historical Effective Discount Rate Consistency Verification

## Phase Overview

- **Phase:** Phase 52
- **Goal:** Implement deterministic verification that an invoice's effective discount rate (`discount / subtotal`) aligns with the vendor's consistent same-currency historical effective discount rate within `DISCOUNT_RATE_TOLERANCE = Decimal("0.005")` (ADR 0058).
- **Status:** Complete
- **Branch:** `phase/historical-discount-rate-consistency`
- **Draft PR:** [#31](https://github.com/Mohamed-ahmed-shokry/veridoc-agent/pull/31)
- **Base:** `phase/derived-po-unit-price`

## Task Status

| Step | Task | Status | Commit |
|---|---|---|---|
| 1 | Define Phase 52 specification in `docs/roadmap.md` | Completed | `fc2d159` |
| 2 | Record ADR 0058 in `docs/decisions/0058-historical-discount-rate-consistency-verification.md` | Completed | `20659c5` |
| 3 | Register ADR 0058 in `docs/decisions/README.md` | Completed | `fc3397a` |
| 4 | Add `historical_discount_rate_mismatch` to `FindingType` in `src/veridoc/verification/models.py` | Completed | `9c51b5b` |
| 5 | Add model contract test in `tests/test_verification_models.py` | Completed | `611a284` |
| 6 | Add discount rate constants and `_derive_discount_rate` helper in `src/veridoc/verification/field_history.py` | Completed | `47c2831` |
| 7 | Implement `check_historical_discount_rate` in `src/veridoc/verification/field_history.py` | Completed | `52450c9` |
| 8 | Integrate `check_historical_discount_rate` into `VerificationService.verify()` | Completed | `1f9aaf3` |
| 9 | Add unit and boundary tests in `tests/test_verification_field_history.py` | Completed | `2c6ce59` |
| 10 | Add SQLite `VerificationService` + verdict integration test in `tests/test_verification_field_history.py` | Completed | `6c9c610` |
| 11 | Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`) | Completed | `e6152d3`, `128e99c`, `88b68c7`, `5b3fc24` |
| 12 | Mark Phase 52 complete in `docs/roadmap.md` status table and approval rule | Completed | `a2c7e64` |
| 13 | Record Phase 52 completion snapshot in `docs/release-evidence.md` | Completed | `68f9df6` |
| 14 | Finalize progress record with validation evidence | Completed | this commit |

## Acceptance Criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | `historical_discount_rate_mismatch` is a recognized `FindingType` literal union member | Verified | `tests/test_verification_models.py` passed (30 passed) |
| 2 | Absent `currency`, `subtotal`, or `discount`, or `subtotal <= 0`, `discount < 0`, or `discount > subtotal` emits `[]` | Verified | `tests/test_verification_field_history.py` passed (12 passed) |
| 3 | Fewer than 3 same-currency historical discount-rate observations emit `[]` | Verified | `tests/test_verification_field_history.py` passed |
| 4 | Mixed-rate history (range `> tolerance`) emits `[]` | Verified | `tests/test_verification_field_history.py` passed |
| 5 | Consistent rate within `tolerance` (default `0.005`) emits `[]` | Verified | `tests/test_verification_field_history.py` passed |
| 6 | Divergent rate beyond `tolerance` emits one `historical_discount_rate_mismatch` finding (`medium`, `vendor_history`, `historical_sample_size`, structured details) | Verified | `tests/test_verification_field_history.py` passed |
| 7 | Negative `tolerance` raises `ValueError` | Verified | `tests/test_verification_field_history.py` passed |
| 8 | Input `InvoiceExtraction` and `history` remain strictly immutable | Verified | `test_historical_discount_rate_flags_shift_and_preserves_immutability` passed |
| 9 | `VerificationService.verify()` routes discount-rate mismatches to `review_required` | Verified | `test_verification_service_routes_historical_discount_rate_mismatch_to_review` (real `SQLiteInvoiceRepository` + `derive_verdict`) passed |
| 10 | All local CI-parity checks and remote CI workflow runs pass 100% | Verified | Local CI parity green (1801 passed, 94.41% branch coverage); remote CI run `46878879045` green and re-verified on final HEAD |

## Decision Log

### Decision 1: Mirror ADR 0053 tolerance (`0.005`) and 4-decimal precision (`0.0001`)
- **Context:** Standard two-decimal currency rounding introduces minor effective-rate variance on smaller subtotals.
- **Decision:** Use `DISCOUNT_RATE_TOLERANCE = Decimal("0.005")` (0.5 percentage points) and `DISCOUNT_RATE_PRECISION = Decimal("0.0001")`, matching `TAX_RATE_TOLERANCE` and `TAX_RATE_PRECISION`.
- **Alternatives Considered:** Exact equality (`tolerance = 0`). Rejected to avoid false positives on currency rounding.
- **Blast Radius & Reversibility:** Configurable keyword argument in `check_historical_discount_rate`.

### Decision 2: Skip variable-discount vendors (`max - min > tolerance`) and out-of-bounds discounts (`discount > subtotal`)
- **Context:** Suppliers running occasional promotional discounts legitimately exhibit variable discount rates, and `discount > subtotal` is already flagged as `invalid_discount` (Phase 26).
- **Decision:** Only flag `historical_discount_rate_mismatch` when `0 <= discount <= subtotal` and `>= 3` prior same-currency observations cluster within `tolerance`.
- **Alternatives Considered:** Z-score outlier detection over variable discount rates. Rejected to prevent false positives on promotional vendors.
- **Blast Radius & Reversibility:** Pure guard in `_derive_discount_rate` and `check_historical_discount_rate`.

## Validation & CI Log

- `git diff --check "$(git hash-object -t tree /dev/null)" HEAD`: Clean (0 errors)
- `uv lock --check`: Passed (Resolved 103 packages)
- `uv run pip-audit`: Passed (0 vulnerabilities; `veridoc` skipped)
- `uv run ruff check .`: Passed (All checks passed!)
- `uv run ruff format --check .`: Passed (346 files already formatted)
- `uv run mypy`: Passed (0 issues across 128 source files)
- `uv run pytest --cov=veridoc`: Passed (1801 passed in 50.36s, 94.41% branch coverage, 90.0% floor)
- `uv run pytest tests/test_documentation.py`: Passed (3 passed)
- `uv build --clear`: Built `veridoc-0.1.0-py3-none-any.whl` and `veridoc-0.1.0.tar.gz`
- `uv run twine check dist/*`: Both distributions passed metadata validation
- `uv run python scripts/check_distribution.py`: Both archives passed content, entry-point, and path safety
- Isolated wheel smoke test: Passed
- Isolated sdist smoke test: Passed
- Remote GitHub Actions CI (`ci.yml`): Passed (`46878879045`) on `phase/historical-discount-rate-consistency` Draft PR #31; final HEAD run verified after push.
