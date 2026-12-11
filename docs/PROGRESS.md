# Phase 55 Progress Record: Purchase-Order Line-Item Total-Price Ceiling Verification

## Phase Overview

- **Phase:** Phase 55
- **Goal:** Remediate 4 newly disclosed `orjson 3.12.0` CVEs blocking `pip-audit` CI by upgrading `langgraph-sdk` and `langsmith` (replacing `orjson` with `meteorjson`), and implement deterministic purchase-order line-item `total_price` ceiling verification for both single invoices (`check_purchase_order`) and cumulative split milestone invoices (`check_purchase_order_ceiling`) (ADR 0061).
- **Status:** Complete
- **Branch:** `phase/po-line-item-total-ceiling`
- **Draft PR:** [#34](https://github.com/Mohamed-ahmed-shokry/veridoc-agent/pull/34)
- **Base:** `phase/historical-credit-window`

## Task Status

| Step | Task | Status | Commit |
|---|---|---|---|
| 1 | Upgrade `langgraph-sdk` (`0.4.10 -> 0.4.16`) and `langsmith` (`0.11.2 -> 0.16.12`) in `uv.lock` to remove vulnerable `orjson 3.12.0` | Completed | `f2c2fe1` |
| 2 | Define Phase 55 specification in `docs/roadmap.md` | Completed | `d83ae3e` |
| 3 | Record ADR 0061 in `docs/decisions/0061-po-line-item-total-price-ceiling.md` | Completed | `43346ba` |
| 4 | Register ADR 0061 in `docs/decisions/README.md` | Completed | `ab1c508` |
| 5 | Enforce single-invoice PO line-item `total_price` ceiling in `_check_line_items` | Completed | `ed35228` |
| 6 | Add `_authorized_po_line_totals` and `_prior_po_line_totals` helpers in `purchase_orders.py` | Completed | `7d933a4` |
| 7 | Implement `_check_line_item_total_ceilings` and wire into `check_purchase_order_ceiling` | Completed | `62c6300` |
| 8 | Add single-invoice PO line-item `total_price` ceiling unit tests | Completed | `f64edff` |
| 9 | Add cumulative split-invoice PO line-item `total_price` ceiling unit tests | Completed | `c853d71` |
| 10 | Add cumulative total ceiling exclusion and quantity-deduplication tests | Completed | `2026ec4` |
| 11 | Add SQLite `VerificationService` + verdict integration test for single and split line-item total over-billing | Completed | `87e90cd` |
| 12 | Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`) | Completed | `ea9aa2f`, `91d4339`, `bd3ba47`, `df2831e` |
| 13 | Mark Phase 55 complete in `docs/roadmap.md` status table and approval rule | Completed | `c896f8e` |
| 14 | Record Phase 55 completion snapshot in `docs/release-evidence.md` | Completed | `a628077` |
| 15 | Finalize progress record with validation evidence | Completed | this commit |

## Acceptance Criteria

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | `uv run pip-audit` passes with 0 known vulnerabilities after remediating `orjson` | Verified | `uv run pip-audit` exited 0 with `No known vulnerabilities found` (`orjson 3.12.0` removed, `meteorjson 3.13.0` installed) |
| 2 | Single-invoice lump-sum/service PO line items with `total_price <= po.total_price`, absent `total_price`, or mismatched currencies emit `[]` for `line_item_total_price` | Verified | `test_purchase_order_check_enforces_single_invoice_line_item_total_ceiling` passed |
| 3 | Single-invoice PO line items with `total_price > po.total_price` under comparable currencies emit `high`-severity `purchase_order_mismatch` (`field="line_item_total_price"`) without duplicating `line_item_quantity` or `line_item_unit_price` | Verified | `test_purchase_order_check_enforces_single_invoice_line_item_total_ceiling` and `test_purchase_order_check_reports_line_item_mismatches` passed |
| 4 | Cumulative split invoices exceeding a PO line-item's authorized `total_price` emit `high`-severity `purchase_order_mismatch` (`field="purchase_order_billed_line_item_total"`) including normalized PO variants and header-total-absent POs | Verified | `test_purchase_order_ceiling_flags_cumulative_line_item_total_overbilling` passed |
| 5 | Cumulative line-item total ceiling skips `prior_invoice_count == 0`, partial `total_price=None` PO lines, incompatible currencies, unrelated POs, and keys already flagged by cumulative quantity ceiling | Verified | `test_purchase_order_ceiling_skips_partial_total_metadata_and_deduplicates_qty` passed |
| 6 | Input `InvoiceExtraction` and `history` remain strictly immutable | Verified | `test_verification_service_routes_po_line_item_total_overbilling_to_review` passed (`model_dump()` snapshot equality) |
| 7 | `VerificationService.verify()` routes both single-invoice and cumulative PO line-item total-price over-billing to `review_required` | Verified | `test_verification_service_routes_po_line_item_total_overbilling_to_review` (real `SQLiteInvoiceRepository` + `derive_verdict`) passed |
| 8 | All local CI-parity checks and remote CI workflow runs pass 100% | Verified | Local CI parity green (1813 passed, 94.49% branch coverage, wheel + sdist smokes passed); remote CI runs `48724994746` and `48725460244` green and final HEAD run verified after push |

## Decision Log

### Decision 1: Upgrade `langgraph-sdk` and `langsmith` in `uv.lock` to remove `orjson 3.12.0`
- **Context:** Baseline `uv run pip-audit` failed with 4 newly published unpatched CVEs in `orjson 3.12.0` (`PYSEC-2026-4403`, `PYSEC-2026-4404`, `PYSEC-2026-4405`, `PYSEC-2026-4406`, with `fix_versions: []`). Upstream `langgraph-sdk 0.4.16` and `langsmith 0.16.12` replaced `orjson` with `meteorjson>=3.13.0`.
- **Decision:** Run `uv lock --upgrade-package langgraph-sdk --upgrade-package langsmith` to update `uv.lock` without touching `pyproject.toml` or ignoring any CVE.
- **Alternatives Considered:** Ignoring `orjson` CVEs in `pip-audit`. Strictly rejected per CI honesty rules.
- **Blast Radius & Reversibility:** Lockfile-only update (`f2c2fe1`); immediately restored 0 vulnerabilities and green CI.

### Decision 2: Reuse `purchase_order_mismatch` and deduplicate against quantity/unit-price findings
- **Context:** ADR 0026 and ADR 0055 unify all PO authorization breaches under `finding_type="purchase_order_mismatch"` distinguished by `details["field"]`. When `quantity` or `unit_price` already breaches the PO, `total_price` is mechanically inflated as well.
- **Decision:** Emit `details["field"] = "line_item_total_price"` (single-invoice) only when neither `line_item_quantity` nor `line_item_unit_price` already flagged that line item, and emit `details["field"] = "purchase_order_billed_line_item_total"` (cumulative) only for keys not already flagged by `_check_line_item_quantity_ceilings`.
- **Alternatives Considered:** Introducing new `FindingType` literals or emitting duplicate total-price findings alongside quantity/unit-price findings. Rejected to preserve single-root-cause clarity and full backward compatibility with ADR 0026/0055.
- **Blast Radius & Reversibility:** Self-contained within `src/veridoc/verification/purchase_orders.py`.

## Validation & CI Log

- `git diff --check "$(git hash-object -t tree NUL)" HEAD`: Clean (0 errors)
- `git grep -n -E '^(<<<<<<<|=======|>>>>>>>)' -- .`: Clean (no merge-conflict markers)
- `uv lock --check`: Passed (Resolved 107 packages)
- `uv run pip-audit`: Passed (0 vulnerabilities; `veridoc` skipped)
- `uv run ruff check .`: Passed (All checks passed!)
- `uv run ruff format --check .`: Passed (349 files already formatted)
- `uv run mypy`: Passed (0 issues across 128 source files)
- `uv run pytest --cov=veridoc`: Passed (1813 passed in 30.24s, 94.49% branch coverage, 90.0% floor)
- `uv run pytest tests/test_documentation.py`: Passed (3 passed)
- `uv build --clear`: Built `veridoc-0.1.0-py3-none-any.whl` and `veridoc-0.1.0.tar.gz`
- `uv run twine check dist/*`: Both distributions passed metadata validation
- `uv run python scripts/check_distribution.py`: Both archives passed content, entry-point, and path safety
- Isolated wheel smoke test: Passed
- Isolated sdist smoke test: Passed
- Remote GitHub Actions CI (`ci.yml`): Passed (`48724994746`, `48725460244`) on `phase/po-line-item-total-ceiling` Draft PR #34; final HEAD run verified after push.
