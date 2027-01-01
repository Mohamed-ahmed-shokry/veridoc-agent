# Veridoc Agent Operating Guide

## Project purpose

Veridoc is an agentic document-intelligence system for deciding whether data
extracted from invoices can be trusted. Its version 1 scope is invoice and
purchase-order reconciliation: extraction is only one stage, and later stages
must compare deterministic facts, reference data, and historical behavior before
returning evidence-backed findings.

Veridoc is not a generic document extraction platform. Do not add KYC,
identity-document, speculative model-training, or generic workflow abstractions.
Keep boundaries reusable where the current invoice use case naturally requires
them, and otherwise follow YAGNI.

## Current phase and implementation

Phase 0 through Phase 13 and Phase 15 through Phase 59 are complete. Phase 14 is
planned but blocked on a Tesseract-equipped operator environment. The runtime
implementation remains deliberately small:

- `src/veridoc/__init__.py` exposes package metadata.
- `src/veridoc/__main__.py` starts the local API process.
- `src/veridoc/app.py` creates the FastAPI application, pre-parser body limits,
  rate/concurrency limiting, validation-first dependencies, safe request correlation,
  `GET /health`, `GET /ready`, `GET /metrics`, `POST /ocr`, `POST /extract`,
  `POST /process`, and `GET /review`, and includes the authenticated reference-data
  administration router and the Phase 9 review router.
- `src/veridoc/ingestion/dependencies.py` and
  `src/veridoc/processing/dependencies.py` own the shared validated-upload and
  OCR/extraction/processing dependency composition, so `app.py` and
  `review/api.py` compose the identical dependency graph rather than each
  maintaining its own.
- `src/veridoc/ingestion/validation.py` bounds and validates PDF, PNG, and JPEG
  uploads before decoding.
- `src/veridoc/ingestion/storage.py` owns ephemeral temporary upload files.
- `src/veridoc/ingestion/quarantine.py` and
  `src/veridoc/ingestion/scanner.py` own the pre-decode upload scanning and
  encrypted quarantine isolation boundary.
- `src/veridoc/ocr/service.py` decodes raster images, rasterizes PDF pages, and
  can return normalized in-memory page images with OCR output.
- `src/veridoc/ocr/protocol.py` defines the replaceable typed OCR boundary.
- `src/veridoc/ocr/tesseract.py` adapts the selected Tesseract baseline.
- `src/veridoc/extraction/models.py` defines strict typed invoice, line-item,
  evidence, uncertainty, and confidence schemas.
- `src/veridoc/extraction/protocol.py` defines the replaceable async structured
  extraction boundary and safe provider error types.
- `src/veridoc/extraction/graph.py` owns the typed single-node LangGraph flow.
- `src/veridoc/extraction/service.py` composes OCR with the graph.
- `src/veridoc/extraction/openai_responses.py` adapts the configured OpenAI
  Responses API through the typed boundary.
- `src/veridoc/persistence/protocol.py` defines the SQLite-independent invoice,
  purchase-order, and vendor master reference-data repository boundaries.
- `src/veridoc/vendors/` owns strict vendor master domain schemas (`VendorEntity`,
  `VendorBankAccount`, `VendorTaxId`), matching confidence types, and the
  cascading multi-attribute entity resolution engine.
- `src/veridoc/administration/` owns strict administration schemas with
  canonical vendor keys, the repository protocol, local Bearer authentication,
  FastAPI routes (including vendor master management), and the maintenance CLI.
- `src/veridoc/persistence/migrations.py` applies numbered forward-only SQLite
  migrations, validates current schemas without a write lock, validates upgrades
  before commit, adds unique parent/position child indexes in migration 4, and
  rejects unsupported future schema versions.
- `src/veridoc/persistence/schema.py` validates the current tables, columns,
  declared types, keys, constraints, foreign keys, required provenance indexes,
  invoice lookup indexes, child-position indexes, and absence of unexpected
  unique indexes or triggers on managed tables.
- `src/veridoc/persistence/sqlite.py` implements processing and administration
  repository boundaries with local SQLite and applies the same canonical,
  bounded record contract to every write and hydrated-row read path.
- `src/veridoc/persistence/maintenance.py` provides non-mutating, integrity-,
  migration-, schema-, and row-semantics-checked online backup plus
  stopped-service atomic restore.
- `src/veridoc/verification/` owns typed findings, deterministic verification
  rules (including required invoice field, line item, bank account checksum, and VAT identifier format verification), an
  API-neutral service, and the typed verification graph.
- `src/veridoc/explanation/` owns strict explanation results and provider drafts,
  deterministic rendering, provider-draft guardrails, an API-neutral service,
  an optional OpenAI adapter, and the typed explanation graph.
- `src/veridoc/processing/` owns the typed final result, deterministic verdict,
  complete OCR-to-verdict graph, and API-neutral processing service.
- `src/veridoc/review/page.py` renders the minimal stateless, unauthenticated
  local `/review` demo page (predates Phase 9 and is unrelated to it).
- `src/veridoc/review/models.py` owns strict, `extra="forbid"` review domain
  schemas, including the digest-verified immutable `ReviewSnapshot` and the
  append-only `ReviewEvent`.
- `src/veridoc/review/transitions.py` owns the deterministic case
  status-transition table and role/assignee authorization rules as pure
  functions.
- `src/veridoc/review/protocol.py` defines the
  `ReviewCaseReader`/`ReviewCaseWriter`/`ReviewSessionStore` boundaries and
  the safe review domain errors.
- `src/veridoc/review/auth.py` and `src/veridoc/review/config.py` own
  credential/session/CSRF handling and actor-file/origin/store
  configuration.
- `src/veridoc/review/persistence/` implements the protocols against a
  dedicated review SQLite store: migrations, schema validation, the
  repository, maintenance (backup/restore), and the `veridoc-review` CLI —
  independent of the reference-data store and its migration ledger.
- `src/veridoc/review/api.py` owns the authenticated FastAPI router: session,
  case, and `/review/console` routes, with auth-before-storage dependency
  ordering.
- `src/veridoc/review/console_page.py` renders the no-build authenticated
  review console.
- `src/veridoc/deployment/` owns rate limiting, concurrency limiting, readiness
  probes, loopback administration restrictions, operational telemetry, and the
  `veridoc-backup` maintenance CLI.
- `src/veridoc/evaluation/models.py` defines strict evaluation manifests, slice
  summaries, uncertainty confidence intervals, and decision reports.
- `src/veridoc/evaluation/manifest.py` validates corpus manifest schema,
  SHA-256 integrity, path safety, and license/provenance policies.
- `src/veridoc/evaluation/metrics/` computes character/word error rates for OCR,
  exact-match/F1/grounding for extraction, rule confusion matrices and verdict
  concordance for verification, and guardrail/fidelity metrics for explanation.
- `src/veridoc/evaluation/identity.py` captures runtime artifact and provider
  identities and classifies model/prompt drift triggers.
- `src/veridoc/evaluation/runner.py` executes deterministic slice evaluation and
  Wilson score intervals for sample uncertainty.
- `src/veridoc/evaluation/decision.py` maps observed metrics against preregistered
  gates to yield transparent `go`, `conditional_go`, or `no_go` reports.
- `src/veridoc/evaluation/cli.py` provides the `veridoc-evaluate` CLI entry point.
- `Dockerfile`, `.dockerignore`, and `scripts/entrypoint.sh` own reproducible
  non-root container packaging with multi-language Tesseract assets and runtime
  secret injection.
