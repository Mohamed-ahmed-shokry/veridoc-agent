# Phase 58 Progress Record: Derived Historical Unit-Price Line-Item Statistics

## Phase Overview

- **Phase:** Phase 58
- **Goal:** Close the symmetric historical blind spot in `check_line_item_statistics()` by deriving `unit_price = total_price / quantity` for historical line items whose explicit `unit_price` is omitted (ADR 0064), and remediate newly disclosed `docutils 0.23` CVEs.
- **Status:** Complete locally; remote `pip-audit` blocked by unpatched upstream `pillow 13.0.0` (`CVE-2026-137940`)
- **Branch:** `phase/derived-historical-unit-price`
- **Base:** `origin/phase/shared-vendor-bank-account` (`fad0ed9`, merged PR #36)

## Task Status

| Step | Task | Status | Commit |
|---|---|---|---|
| 1 | Define Phase 58 specification in `docs/roadmap.md` | Completed | `9887772` |
| 2 | Record ADR 0064 in `docs/decisions/0064-derived-historical-unit-price-statistics.md` | Completed | `f5b4e12` |
| 3 | Register ADR 0064 in `docs/decisions/README.md` | Completed | `790cb07` |
| 4 | Implement `_historical_unit_prices` and wire into `check_line_item_statistics` | Completed | `b854c8e` |
| 5 | Add unit tests for derived historical unit prices, mixed history, and invalid rows | Completed | `0c50cc6` |
| 6 | Add SQLite `VerificationService` + verdict + immutability integration test | Completed | `e0f0078` |
| 7 | Update `docs/architecture.md`, `CHANGELOG.md`, `README.md`, and `AGENTS.md` | Completed | `e128739`, `78c7145`, `c8724f1`, `4b0883f` |
| 8 | Mark Phase 58 complete in `docs/roadmap.md` status table and approval rule | Completed | `66d3350` |
| 9 | Fix `FURB157` (`Decimal(2)`) lint finding in new SQLite test | Completed | `26ea1f8` |
| 10 | Upgrade `docutils` `0.23 -> 0.23.2` in `uv.lock` (`CVE-2026-144963`, `CVE-2026-144966`) | Completed | `751f09f` |
| 11 | Record Phase 58 completion snapshot in `docs/release-evidence.md` | Completed | `e392fe5` |
| 12 | Finalize progress record with validation evidence | Completed | this commit |

## Acceptance Criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Historical line items omitting `unit_price` with valid `quantity > 0` and `total_price` contribute derived unit price (`total_price / quantity`, 4 decimals) | Verified | `test_line_item_statistics_derives_historical_unit_prices_when_omitted` passed |
| 2 | Non-derivable historical line items (`quantity is None`, `quantity <= 0`, or `total_price is None`) are safely skipped | Verified | `test_line_item_statistics_mixed_explicit_and_derived_history_skips_invalid` passed |
| 3 | Explicit-only historical unit-price comparisons keep `details` unchanged (no `derived_historical_unit_price` keys) | Verified | `test_line_item_statistics_derives_unit_price_when_omitted` asserts `"derived_historical_unit_price" not in finding.details` |
| 4 | Findings using derived historical unit prices include `derived_historical_unit_price=True` and `derived_historical_unit_price_count` in `details` | Verified | `test_line_item_statistics_derives_historical_unit_prices_when_omitted` and mixed-history test passed |
| 5 | Input `InvoiceExtraction` and `history` remain strictly immutable | Verified | `test_verification_service_routes_derived_historical_price_outlier_to_review` passed (`model_copy(deep=True)` equality) |
| 6 | `VerificationService.verify()` routes derived-history unit-price outliers to `review_required` | Verified | `test_verification_service_routes_derived_historical_price_outlier_to_review` (real `SQLiteInvoiceRepository` + `derive_verdict`) passed |
| 7 | All local checks pass; upstream audit blocker documented honestly | Verified with external blocker | `ruff`, `ruff format`, `mypy`, `pytest --cov=veridoc` (1826 passed, 94.61%, `line_items.py` 100%), `uv build`, `twine check`, `check_distribution.py`, and isolated wheel/sdist smokes all passed; `pip-audit` reports 1 unpatched upstream advisory (`pillow 13.0.0` `CVE-2026-137940`) |

## Decision Log

### Decision 1: Derive historical unit prices symmetrically with Phase 40 and Phase 51
- **Context:** `check_line_item_statistics()` derived `unit_price` for the current invoice (Phase 40) and `purchase_orders.py` derived it for PO lines (Phase 51), yet historical line items omitting `unit_price` were silently dropped.
- **Decision:** Add `_historical_unit_prices()` reusing `derive_unit_price()`, and record `derived_historical_unit_price` and `derived_historical_unit_price_count` in `details` only when derived values contribute.
- **Alternatives Considered:** Backfilling `unit_price` during persistence (rejected — mutates source records and hides provenance).
- **Blast Radius & Reversibility:** Pure helper inside `src/veridoc/verification/line_items.py` with zero schema or `FindingType` changes.

### Decision 2: Upgrade `docutils` and keep `pillow 13.0.0` advisory visible
- **Context:** `pip-audit` reported `docutils 0.23` (`CVE-2026-144963`, `CVE-2026-144966`, fixed in `0.23.1`) and `pillow 13.0.0` (`CVE-2026-137940`, no fix version published on PyPI).
- **Decision:** Upgrade `docutils` to `0.23.2` immediately and do **not** suppress `pip-audit` for `pillow`. Verified via `git grep ImageMath -- src/` that Veridoc never calls `ImageMath` and only accepts PDF, PNG, and JPEG uploads (not mode `"I"` TIFFs).
- **Revisit When:** A patched Pillow release (`> 13.0.0` fixing `CVE-2026-137940`) is published on PyPI.

## Validation & CI Log

- `git diff --check origin/phase/shared-vendor-bank-account HEAD`: Clean (0 errors)
- `uv lock --check`: Passed (Resolved 107 packages)
- `uv run ruff check .`: Passed (All checks passed!)
- `uv run ruff format --check .`: Passed (352 files already formatted)
- `uv run mypy`: Passed (0 issues across 128 source files)
- `uv run pytest --cov=veridoc`: Passed (1826 passed in 43.29s, 94.61% branch coverage, 100% on `line_items.py`)
- `uv build --clear`: Built `veridoc-0.1.0-py3-none-any.whl` and `veridoc-0.1.0.tar.gz`
- `uv run twine check dist/*`: Both distributions passed
- `uv run python scripts/check_distribution.py`: Both archives passed
- Isolated wheel smoke test: Passed
- Isolated sdist smoke test: Passed
- `uv run pip-audit`: Exited 1 — 1 unpatched upstream advisory (`pillow 13.0.0` `CVE-2026-137940`; `docutils` CVEs resolved; `veridoc` skipped)