- `docs/runbook.md` provides environment-specific operations, container deployment,
  backup retention, disaster recovery restore drills, secret rotation, and
  incident response procedures.
- `tests/test_app.py` verifies application imports, metadata, and the safe 404
  response.
- `tests/test_health.py` verifies health behavior and its required OpenAPI schema
  without a network server.
- `tests/test_ingestion_*.py`, `tests/test_ocr_*.py`, `tests/test_extraction_*.py`,
  `tests/test_openai_responses.py`, `tests/test_sqlite_repository.py`,
  `tests/test_verification_*.py`, and `tests/test_tesseract.py` cover validation,
  cleanup, OCR contracts, extraction schemas, SQLite persistence, deterministic
  verification, graph composition, mocked provider behavior, and API errors.
- `tests/test_explanation_*.py` and `tests/test_openai_explanations.py` cover
  canonical evidence, numerical context, deterministic fallback, draft
  guardrails, mocked explanation-provider behavior, and graph composition.
- `tests/test_processing_*.py` and `tests/test_review_page.py` cover the final
  result contract, verdict derivation, graph/service composition, dependency
  wiring, endpoint errors, and safe review-page rendering.
- `tests/test_processing_integration.py` covers the complete FastAPI dependency
  graph with a temporary SQLite repository and deterministic external fakes.
- `tests/test_request_context.py` covers safe correlation headers and
  metadata-only request logging.
- `tests/test_request_body_limits.py` and `tests/test_upload_dependency_order.py`
  cover pre-parser body bounds, off-loop validation, deterministic upload
  closure, and validation before external dependencies.
- `tests/test_administration_*.py`, `tests/test_sqlite_migrations.py`, and
  `tests/test_reference_data_maintenance.py` cover canonical vendor keys,
  bounded schemas, fixed-length credential comparison, OpenAPI security,
  auth-before-storage ordering, CRUD, atomic imports, migrations, structural
  backup/restore validation, and CLI failures with temporary databases.
- `scripts/check_distribution.py` validates wheel and source-distribution
  metadata, required contents, regular member types, unique safe paths, and
  sensitive-file exclusions.
- `scripts/smoke_distribution.py` verifies installed metadata, entry points,
  versions, and critical routes for isolated wheel and source-distribution
  installs.
- `tests/test_distribution_check.py` covers archive validation rejection paths.
- `tests/test_documentation.py` validates local Markdown link targets and the
  exact documented test-module inventory as part of the ordinary pytest gate.
- `tests/test_review_models.py`, `tests/test_review_transitions.py`, and
  `tests/test_review_authorization.py` cover the strict domain schemas,
  status transitions, and the complete role/assignee authorization matrix as
  pure functions.
- `tests/test_review_config.py` and `tests/test_review_auth.py` cover
  actor-file/origin configuration and constant-time credential/session/CSRF
  handling.
- `tests/test_review_sqlite_migrations.py`, `tests/test_review_schema.py`,
  `tests/test_review_sqlite_repository.py`,
  `tests/test_review_persistence_concurrency.py`,
  `tests/test_review_data_maintenance.py`, and `tests/test_review_cli.py`
  mirror the reference-data persistence tests independently for the
  dedicated review store, plus a race test proving exactly one writer wins a
  version or idempotency-key conflict.
- `tests/test_review_api.py`, `tests/test_review_session_api.py`, and
  `tests/test_review_case_*_api.py` cover session/CSRF/origin handling and
  every case route's own auth/idempotency/conflict/not-found contract
  through HTTPX's ASGI transport; `tests/test_review_api_error_contracts.py`
  adds the cross-route properties (idempotency conflict, generic
  validation, unavailable-store 503, correlation) no single route test owns.
- `tests/test_review_console_page.py` asserts the console page never uses
  `innerHTML`.
- `tests/test_review_case_creation_integration.py`,
  `tests/test_review_authorization_integration.py`, and
  `tests/test_review_retry_recovery_integration.py` cover the real
  processing graph behind a real login, rejected-actor dependency
  short-circuiting, and retry/concurrency/backup-restore/snapshot-
  independence properties end to end.
- `tests/test_deployment_limits.py`, `tests/test_scanning.py`,
  `tests/test_clamav_scanner.py`, `tests/test_quarantine.py`,
  `tests/test_quarantine_cli.py`, `tests/test_upload_scanning.py`,
  `tests/test_readiness.py`, `tests/test_telemetry.py`,
  `tests/test_telemetry_redaction.py`, `tests/test_container_packaging.py`,
  and `tests/test_deployment_maintenance.py`
  cover rate and concurrency limiting, scan-before-decode quarantine, readiness
  probes, operational telemetry, container packaging contracts, loopback
  enforcement, and automated backup/retention/quarantine maintenance.
- `tests/test_evaluation_models.py`, `tests/test_evaluation_manifest.py`,
  `tests/test_evaluation_ocr_metrics.py`,
  `tests/test_evaluation_extraction_metrics.py`,
  `tests/test_evaluation_verification_metrics.py`,
  `tests/test_evaluation_identity.py`, `tests/test_evaluation_runner.py`,
  `tests/test_evaluation_decision.py`, and `tests/test_evaluation_cli.py`
  cover evaluation domain models, manifest validation, OCR CER/WER, extraction
  and grounding metrics, rule accuracy and explanation guardrails, drift
  triggers, deterministic runner orchestration, uncertainty intervals, decision
  gate reporting, and the evaluation CLI.
- `tests/test_vendor_models.py`, `tests/test_sqlite_vendor_repository.py`,
  `tests/test_vendor_resolution.py`, `tests/test_verification_vendor_rules.py`,
  `tests/test_administration_sqlite_vendors.py`, and
  `tests/test_administration_vendor_api.py` cover vendor entity domain schemas,
  multi-attribute resolution cascading logic, SQLite vendor persistence,
  deterministic bank account mismatch and tax ID verification rules, and
  authenticated vendor master administration routes.
- `tests/test_evaluation_corpus.py` covers the Phase 13 benchmark corpus slice
  minimums, ground-truth arithmetic self-consistency, and manifest integrity.
- `tests/test_review_evidence.py` and `tests/test_review_evidence_cli.py` cover
  Phase 15 digest-bound bundle build/verify, every tamper class, the evidence
  route auth/404 contract, and the CLI export/verify-bundle commands.
- `tests/test_administration_audit.py` covers Phase 17 audit migration, entry
  round-trips, per-route request-ID linkage, malformed-row validation, and
  backup/restore log preservation.
- `tests/test_review_cli.py` covers Phase 20 `veridoc-review cases list|get` and
  `veridoc-review sessions list|revoke|prune` operator CLI contracts.
- `tests/test_deployment_maintenance.py` covers Phase 20 automated session pruning
  via `veridoc-backup --session-retention-days`.
- `tests/test_verification_staleness.py` covers Phase 21 deterministic stale
  invoice detection: all exclusion paths (absent date, zero/negative total, fresh
  date, exact threshold boundary, PO anchor) and all triggering paths (one day past
  threshold, very old date, minimal positive total, parametrized PO suppression, and
  decimal accuracy).
- `tests/test_verification_future_dates.py` covers Phase 22 deterministic future
  invoice date detection: non-triggering paths (absent date, today, past dates)
  and triggering paths (tomorrow, far future, singular/plural day formatting,
  positive/zero/negative/absent total, PO presence, immutability, default and
  explicit reference dates, service integration, and processing verdict).
- `tests/test_verification_duplicate_line_items.py` covers Phase 23 deterministic duplicate
  line item detection: non-triggering paths (empty/single lines, distinct lines, missing
  identifiers), triggering paths (exact matches, casing/whitespace normalization, partial
  matches with differing quantity/unit price or missing values, multiple duplicates,
  multiple groups, interleaved lines, immutability, service integration, and verdict
  derivation).
- `tests/test_verification_invoice_totals.py` covers Phase 24 deterministic non-positive
  invoice total detection: non-triggering paths (absent total, positive totals, minimal
  positive), triggering paths (zero totals across representations, negative totals across
  scales, currency preservation, negative zero, PO/date/line-item independence,
  immutability, service integration, and verdict derivation).
- `tests/test_verification_line_item_amounts.py` covers Phase 25 deterministic non-positive
  line item amount and quantity detection: non-triggering paths (empty lines, positive lines,
  missing optional fields, minimal positive), triggering paths (negative total price, zero total
  price, negative quantity, zero quantity, negative unit price, zero unit price, multiple
  non-positive fields, mixed signs, multiple line items), structured details, immutability,
  service integration, and verdict derivation.
- `tests/test_verification_header_amounts.py` covers Phase 26 deterministic invoice header
  monetary bounds (`non_positive_subtotal`, `negative_tax`, and `invalid_discount`):
  non-triggering paths (absent fields, positive subtotals, non-negative taxes including zero-rated,
  valid non-negative discounts within subtotal), triggering paths (negative subtotal, zero subtotal,
  negative tax, negative discount, discount exceeding subtotal), structured details, immutability,
  service integration, and verdict derivation.
- `tests/test_verification_arithmetic.py` covers Phase 27 deterministic arithmetic rounding tolerances
  and fractional rounding bounds (ADR 0034): non-triggering paths (exact equality, omitted discount/tax
  defaults), fractional rounding discrepancies within tolerance (`rounding_discrepancy` with `severity="low"`),
  boundary conditions at exact tolerance (`0.02`), material mismatches exceeding tolerance
  (`invoice_total_mismatch`, `line_item_amount_mismatch`, `line_items_subtotal_mismatch`), custom tolerance
  parameters, omitted-field safe handling, multiple simultaneous rounding discrepancies, input immutability,
  `VerificationService` integration, and verdict derivation.
- `tests/test_verification_payment_terms.py` covers Phase 28 deterministic payment terms and due date
  consistency verification (ADR 0035): non-triggering paths (absent/unrecognized terms or dates, exact
  calendar matches, weekend business-day rolls to Monday), triggering paths (accelerated due dates with
  high severity, extended due dates with medium severity, immediate payment violations), structured details,
  input immutability, `VerificationService` integration, and verdict derivation.
- `tests/test_verification_due_date_bounds.py` covers Phase 30 deterministic excessive credit window
  and due date bound verification (ADR 0036): non-triggering paths (absent dates, inverted dates,
  exact boundary at 365 days, standard commercial windows), triggering paths (one day past threshold,
  two-year windows, OCR multi-year year hallucination), structured details, input immutability,
  `VerificationService` integration, and verdict derivation.
- `tests/test_verification_document_type.py` covers Phase 31 deterministic document
  type verification (ADR 0037): non-triggering paths (genuine invoices with `document_type="invoice"`),
  triggering paths (purchase orders with `severity="high"`, unknown documents with `severity="high"`,
  unexpected non-invoice strings), structured details, input immutability, `VerificationService`
  integration, and verdict derivation.
- `tests/test_verification_uncertainties.py` covers Phase 32 deterministic extraction
  uncertainty verification (ADR 0038): non-triggering paths (empty uncertainties, default
  invoices), triggering paths (field-specific uncertainties, general document uncertainties,
  multiple uncertainties), structured details (`field`, `reason`, `uncertainty_index`), input
  immutability, `VerificationService` integration, and verdict derivation.
- `tests/test_verification_completeness.py` covers Phase 33 deterministic required
  invoice field completeness verification (ADR 0039): the fixed required-field order
  and severities, non-triggering complete invoices, each missing field independently,
  multiple missing fields, empty extractions, structured details, input immutability,
  `VerificationService` integration, and verdict derivation.
- `tests/test_verification_line_item_completeness.py` covers Phase 34 deterministic
  line item completeness verification (ADR 0040): empty and complete line item sets,
  identity and amount gaps including blank identities and partial price inputs,
  finding order, zero totals, input immutability, `VerificationService` integration,
  and verdict derivation.
- `tests/test_verification_bank_account.py` covers Phase 35 deterministic vendor
  bank account checksum verification (ADR 0041): published IBAN examples,
  single-digit and swapped-digit corruption, short/long country lengths, non-IBAN
  and blank acceptance, input immutability, `VerificationService` integration,
  and verdict derivation.
- `tests/test_verification_tax_id.py` covers Phase 36 deterministic vendor VAT
  identifier format verification (ADR 0042): every country structure, spacing and case
  normalization, wrong-structure findings, unrecognized-prefix and blank acceptance,
  input immutability, `VerificationService` integration, and verdict derivation.
- `tests/test_verification_currency.py` covers Phase 37 deterministic ISO 4217
  currency code verification (ADR 0043): all table currency codes, spacing and case
  normalization, unrecognized code findings, absent and empty acceptance, input
  immutability, `VerificationService` integration, and verdict derivation.
- `tests/test_verification_tax_bounds.py` covers Phase 38 deterministic excessive tax
  amount verification (ADR 0044): valid tax ratios, tax exceeding subtotal, tax
  exceeding total with omitted subtotal, absent/zero/negative tax acceptance, non-positive
  subtotal/total passthrough, custom tax rates, input immutability, `VerificationService`
  integration, and verdict derivation.
- `tests/test_verification_invoice_number.py` covers Phase 39 deterministic invoice
  number format and placeholder verification (ADR 0045): placeholder tokens, generic
  labels, control characters and line breaks, blank/punctuation-only values, excessive
  length bounds, clean identifier acceptance, absent invoice number passthrough, input
  immutability, `VerificationService` integration, and verdict derivation.
- `tests/test_verification_arithmetic.py` and `tests/test_verification_line_items.py`
  cover Phase 40 deterministic line-item derived unit price arithmetic verification (ADR 0046):
  exact division, fractional 4-decimal precision, None/zero/negative quantity handling,
  safe calculation without division exceptions, derived unit price historical outlier detection,
  and Phase 58 symmetric derived historical unit-price statistics (ADR 0064) with
  mixed explicit/derived history, invalid-row skipping, explicit-only parity, and
  SQLite `VerificationService` integration.
- `tests/test_verification_country_consistency.py` covers Phase 41 deterministic
  cross-field vendor tax ID and bank account country consistency verification (ADR 0047):
  canonical country codes, geographic equivalence mappings (EL/GR, XI/GB), absent/blank/non-IBAN
  passthrough, input immutability, `VerificationService` integration, and verdict derivation.
- `tests/test_verification_purchase_order_number.py` covers Phase 42 deterministic
  purchase order number format and placeholder verification (ADR 0048): placeholder tokens,
  generic labels, control characters, blank/punctuation-only values, excessive length bounds,
  clean identifier acceptance, absent purchase order number passthrough, input immutability,
  `VerificationService` integration, and verdict derivation.
- `tests/test_verification_confidence.py` covers Phase 43 deterministic OCR and
  extraction confidence threshold verification (ADR 0049): absent confidence passthrough,
  threshold boundary acceptance (`>= 70.0`), low OCR/extraction confidence findings,
  deterministic ordering, custom thresholds, invalid threshold validation, input
  immutability, `VerificationService` integration, and verdict derivation.
- `tests/test_verification_evidence_grounding.py` covers Phase 44 deterministic
  extraction evidence grounding verification (ADR 0050): evidence-free passthrough,
  fully grounded acceptance, missing header field evidence, absent optional field
  exemption, ungrounded line items, whitespace `text_span` and page-zero rejection,
  input immutability, `VerificationService` integration, and verdict derivation.
- `tests/test_verification_vendor_rules.py` covers Phase 12 vendor and bank account
  reconciliation rules, Phase 45 deterministic vendor name consistency
  verification (ADR 0051), Phase 56 deterministic cross-vendor shared bank
  account collision detection (ADR 0062), and Phase 57 deterministic cross-vendor
  shared tax ID collision detection (ADR 0063): legal name, registered alias,
  token-reordered fuzzy matching, tax/bank-resolved name mismatch, shared-IBAN
  and shared-tax-ID resolved and unresolved collisions, cross-vendor bank-account
  redirection and tax-ID spoofing, absent/unresolved passthrough, input
  immutability, and SQLite `VerificationService` integration.
- `tests/test_verification_field_history.py` covers historical payment-term
  consistency checks, Phase 46 deterministic historical currency consistency
  verification (ADR 0052), Phase 47 deterministic historical effective tax rate
  consistency verification (ADR 0053), Phase 52 deterministic historical
  effective discount rate consistency verification (ADR 0058), Phase 53
  deterministic historical purchase-order presence consistency verification
  (ADR 0059), Phase 54 deterministic historical credit window consistency
  verification (ADR 0060), and Phase 59 normalized historical payment-terms
  consistency (ADR 0065): consistent acceptance, case/whitespace normalization,
  blank-value handling, tolerance boundary,
  sparse/mixed/absent passthrough, tax/discount-rate shift, omitted-PO, and
  accelerated/extended credit-window detection, input immutability, and SQLite
  `VerificationService` integration.
- `tests/test_verification_repository_checks.py` covers exact/normalized duplicate
  invoice number detection as well as Phase 48 deterministic potential duplicate
  invoice detection (ADR 0054): same-vendor date/currency/total collision detection,
  exact-number deduplication, missing/non-positive passthrough, input immutability,
  and SQLite `VerificationService` verdict routing.
- `tests/test_verification_purchase_orders.py` covers single-invoice PO ceilings,
  cumulative PO total ceilings, Phase 49 cumulative PO line-item quantity
  ceilings (ADR 0055), Phase 50 normalized PO number matching (ADR 0056),
  Phase 51 derived unit-price PO reconciliation (ADR 0057), and Phase 55
  single-invoice and cumulative PO line-item total-price ceilings (ADR 0061):
  split line-item over-billing under the PO total, repeated PO key aggregation,
  omitted PO quantity/total exclusion, currency/PO filtering, OCR/formatting PO
  variant resolution and ceiling aggregation, derived invoice/PO unit-price
  mismatch detection, lump-sum/milestone line-item total ceilings, input
  immutability, and SQLite `VerificationService` verdict routing.

Phase 6 completes product behavior, integration coverage, documentation,
fixture guidance, and local operational correlation. Phase 7 adds reproducible
quality and release gates without adding endpoints, domain behavior, deployment
targets, or workflow features. Phase 8 adds controlled local reference-data
operations without adding user accounts, an audit workflow, or deployment
infrastructure. Phase 9 adds a per-actor authenticated, persistent review
workflow — immutable snapshots, append-only events, session/CSRF-protected
routes, and a browser console — in a store fully independent of reference
data, without adding a production identity provider, deployment
infrastructure, or automated retention/purge. Phase 10 adds a reproducible
container deployment profile, proxy-terminated TLS guidance, loopback
administration isolation, language asset readiness probes, rate and concurrency
limiting, pre-decode upload quarantine, automated backup retention (2 most
recent verified backups per store), and operational telemetry without adding a
remote identity provider or multi-region infrastructure. Phase 11 adds a
preregistered evaluation protocol, synthetic corpus governance,
OCR/extraction/verification/explanation slice metrics, runtime/provider drift
detection, a deterministic evaluation runner with Wilson score uncertainty,
a threshold-driven decision evaluator yielding reproducible go/conditional_go/no_go
reports, and the `veridoc-evaluate` maintenance and benchmark CLI. Phase 12 adds
an authoritative vendor master registry, multi-attribute cascading entity
resolution, and deterministic remit-to bank account and tax reconciliation rules
to protect against invoice redirection fraud. Phase 13 expands the synthetic
evaluation benchmark corpus to the preregistered slice minimums with
deterministic committed construction and corpus validity tests, remediating
the Phase 11 conditional-go decision's sample-size condition; the
Tesseract-measured re-run that updates the decision remains an operator
procedure for the equipped environment. Phase 15 adds digest-bound,
offline-verifiable auditor evidence bundles for review cases through an
authenticated route, the review maintenance CLI, and a console download
control. Phase 16 canonicalizes invoice-number identity and converts PO
matching from exact equality into one-sided authorization ceilings, removing
systematic false positives without losing over-billing recall. Phase 17
adds an append-only administration audit log recording every invoice,
purchase-order, and vendor mutation with its request correlation ID and
canonical before/after images. Phase 18 adds vendor CLI add/update commands
and review console pagination. Phase 19 adds invoice and purchase-order CLI
add/update/delete commands completing file-based reference-data writes.
Phase 20 adds review operator inspection commands (`veridoc-review cases list|get`),
session lifecycle management (`veridoc-review sessions list|revoke|prune`),
automated session pruning in scheduled deployment maintenance (`veridoc-backup --session-retention-days`),
and DOM-safe review console status and assignee filtering. Phase 21 adds a
deterministic `stale_invoice` verification rule (ADR 0028) flagging invoices
dated more than 90 days before the current processing date with no PO reference
and a positive total. Phase 22 adds a deterministic `future_invoice_date`
verification rule (ADR 0029) flagging invoices dated strictly after the
current processing date to detect post-dated fraud, cutoff evasion, and date
extraction errors. Phase 23 adds a deterministic `duplicate_line_item`
verification rule (ADR 0030) detecting repeated or duplicate line items within
a single invoice to flag double-billing fraud, data entry duplication, and
OCR table extraction artifacts. Phase 24 adds a deterministic
`non_positive_invoice_total` verification rule (ADR 0031) detecting invoices
with zero or negative total amounts to prevent zero-dollar vouchers, pro-forma
documents, credit notes misclassified as invoices, and negative billing fraud
from receiving an unearned clear verdict. Phase 25 adds a deterministic
`non_positive_line_item` verification rule (ADR 0032) detecting line items with
zero or negative amounts, quantities, or unit prices to prevent unauthorized
credit lines, rebate deductions, returns, zero-dollar vouchers, and OCR
negative-sign artifacts from receiving an unearned clear verdict. Phase 26 adds
deterministic invoice header monetary bound verification rules (ADR 0033)
detecting non-positive subtotals (`non_positive_subtotal`), negative tax amounts
(`negative_tax`), and invalid discounts (`invalid_discount`, negative or exceeding
subtotal) to prevent inverted billing offsets and extraction sign artifacts
from receiving an unearned clear verdict. Phase 27 adds deterministic commercial
rounding tolerances and fractional rounding bounds (ADR 0034) establishing
`DEFAULT_ROUNDING_TOLERANCE = Decimal("0.02")` to distinguish low-severity
`rounding_discrepancy` from high-severity material calculation errors across
header totals, line item amounts, and subtotal sums, while normalizing omitted
discount and tax fields on standard commercial invoices. Phase 28 adds
deterministic payment terms and due date consistency verification (ADR 0035)
detecting accelerated due dates (`severity="high"`) and extended due dates
(`severity="medium"`) across standard net, cash discount, and immediate payment
terms with weekend business-day roll normalization. Phase 29 restores GitHub Actions
CI workflow to 100% green status by eliminating trailing whitespace defects, enforcing
tracked file whitespace hygiene via test gates, and verifying end-to-end CI parity.
Phase 30 adds deterministic excessive credit window and due date bound verification
(ADR 0036) establishing `MAXIMUM_CREDIT_WINDOW_DAYS = 365` to detect vision/OCR year
hallucinations, multi-year warranty misextractions, and abnormal trade credit deferrals.
Phase 31 adds deterministic document type verification (ADR 0037) detecting non-invoice
documents (`document_type != "invoice"`, including `"purchase_order"` and `"unknown"`)
to prevent unearned clear verdicts on non-invoice instruments. Phase 32 adds
deterministic extraction uncertainty verification (ADR 0038) detecting declared
extraction ambiguities (`len(invoice.uncertainties) > 0`) to prevent unearned clear verdicts
when upstream extraction explicitly declares that extracted fields or the document could not be
determined with certainty. Phase 33 adds deterministic required invoice field completeness
verification (ADR 0039) requiring `invoice_number`, `invoice_date`, `currency`, and `total`
so sparse or empty extractions cannot clear vacuously when every field-dependent rule is
skipped. Phase 34 adds deterministic line item completeness verification (ADR 0040)
requiring a non-blank identity and a total price or derivable quantity-times-price
amount, and derives omitted line totals during subtotal verification instead of
skipping the check. Phase 35 adds deterministic vendor bank account checksum
verification (ADR 0041) enforcing ISO 13616 country lengths and mod-97
integrity for IBAN-shaped remit-to accounts. Phase 36 adds deterministic vendor
VAT identifier format verification (ADR 0042) enforcing per-country structure for
recognized EU/UK prefixes. Phase 37 adds deterministic ISO 4217 currency code
verification (ADR 0043) validating 3-letter currency codes against standard
active currencies.

The current and planned workflow is:

```text
ingestion -> OCR -> structured extraction -> verification -> explanation -> verdict
```

The implemented segment ends at the typed processing result and review display.
Later dependencies must point inward: API and graph orchestration may call domain
services and boundary protocols; external OCR, LLM, and persistence adapters
may implement those protocols; domain logic must not import FastAPI, LangGraph,
SQLite connection code, or vendor SDKs.

## Fixed stack

- Use `uv` exclusively for Python versions, dependencies, locking, and commands.
- Use FastAPI for the HTTP API.
- Use LangGraph for the Phase 2 extraction, Phase 3 verification, Phase 4
  explanation, and Phase 5 complete-processing graphs.
- Use the OpenAI Responses API through the typed `StructuredExtractor` protocol
  for Phase 2 vision extraction. Keep the model configurable with
  `VERIDOC_LLM_MODEL`; do not hardcode a model identifier.
- Use the OpenAI Responses API through the typed `FindingExplainer` protocol for
  optional Phase 4 explanation guidance. It receives only canonical verification
  findings, never OCR or document data; application code owns factual and
  numerical context and has a deterministic fallback.
- Tesseract is the selected version 1 OCR baseline and is integrated behind the
  typed `OCREngine` protocol in Phase 1. See ADR 0001 for limitations and
  Arabic/Latin installation and runtime instructions.
- Use SQLite behind the `InvoiceRepository` and
  `ReferenceDataAdminRepository` interfaces. Apply schema changes only through
  the Phase 8 forward-only migration ledger.
- Use SQLite behind the `ReviewCaseReader`/`ReviewCaseWriter`/
  `ReviewSessionStore` interfaces for the Phase 9 review store. It has its
  own forward-only migration ledger, fully independent of the reference-data
  ledger (ADR 0009); never share a table or migration between them without a
  new ADR.
- Use pytest for tests.

Do not replace the fixed stack without asking first. Add dependencies only when
the currently approved phase uses them, and commit `pyproject.toml` and `uv.lock`
together.

## Development commands

Run all commands from the repository root.

```bash
# Create or synchronize the environment from the committed lockfile.
uv sync --all-groups --locked

# Start the API locally.
uv run uvicorn veridoc.app:app --reload

# Run the complete test suite.
uv run pytest

# Run the focused health test.
uv run pytest tests/test_health.py
uv run pytest tests/test_app.py

# Run focused Phase 1 through Phase 9 boundary tests.
uv run pytest tests/test_ingestion_validation.py
uv run pytest tests/test_ingestion_storage.py
uv run pytest tests/test_request_body_limits.py
uv run pytest tests/test_upload_dependency_order.py
uv run pytest tests/test_fixtures.py
uv run pytest tests/test_ocr_models.py
uv run pytest tests/test_ocr_service.py
uv run pytest tests/test_ocr_api.py
uv run pytest tests/test_tesseract.py
uv run pytest tests/test_extraction_models.py
uv run pytest tests/test_extraction_config.py
uv run pytest tests/test_extraction_protocol.py
uv run pytest tests/test_extraction_graph.py
uv run pytest tests/test_extraction_service.py
uv run pytest tests/test_openai_responses.py
uv run pytest tests/test_extraction_api.py
uv run pytest tests/test_sqlite_repository.py
uv run pytest tests/test_verification_models.py
uv run pytest tests/test_verification_references.py
uv run pytest tests/test_verification_arithmetic.py
uv run pytest tests/test_verification_vendors.py
uv run pytest tests/test_verification_repository_checks.py
uv run pytest tests/test_verification_history.py
uv run pytest tests/test_verification_line_items.py
uv run pytest tests/test_verification_field_history.py
uv run pytest tests/test_verification_purchase_orders.py
uv run pytest tests/test_verification_service.py
uv run pytest tests/test_verification_graph.py
uv run pytest tests/test_explanation_models.py
uv run pytest tests/test_explanation_fallback.py
uv run pytest tests/test_explanation_protocol.py
uv run pytest tests/test_explanation_guardrails.py
uv run pytest tests/test_explanation_service.py
uv run pytest tests/test_explanation_config.py
uv run pytest tests/test_openai_explanations.py
uv run pytest tests/test_explanation_graph.py
uv run pytest tests/test_processing_models.py
uv run pytest tests/test_processing_verdict.py
uv run pytest tests/test_processing_graph.py
uv run pytest tests/test_processing_service.py
uv run pytest tests/test_processing_dependencies.py
uv run pytest tests/test_processing_api.py
uv run pytest tests/test_processing_integration.py
uv run pytest tests/test_request_context.py
uv run pytest tests/test_review_page.py
uv run pytest tests/test_distribution_check.py
uv run pytest tests/test_documentation.py
uv run pytest tests/test_administration_models.py
uv run pytest tests/test_administration_auth.py
uv run pytest tests/test_sqlite_migrations.py
uv run pytest tests/test_administration_sqlite_invoices.py
uv run pytest tests/test_administration_sqlite_purchase_orders.py
uv run pytest tests/test_administration_sqlite_import.py
uv run pytest tests/test_administration_invoice_api.py
uv run pytest tests/test_administration_purchase_order_api.py
uv run pytest tests/test_administration_import_api.py
uv run pytest tests/test_reference_data_maintenance.py
uv run pytest tests/test_administration_cli.py
uv run pytest tests/test_review_models.py
uv run pytest tests/test_review_transitions.py
uv run pytest tests/test_review_authorization.py
uv run pytest tests/test_review_protocol.py
uv run pytest tests/test_review_config.py
uv run pytest tests/test_review_auth.py
uv run pytest tests/test_review_schema.py
uv run pytest tests/test_review_sqlite_migrations.py
uv run pytest tests/test_review_sqlite_repository.py
uv run pytest tests/test_review_persistence_concurrency.py
uv run pytest tests/test_review_data_maintenance.py
uv run pytest tests/test_review_cli.py
uv run pytest tests/test_review_api.py
uv run pytest tests/test_review_session_api.py
uv run pytest tests/test_review_case_creation_api.py
uv run pytest tests/test_review_case_listing_api.py
uv run pytest tests/test_review_case_detail_api.py
uv run pytest tests/test_review_case_assignment_api.py
uv run pytest tests/test_review_case_escalation_api.py
uv run pytest tests/test_review_case_decision_api.py
uv run pytest tests/test_review_api_error_contracts.py
uv run pytest tests/test_review_console_page.py
uv run pytest tests/test_review_case_creation_integration.py
uv run pytest tests/test_review_authorization_integration.py
uv run pytest tests/test_review_retry_recovery_integration.py
uv run pytest tests/test_deployment_limits.py
uv run pytest tests/test_scanning.py
uv run pytest tests/test_clamav_scanner.py
uv run pytest tests/test_quarantine.py
uv run pytest tests/test_quarantine_cli.py
uv run pytest tests/test_upload_scanning.py
uv run pytest tests/test_readiness.py
uv run pytest tests/test_telemetry.py
uv run pytest tests/test_telemetry_redaction.py
uv run pytest tests/test_container_packaging.py
uv run pytest tests/test_deployment_maintenance.py
uv run pytest tests/test_evaluation_models.py
uv run pytest tests/test_evaluation_manifest.py
uv run pytest tests/test_evaluation_ocr_metrics.py
uv run pytest tests/test_evaluation_extraction_metrics.py
uv run pytest tests/test_evaluation_verification_metrics.py
uv run pytest tests/test_evaluation_identity.py
uv run pytest tests/test_evaluation_runner.py
uv run pytest tests/test_evaluation_decision.py
uv run pytest tests/test_evaluation_cli.py
uv run pytest tests/test_vendor_models.py
uv run pytest tests/test_sqlite_vendor_repository.py
uv run pytest tests/test_vendor_resolution.py
uv run pytest tests/test_verification_vendor_rules.py
uv run pytest tests/test_administration_sqlite_vendors.py
uv run pytest tests/test_administration_vendor_api.py
uv run pytest tests/test_evaluation_corpus.py
uv run pytest tests/test_administration_audit.py
uv run pytest tests/test_review_evidence.py
uv run pytest tests/test_review_evidence_cli.py
uv run pytest tests/test_review_case_evidence_api.py
uv run pytest tests/test_verification_staleness.py
uv run pytest tests/test_verification_future_dates.py
uv run pytest tests/test_verification_duplicate_line_items.py
uv run pytest tests/test_verification_invoice_totals.py
uv run pytest tests/test_verification_line_item_amounts.py
uv run pytest tests/test_verification_header_amounts.py
uv run pytest tests/test_verification_arithmetic.py
uv run pytest tests/test_verification_payment_terms.py
uv run pytest tests/test_verification_due_date_bounds.py
uv run pytest tests/test_verification_document_type.py
uv run pytest tests/test_verification_uncertainties.py
uv run pytest tests/test_verification_completeness.py
uv run pytest tests/test_verification_line_item_completeness.py
uv run pytest tests/test_verification_bank_account.py
uv run pytest tests/test_verification_tax_id.py

# Inspect the reference-data maintenance interface.
uv run veridoc-reference --help

# Inspect the review-store maintenance interface.
uv run veridoc-review --help

# Inspect the automated backup and deployment maintenance interface.
uv run veridoc-backup --help

# Inspect the evaluation and benchmark interface.
uv run veridoc-evaluate --help

# Check lint and formatting.
uv run ruff check .
uv run ruff format --check .

# Check production type contracts.
uv run mypy

# Run the full branch-coverage gate.
uv run pytest --cov=veridoc

# Confirm pyproject.toml and uv.lock agree.
uv lock --check

# Audit the synchronized third-party environment.
uv run pip-audit

# Build and validate distribution metadata.
uv build --clear
uv run twine check dist/*
uv run python scripts/check_distribution.py

# Apply formatting when needed.
uv run ruff format .
```

Mypy strictly checks `src/veridoc`. Runtime-negative tests deliberately exercise
Pydantic coercion and rejection paths, so pytest remains their validation gate.

Add runtime dependencies with `uv add <package>` and development dependencies
with `uv add --dev <package>`. Never use pip, Conda, Poetry, Pipenv, or a
`requirements.txt` file as the primary dependency workflow.

## Atomic commit protocol

Every commit must be the smallest meaningful, independently reviewable change
that leaves the repository coherent.

1. Select one tiny logical change and state its intended commit purpose.
2. Edit only the files needed for that purpose.
3. Run the most focused relevant test and every configured lint, format, type,
   import, lock, or documentation check that applies.
4. Run `git status --short` and `git diff`.
5. Stage only named files; never use `git add .` or `git add -A`.
6. Run `git diff --staged` and confirm it contains exactly one concern.
7. Commit immediately with a specific Conventional Commit message.
8. Run `git status --short`; it must be empty before the next change.

Keep one concern per commit. Split dependency additions, behaviors, substantial
test groups, refactors, and independent documentation topics. A behavior and a
small inseparable test may share a commit when separating them would leave a
broken or misleading state. Never accumulate completed changes for a later bulk
commit.

Do not squash, amend, reorder, rebase, or otherwise rewrite commits unless the
user explicitly requests it. Do not create WIP, empty, placeholder, or knowingly
failing commits. Do not make unrelated "while here" edits. Preserve user changes
and stop if they overlap the current change in a way that cannot be isolated.

Use these commit prefixes: `feat:`, `fix:`, `test:`, `docs:`, `chore:`, and
`refactor:`. Add a body when the reason or tradeoff is not obvious.

After each commit, report its short hash and message, purpose, changed files,
validation evidence, and clean-tree status. Before starting the next change,
state its exact intended purpose.

## Testing expectations

- Add focused tests with every behavior change unless the commit has no testable
  behavior.
- Keep unit tests close to deterministic domain behavior and node-level tests
  focused on one graph stage.
- Test error paths at every I/O boundary when that boundary is introduced.
- Add a small number of high-value graph integration scenarios rather than a
  broad shallow end-to-end suite.
- Mock the OCR engine protocol, `StructuredExtractor`, `FindingExplainer`, OpenAI
  client, remote storage, and other external services. Tests must not require
  credentials, network access, or an installed Tesseract executable. Complete
  processing tests must retain the real typed graph and deterministic services;
  at least one Phase 6 ASGI scenario must retain real dependency composition and
  temporary SQLite reference data.
- Administration API tests must inject the repository protocol and synthetic
  credentials. Migration, CRUD, import, backup, restore, and CLI tests must use
  temporary SQLite paths and must not touch a configured developer database.
- Test authentication failures before storage resolution, bounded import
  rejection before parsing/writing, transactional conflict behavior, migration
  compatibility, incomplete maintenance schemas, and restore integrity/atomicity
  at those boundaries.
- Review tests must inject a fictional `ReviewActorDirectory` and a temporary
  or in-memory `SQLiteReviewRepository`, never a real operator actor file.
  Prove a rejected actor, missing/invalid session, or CSRF/origin failure
  never resolves the processing pipeline or a review-store write; prove
  every mutation's `expected_version` and `Idempotency-Key` guards; and
  prove the console page renders every fetched value through
  `textContent`/`createTextNode`, never `innerHTML`.
- Use only deterministic synthetic or appropriately licensed fixtures. Never
  copy real invoice or customer data into tests.
- Run the full suite after dependency, cross-cutting, or graph integration
  changes and before completing a phase.

For documentation-only changes, run `uv run pytest tests/test_documentation.py`,
verify every referenced command, and run the focused health test when the
documented development workflow is affected.

## Documentation expectations

`README.md` is the concise user and contributor entry point. The current
documentation set is:

- `CHANGELOG.md` for completed version scope and unreleased changes;
- `docs/architecture.md` for current boundaries and the explicitly planned flow;
- `docs/development.md` for setup, commands, configuration, and workflow;
- `docs/testing.md` for tests, fixtures, mocks, and required evidence;
- `docs/data-and-security.md` for data, secret, logging, upload, and retention
  rules;
- `docs/api.md` for implemented endpoints and limitations;
- `docs/roadmap.md` for approved work and later unapproved phase candidates;
- `docs/phase-9-plan.md` for the approved Phase 9 design, exact atomic commit
  sequence, verification checkpoints, and approval boundary — every item in
  its sequence is implemented;
- `docs/release-evidence.md` for local phase-gate results and evidence
  boundaries;
- `docs/decisions/README.md` for ADR conventions and the decision index.
- `docs/decisions/0001-use-tesseract-for-v1.md` for the OCR baseline decision.
- `docs/decisions/0002-use-openai-responses-for-phase-2.md` for the extraction
  provider decision.
- `docs/decisions/0003-use-sqlite-for-phase-3-reference-data.md` for the local
  reference-data persistence decision.
- `docs/decisions/0004-use-validated-llm-proposals-for-explanations.md` for the
  explanation-provider safety decision.
- `docs/decisions/0005-use-review-required-processing-verdicts.md` for the
  deterministic processing-verdict decision.
- `docs/decisions/0006-use-bearer-token-for-local-administration.md` for the
  local administration authentication decision.
- `docs/decisions/0007-use-forward-only-sqlite-migrations.md` for the schema
  evolution decision.
- `docs/decisions/0008-use-local-actor-file-and-http-only-sessions-for-review.md`
  for the review actor/session/CSRF design decision.
- `docs/decisions/0009-use-immutable-versioned-review-records.md` for the
  immutable versioned review-record decision.
- `docs/decisions/0010-defer-automated-review-retention-and-purge.md` for the
  deferred review retention/purge decision.
- `docs/decisions/0011-use-local-container-for-phase-10-deployment.md` for the
  container runtime deployment decision.
- `docs/decisions/0012-threat-model-and-data-classification.md` for the
  threat model and data classification decision.
- `docs/decisions/0013-local-identity-with-proxy-tls.md` for the
  proxy-terminated TLS, local identity, and loopback administration decision.
- `docs/decisions/0014-runtime-secret-injection-and-rotation.md` for the
  runtime secret injection and rotation decision.
- `docs/decisions/0015-encrypted-single-writer-storage.md` for the
  encrypted single-writer SQLite storage and backup retention decision.
- `docs/decisions/0016-scan-uploads-before-decoding.md` for the
  pre-decode upload scanning and quarantine decision.
- `docs/decisions/0017-operational-only-telemetry.md` for the
  operational telemetry export and redaction decision.
- `docs/decisions/0018-preregistered-evaluation-protocol-and-thresholds.md` for
  the preregistered evaluation protocol and acceptance thresholds decision.
- `docs/decisions/0019-provider-identity-capture-and-drift-triggers.md` for the
  frozen provider-identity capture and drift-trigger decision.
- `docs/decisions/0020-corpus-governance-and-synthetic-manifest-schema.md` for
  the corpus governance, SHA-256 manifest, and synthetic data decision.
- `docs/decisions/0021-vendor-master-registry-and-schema.md` for the vendor
  master registry schema decision.
- `docs/decisions/0022-multi-attribute-vendor-entity-resolution.md` for the
  multi-attribute cascading entity resolution decision.
- `docs/decisions/0023-deterministic-vendor-and-bank-reconciliation-rules.md`
  for the deterministic bank account and tax ID reconciliation decision.
- `docs/decisions/0024-expand-synthetic-corpus-to-slice-minimums.md` for the
  corpus slice-minimum expansion and committed construction decision.
- `docs/decisions/0025-auditor-evidence-export-for-review-cases.md` for the
  digest-bound auditor evidence bundle design.
- `docs/decisions/0026-one-sided-po-ceilings-and-normalized-duplicates.md` for
  the authorization-ceiling PO matching and canonical invoice-number decision.
- `docs/decisions/0027-append-only-admin-audit-log.md` for the append-only
  administration audit log decision.
- `docs/decisions/0028-stale-invoice-detection.md` for the 90-day stale invoice
  detection rule, exclusion rationale, and fraud model.
- `docs/decisions/0029-future-invoice-date-detection.md` for the future invoice
  date detection rule, cutoff evasion rationale, and fraud model.
- `docs/runbook.md` for deployment operations, container management, incident
  response, backup/restore drills, and secret rotation.
- `tests/fixtures/README.md` for deterministic fictional fixture use and
  extension guidance.

Do not claim that planned endpoints or later-phase capabilities already exist.

Update documentation with the related feature or in the immediately following
focused documentation commit. Link between documents instead of copying large
sections. Use `docs/decisions/` for meaningful architecture decisions with
title, status, context, decision, alternatives, and consequences; do not create
ADRs for trivial choices.

Update this guide when commands, package boundaries, test conventions, required
checks, phase status, or architectural decisions change. A workflow change must
update this file in the same commit when inseparable or in the immediately
following documentation commit.

## Security and data rules

- Never commit real invoices, production documents, personal information,
  customer data, credentials, or confidential business data.
- Commit only synthetic, fictional, programmatically generated, or appropriately
  licensed public fixtures.
- Never commit `.env`; keep only safe placeholders in `.env.example`.
- Read configuration from the environment and validate required values before
  the configured external boundary is invoked.
- Do not log document bodies, secrets, credentials, or sensitive extracted
  fields. Use correlation identifiers and stage names for operational context.
- Validate total request and file sizes, content type, signature, per-page and
  cumulative pixel bounds, and filenames before expensive parsing or external
  dependency construction at the implemented upload boundary. Enforce the
  normalized-image bundle size while encoding, before retaining an oversized
  result.
- Treat extracted provider values as untrusted: bound decimals before arithmetic,
  require evidence pages to exist, and ground supplied OCR spans in normalized
  page text before verification.
- Bound extraction and explanation provider calls to the fixed 120-second
  application deadline and close request-scoped provider clients at dependency
  teardown.
- Bound streaming reads, isolate temporary files, clean them up deterministically,
  and document ephemeral retention behavior.
- Public errors must not expose internal paths, stack traces, secrets, or raw
  document content.
- Require `VERIDOC_ADMIN_TOKEN` only at the administration boundary, hash both
  credential values to fixed-length SHA-256 digests before constant-time
  comparison, never accept it in URLs or bodies, and resolve storage only after
  authentication succeeds. Restrict reference-data administration to loopback
  callers (`127.0.0.1`, `::1`, `localhost`) to prevent remote exposure.
- Bound administration create/update JSON bodies and import files to 1 MiB
  before parsing; imports allow 500 total records and 200 line items per record.
  Preserve immutable provenance and apply bulk writes in one transaction.
- Treat local SQLite files and backups as sensitive reference data. Restore only
  while the service is stopped, reject live WAL/SHM/rollback-journal sidecars,
  keep online backup sources and published snapshots at their original schema
  version, and replace a database or backup only after database and foreign-key
  integrity, migration-history, required-schema, and persisted-row semantic
  checks pass. Keep the 2 most recent verified backups per store when pruning.
- Require `VERIDOC_REVIEW_ACTORS_FILE` and `VERIDOC_REVIEW_ORIGIN` (an exact
  HTTPS origin) at the review boundary; compare presented credentials to
  stored digests with a constant-time scan over every actor, never
  short-circuiting on the first match. Never accept a review credential in a
  URL or query value, and never return a raw credential or session token in
  a response body.
- Require session, CSRF (`X-CSRF-Token` matching a non-`HttpOnly` cookie),
  and exact-origin checks before resolving any review repository or
  processing dependency, including the untrusted document upload path.
  Reject missing session cookies before origin, actor-directory, or store
  resolution on protected reads and logout. Bound assignment, escalation,
  and decision JSON bodies to 32 KiB before parsing or authentication.
- Treat the review database as sensitive review data, fully independent of
  the reference database and its migration ledger. Every review case's
  snapshot is immutable and digest-verified; every mutation appends one
  event under an `expected_version` guard and an `Idempotency-Key` — never
  edit a case or event in place. Case-detail reads must verify creator,
  timestamps, state, version, and assignee against the event chain;
  maintenance must bind idempotency metadata to the exact result event and
  reject inconsistent histories without silently repairing them.
- Render every value a review route returns with DOM text nodes only
  (`textContent`/`createTextNode`); never use `innerHTML` in the review
  console, since extracted document content is untrusted.
- Container runtime artifacts must use a pinned base image, non-root execution
  (`veridoc` UID 10001), non-leaking runtime secret injection via entrypoint,
  and dedicated `/data` and `/secrets` mounts.
- Quarantine suspicious uploads in isolated storage with declared retention
  and automatic expired disposal before document decoding.
- Telemetry exported at `/metrics` must contain operational counts and latencies
  only; document bytes, extracted text, PII, and credentials must be redacted.

## Phase boundaries

- Phase 0: repository hygiene, `uv` scaffold, FastAPI application, typed health
  endpoint, focused tests, and accurate initial documentation. **Complete.**
- Phase 1: safe ingestion and one documented OCR baseline. **Complete.**
- Phase 2: typed invoice extraction and LangGraph state/node. **Complete.**
- Phase 3: SQLite repository and deterministic/statistical verification.
  **Complete.**
- Phase 4: evidence-grounded explanation with deterministic fallback.
  **Complete.**
- Phase 5: complete processing API and minimal review interface. **Complete.**
- Phase 6: final integration, documentation, and operational pass. **Complete.**
- Phase 7: release engineering and reproducible quality gates. **Complete.**
- Phase 8: controlled local reference-data administration, migrations, bounded
  imports, and backup/restore. **Complete.**
- Phase 9: per-actor authenticated, persistent review/audit workflow —
  immutable snapshots, append-only events, session/CSRF-protected routes,
  and a browser console, in a store independent of reference data.
  **Complete.**
- Phase 10: deployment and operational security. **Complete.**
- Phase 11: evaluation and production-readiness decision. **Complete.**
- Phase 12: authoritative vendor registry, entity resolution, and bank
  reconciliation. **Complete.**
- Phase 13: evaluation remediation through corpus expansion to preregistered
  slice minimums. **Complete.** See `docs/roadmap.md` for its boundaries.
- Phase 14: measured re-verification and readiness decision update.
  **Planned; blocked on a Tesseract-equipped operator environment.**
- Phase 15: auditor evidence export for review cases. **Complete.**
- Phase 16: reconciliation precision (one-sided PO ceilings, normalized
  duplicate identity). **Complete.**
- Phase 17: reference-data audit trail for administration mutations.
  **Complete.**
- Phase 18: operator surface completion (vendor CLI writes, console
  pagination). **Complete.**
- Phase 19: reference CLI record completion (invoice/purchase-order
  writes). **Complete.**
- Phase 20: review operator inspection, console filtering, and session
  lifecycle management. **Complete.**
- Phase 21: stale invoice detection — deterministic `stale_invoice` verification
  rule for backdated or resubmitted invoices with no PO reference (ADR 0028).
  **Complete.**
- Phase 22: future invoice date detection — deterministic `future_invoice_date`
  verification rule for post-dated invoices (ADR 0029). **Complete.**
- Phase 23: duplicate line item detection — deterministic `duplicate_line_item`
  verification rule for repeated line items within an invoice (ADR 0030). **Complete.**
- Phase 24: non-positive invoice total detection — deterministic `non_positive_invoice_total`
  verification rule for zero and negative invoice totals (ADR 0031). **Complete.**
- Phase 25: non-positive line item detection — deterministic `non_positive_line_item`
  verification rule for zero and negative line item amounts, quantities, and unit prices (ADR 0032). **Complete.**
- Phase 26: invoice header monetary bounds — non-positive subtotals, negative tax,
  and invalid discounts (ADR 0033). **Complete.**
- Phase 27: arithmetic rounding tolerances and fractional rounding bounds
  (ADR 0034). **Complete.**
- Phase 28: payment terms and due date consistency (ADR 0035). **Complete.**
- Phase 29: GitHub Actions CI restoration and whitespace hygiene (ADR
  persistence through test gates). **Complete.**
- Phase 30: excessive credit window and due date bounds (ADR 0036). **Complete.**
- Phase 31: document type verification (ADR 0037). **Complete.**
- Phase 32: extraction uncertainty verification (ADR 0038). **Complete.**
- Phase 33: required invoice field completeness verification (ADR 0039). **Complete.**
- Phase 34: line item completeness and derived subtotal verification (ADR 0040).
  **Complete.**
- Phase 35: vendor bank account checksum verification (ADR 0041). **Complete.**
- Phase 36: vendor VAT identifier format verification (ADR 0042). **Complete.**
- Phase 37: ISO 4217 currency code verification (ADR 0043). **Complete.**

Phases 0 through 13 and Phases 15 through 37 are complete. Phase 14 awaits its
environment. Before any later phase, inspect the repository, run the existing
suite, present the implementation and commit plan, identify documentation changes,
and wait for explicit approval. The same rule applies to any future phase's
approval.
