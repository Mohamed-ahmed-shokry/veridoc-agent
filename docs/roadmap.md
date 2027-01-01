# Project Roadmap

Veridoc Version 1 invoice and purchase-order reconciliation is complete through
Phase 6. Phase 7 release-engineering hardening, Phase 8 controlled local
reference-data administration, Phase 9's persistent, authenticated review
workflow, Phase 10 deployment and operational security, and Phase 11 evaluation
and production-readiness decision are also complete. Later phases are planning
boundaries only and require separate approval before implementation.

## Phase status

| Phase | Scope | Status |
| --- | --- | --- |
| 0-6 | Version 1 application, processing workflow, integration, and documentation | Complete |
| 7 | Release engineering and reproducible quality gates | Complete |
| 8 | Controlled reference-data administration | Complete |
| 9 | Persistent, authenticated review and audit workflow | Complete |
| 10 | Deployment and operational security | Complete |
| 11 | Evaluation, performance, and production-readiness decision | Complete |
| 12 | Authoritative vendor registry, entity resolution, and bank reconciliation | Complete |
| 13 | Evaluation remediation through corpus expansion | Complete |
| 14 | Measured re-verification and readiness decision update | Planned; blocked on a Tesseract-equipped operator environment |
| 15 | Auditor evidence export for review cases | Complete |
| 16 | Reconciliation precision: one-sided PO ceilings and normalized duplicates | Complete |
| 17 | Reference-data audit trail for administration mutations | Complete |
| 18 | Operator surface completion: vendor CLI writes and console pagination | Complete |
| 19 | Reference CLI record completion: invoice and purchase-order writes | Complete |
| 20 | Review operator inspection, console filtering, and session lifecycle | Complete |
| 21 | Stale invoice detection rule (ADR 0028) | Complete |
| 22 | Future invoice date detection rule (ADR 0029) | Complete |
| 23 | Duplicate line item detection rule (ADR 0030) | Complete |
| 24 | Non-positive invoice total detection rule (ADR 0031) | Complete |
| 25 | Non-positive line item detection rule (ADR 0032) | Complete |
| 26 | Invoice header monetary bounds: subtotal, tax, and discount rules (ADR 0033) | Complete |
| 27 | Invoice arithmetic tolerances and fractional rounding bounds (ADR 0034) | Complete |
| 28 | Payment terms and due date consistency verification (ADR 0035) | Complete |
| 29 | CI Quality Gate Restoration & Tracked Whitespace Hygiene | Complete |
| 30 | Excessive credit window and due date bound verification (ADR 0036) | Complete |
| 31 | Document type verification (ADR 0037) | Complete |
| 32 | Extraction uncertainty verification (ADR 0038) | Complete |
| 33 | Required invoice field completeness verification (ADR 0039) | Complete |
| 34 | Line item completeness and derived subtotal verification (ADR 0040) | Complete |
| 35 | Vendor bank account checksum verification (ADR 0041) | Complete |
| 36 | Vendor VAT identifier format verification (ADR 0042) | Complete |
| 37 | ISO 4217 currency code verification (ADR 0043) | Complete |
| 38 | Excessive tax amount verification (ADR 0044) | Complete |
| 39 | Invoice number format & placeholder verification (ADR 0045) | Complete |
| 40 | Line-item derived unit price arithmetic verification (ADR 0046) | Complete |
| 41 | Cross-field vendor country and bank account consistency verification (ADR 0047) | Complete |
| 42 | Purchase order number format and placeholder verification (ADR 0048) | Complete |
| 43 | OCR and extraction confidence threshold verification (ADR 0049) | Complete |
| 44 | Extraction evidence grounding verification (ADR 0050) | Complete |
| 45 | Vendor name and registry consistency verification (ADR 0051) | Complete |
| 46 | Historical currency consistency verification (ADR 0052) | Complete |
| 47 | Historical effective tax rate consistency verification (ADR 0053) | Complete |
| 48 | Potential duplicate invoice detection (ADR 0054) | Complete |
| 49 | Cumulative purchase-order line-item quantity ceiling verification (ADR 0055) | Complete |
| 50 | Normalized purchase-order number matching (ADR 0056) | Complete |
| 51 | Derived unit-price purchase-order reconciliation (ADR 0057) | Complete |
| 52 | Historical effective discount rate consistency verification (ADR 0058) | Complete |
| 53 | Historical purchase-order presence consistency verification (ADR 0059) | Complete |
| 54 | Historical credit window consistency verification (ADR 0060) | Complete |
| 55 | Purchase-order line-item total-price ceiling verification (ADR 0061) & `orjson` CVE remediation | Complete |
| 56 | Cross-vendor shared bank account collision detection (ADR 0062) | Complete |
| 57 | Cross-vendor shared tax ID collision detection (ADR 0063) | Complete |
| 58 | Derived historical unit-price line-item statistics (ADR 0064) | Complete |
| 59 | Normalized historical payment-terms consistency (ADR 0065) | In progress |

## Phase 7: release engineering

Phase 7 improves confidence in the existing Version 1 behavior without adding
invoice-processing features or changing its public API.

Completed deliverables:

- configure a strict type checker for the production package while pytest
  validates runtime-negative model tests;
- measure branch-aware test coverage and set an evidence-based minimum gate;
- add CI for locked dependency sync, lint, format, types, tests, lock validation,
  package build, and separate installed wheel/source-distribution smoke testing;
- add dependency vulnerability auditing with documented handling for findings;
- validate source and wheel package contents and metadata;
- create a concise changelog for the completed Version 1 phases;
- keep development, testing, README, and agent commands synchronized; and
- run the complete release gate from a clean worktree.

The verified local completion snapshot is recorded in
[release evidence](release-evidence.md).

Expected atomic commit sequence:

1. Add the type-checker dependency and configuration with the updated lockfile.
2. Correct one focused group of type errors per commit until the gate passes.
3. Add coverage tooling and record the measured baseline.
4. Set the minimum coverage gate and document its rationale.
5. Add one CI workflow containing the verified local quality commands.
6. Add dependency-audit tooling and its documented command.
7. Add package-content plus isolated wheel and source-distribution verification.
8. Add the Version 1 changelog.
9. Synchronize project and operating documentation.
10. Run and record the complete Phase 7 completion gate.

Phase 7 explicitly excludes Docker/container choices, cloud deployment,
authentication, database administration endpoints, review persistence, and a
license selection. Each changes operational or legal scope and belongs to a
separately approved phase or decision.

## Phase 8: controlled reference-data administration

Implemented scope:

- authenticated local administration boundary for fictional/approved invoice
  history and purchase orders;
- validated import with dry-run and atomic replacement behavior;
- explicit schema migrations and backup/restore procedures;
- conflict, provenance, and retention metadata; and
- safe list/add/update/delete APIs that never expose document bodies.

[ADR 0006](decisions/0006-use-bearer-token-for-local-administration.md) selects
the local authentication model, and
[ADR 0007](decisions/0007-use-forward-only-sqlite-migrations.md) selects the
migration strategy. Processing uses `InvoiceRepository`; administration uses
the separate `ReferenceDataAdminRepository` boundary implemented by the same
local SQLite adapter.

Selected boundaries:

- administrative HTTP routes use a dedicated bearer token read from the
  process environment and compared in constant time;
- every managed record has a server identifier plus source, external identifier,
  creation/update time, and optional retention date;
- bulk JSON imports are bounded and fully validated before one SQLite
  transaction, with dry-run and explicit reject, skip, or replace conflicts;
- numbered forward-only migrations upgrade existing local databases;
- backup and restore use SQLite's online backup API plus atomic replacement; and
- administrative responses contain structured reference facts and metadata,
  never uploaded document bytes, OCR text, or model prompts.

Implemented atomic sequence:

1. Recorded the authentication and migration decisions.
2. Added migration tracking and provenance columns with upgrade tests.
3. Added bounded administrative models.
4. Added invoice and purchase-order CRUD in separate repository commits.
5. Added atomic import and conflict handling.
6. Added authentication and one endpoint group per focused commit.
7. Added backup and restore tooling plus its console entry point.
8. Synchronized configuration, API, architecture, development, testing,
   security, changelog, README, and operating guidance.
9. Ran and recorded the complete Phase 8 gate and evidence snapshot.

Phase 8 excludes persistent reviewer workflow, user accounts, role management,
remote database services, production deployment, and document storage. Those
remain later-phase decisions.

The numbered sequences for candidate phases are dependency-ordered work
packages, not commit boundaries. After approval and a fresh repository audit,
each package must be expanded into an exact atomic commit plan. Every behavior,
schema change, adapter, test group, operations control, and documentation topic
must follow the repository's smallest independently verified commit protocol.

## Phase 9: persistent, authenticated review and audit workflow

Status: complete.

The approved design, security decisions, and exact atomic commit sequence are
recorded in the
[Phase 9 approval and implementation plan](phase-9-plan.md); every item in
that plan's sequence is implemented. This section is retained as a design
record; see [architecture](architecture.md) and [the API guide](api.md) for
what actually shipped, and [release evidence](release-evidence.md) for the
verified completion gate.

Goal: add an accountable human-review workflow while preserving the current
processing result as immutable evidence. A `clear` processing verdict remains
distinct from human approval, and no reviewer action may rewrite extraction,
canonical findings, explanations, or the deterministic verdict. This goal is
met: every review case stores a digest-verified, immutable `ProcessingResult`
snapshot, and every subsequent change is an appended event, never an edit.

Entry criteria (satisfied):

- explicit user approval for Phase 9 after a fresh Phase 0-8 release gate;
- synthetic data only until the later deployment and privacy controls are
  approved — Phase 9 tests and fixtures use only fictional actor secrets and
  synthetic documents.

Mandatory design gates before schema, API, or UI implementation (satisfied):

- [ADR 0008](decisions/0008-use-local-actor-file-and-http-only-sessions-for-review.md)
  covers actor identity, session lifecycle, roles, and authorization checks;
- [ADR 0009](decisions/0009-use-immutable-versioned-review-records.md) covers
  immutable snapshots, status transitions, reason requirements, optimistic
  concurrency, idempotency, and the review-store topology and recovery
  boundary;
- [ADR 0010](decisions/0010-defer-automated-review-retention-and-purge.md)
  covers review-record retention: metadata reserved but not enforced, no
  automated purge, and no case-deletion route.

Implemented deliverables:

- strict review-case, assignment, decision, and append-only audit-event models;
- a persistence-neutral `ReviewRepository` protocol and a forward-only SQLite
  implementation isolated from reference-data repository interfaces;
- a separately configured review database with its own migration ledger and
  maintenance commands, preserving the rule that the reference database never
  stores processing results; co-location requires an explicit ADR and security-
  boundary update rather than an implicit schema migration;
- immutable storage of the complete processing result plus its schema version,
  creation time, correlation identifier, and content digest;
- a trusted creation boundary that accepts a bounded document and idempotency
  key, runs the approved processing pipeline server-side, and atomically stores
  its result with the initial `case_created` event; clients cannot submit or
  replace canonical extraction, finding, explanation, or verdict fields;
- an explicit state machine for unassigned, assigned, decided, and escalated
  cases, with authorized transitions and required reason text;
- authenticated, bounded APIs for case creation, list/detail views, assignment,
  and decisions, with version preconditions preventing lost updates;
- a review UI that renders canonical evidence safely and submits decisions
  without changing canonical processing facts, using an explicitly selected
  credential transport with expiry and logout; cookie-based sessions require
  `HttpOnly`, `Secure`, and `SameSite` controls plus CSRF and origin validation,
  and no credential may be embedded or stored in browser `localStorage` or
  `sessionStorage`; and
- backup/restore, migration, retention, and operational documentation for the
  new review store.

Implemented delivery sequence: the same dependency order below was followed,
expanded into the 60-item delivery map recorded in the
[Phase 9 plan](phase-9-plan.md). Its completion record identifies one
co-delivered dependency fix and one unrelated launch-file commit; history was
not rewritten. The sequence covers ADRs, then domain models and transition
policy, the review-store protocol and dedicated SQLite implementation
(cases/snapshots, then append-only events, then idempotency keys and
sessions), authentication and authorization dependencies ahead of storage,
one bounded API group at a time (session, then case creation, list, detail,
assignment, escalation, decision), the authenticated console UI, integration
and packaging tests, and finally documentation and completion evidence:

1. Record the actor/authentication, review-record, and retention decisions as
   separate ADR commits.
2. Add strict review identifiers, snapshots, states, decisions, and event models.
3. Add and test the pure review transition policy.
4. Add the `ReviewRepository` protocol and typed conflict/unavailable errors.
5. Add the dedicated review-store configuration and one migration for review
   cases and immutable processing snapshots.
6. Add one migration for append-only events and required indexes.
7. Implement idempotent case creation from server-produced processing results,
   with digest verification and the initial event in one transaction.
8. Implement assignment with optimistic concurrency.
9. Implement decisions and escalation with append-only event creation in the
   same transaction.
10. Add authentication and authorization dependencies before storage
    resolution.
11. Add one bounded API group at a time: create/list/detail, assignment, then
    decisions.
12. Extend the review UI for authenticated case work with the approved session,
    CSRF/origin, expiry, and logout behavior, without embedding secrets or
    trusting provider prose.
13. Extend maintenance validation and backup/restore for review data.
14. Synchronize API, architecture, security, development, testing, changelog,
    README, and operating guidance.
15. Run and record the complete Phase 9 release gate from a clean worktree.

Required verification (delivered):

- model and state-machine tests for every allowed and forbidden transition;
- authorization tests proving rejected actors cannot resolve storage or learn
  case contents;
- ASGI-transport tests covering login/session transport, CSRF and origin
  rejection, expiry, and logout, plus a structural markup test proving the
  console page never uses `innerHTML`; no real browser or HTTPS-terminating
  proxy was used, so browser cookie enforcement and storage inspection remain
  outside the recorded local evidence;
- transaction and race tests for duplicate creation, concurrent assignment,
  repeated decisions, stale versions, and event ordering;
- boundary tests proving retries return the original case while client-supplied
  canonical processing fields are rejected before persistence;
- persistence tests proving stored processing snapshots and prior audit events
  cannot be updated through supported interfaces;
- malformed-row, migration, backup, restore, and retention-policy tests using
  temporary databases;
- recovery tests proving the documented reference and review backup boundaries
  cannot silently produce a mixed or incomplete restored state; and
- ASGI integration tests using synthetic documents and identities only, plus
  the existing full quality, coverage, audit, and distribution gates.

Exit criteria (met):

- every review decision is attributable to an authenticated actor and linked to
  an immutable processing snapshot;
- case creation and every later state change create durable ordered events in
  their respective transactions;
- concurrency conflicts fail safely without lost updates or duplicate events;
- retention and recovery behavior is documented and verified locally; and
- release evidence states the limits of the chosen local identity and storage
  model without claiming production readiness.

Explicit non-goals: payment execution, accounting-system writes, automatic
approval, mutable canonical findings, generic workflow automation, multi-tenant
deployment, SSO, production TLS, and real customer documents. Deployment-grade
identity and infrastructure remain Phase 10 concerns.

## Phase 10: deployment and operational security

Status: complete.

The approved design, security decisions, container packaging, and maintenance
automation are implemented per ADRs 0011-0017 and documented in the
[Phase 10 operations runbook](runbook.md); every planned deliverable in this
section is completed. See [architecture](architecture.md), [the API guide](api.md),
and [release evidence](release-evidence.md) for the verified completion gate.

Goal: create one reproducible, security-reviewed deployment profile for the
approved application scope. A container, manifest, or successful health check is
not evidence of production readiness; the selected environment must demonstrate
identity, transport, secret, storage, recovery, and privacy controls. This goal
is met: the container deployment profile, loopback admin restriction, OCR
readiness probe, rate/concurrency limits, pre-decode quarantine scanning,
automated backup/retention CLI, and operational telemetry export are fully
verified.

Entry criteria (satisfied):

- explicit user approval for Phase 10 after Phase 9 is complete and its release
  gate has passed;
- named owners for vulnerability response, credential rotation, backup drills,
  and incident handling in [runbook](runbook.md).

Mandatory design gates before deployment implementation (satisfied):

- [ADR 0011](decisions/0011-use-local-container-for-phase-10-deployment.md)
  covers the container runtime and single-writer SQLite topology on encrypted storage;
- [ADR 0012](decisions/0012-threat-model-and-data-classification.md)
  covers the threat model and data classification;
- [ADR 0013](decisions/0013-local-identity-with-proxy-tls.md)
  covers proxy-terminated TLS, local identity, and loopback administration restriction;
- [ADR 0014](decisions/0014-runtime-secret-injection-and-rotation.md)
  covers non-leaking runtime secret injection via entrypoint script and rotation;
- [ADR 0015](decisions/0015-encrypted-single-writer-storage.md)
  covers encrypted single-writer SQLite storage and backup retention;
- [ADR 0016](decisions/0016-scan-uploads-before-decoding.md)
  covers pre-decode upload scanning and operator quarantine storage;
- [ADR 0017](decisions/0017-operational-only-telemetry.md)
  covers operational-only telemetry registry and `/metrics` JSON export.

Implemented deliverables:

- a reproducible container artifact with a pinned Debian base (`python:3.12.12-slim-bookworm`),
  non-root user `veridoc` (UID 10001), packaged Arabic and English Tesseract language data,
  and mounts for `/data` and `/secrets`;
- separate liveness (`GET /health`) and readiness (`GET /ready`) endpoints; `/ready`
  validates the OCR executable, `TESSDATA_PREFIX` language assets (`eng` and `ara`),
  and current migration schemas for both the reference and review databases;
- reverse proxy TLS termination guidance, loopback-only caller restriction for
  reference-data administration, bounded request concurrency (`ConcurrencyLimiter`),
  and per-client rate limiting (`RateLimiter`);
- external secret injection via `scripts/entrypoint.sh` preventing environment leakage
  in images, manifests, and diagnostic outputs;
- pre-decode malware scanning and quarantine abstraction (`QuarantineStore`, `ClamAVScannerStub`,
  `ScanStatus`), isolating suspicious uploads before PDF or image parsing;
- encrypted database and backup storage conventions, automated retention keeping the 2
  most recent verified backups per store, and quarantine expired record disposal CLI
  (`veridoc-backup`);
- operational-only telemetry registry (`TelemetryRegistry`) and structured, redacted
  JSON metrics export at `GET /metrics`; and
- environment-specific operations and incident runbooks in [runbook](runbook.md).

Required verification (delivered):

- container packaging contract tests (`tests/test_container_packaging.py`) asserting
  pinned base, non-root user, multi-language tesseract runtime, secret mounting, and
  CI container build step in `.github/workflows/ci.yml`;
- loopback enforcement tests proving remote non-loopback clients receive HTTP 503
  before repository resolution or token comparison;
- readiness probe tests (`tests/test_readiness.py`) proving missing OCR binary, missing
  language traineddata files, or outdated database schemas report degraded or fail safely;
- rate limiting and concurrency tests (`tests/test_deployment_limits.py`) verifying
  HTTP 429 and HTTP 503 rejection contracts under load;
- safe upload scanning and quarantine tests (`tests/test_quarantine_storage.py`,
  `tests/test_quarantine_scanner.py`, `tests/test_quarantine_integration.py`) covering
  scan-before-decode, quarantine isolation, operator retrieval, and disposal;
- automated deployment maintenance tests (`tests/test_deployment_maintenance.py`) verifying
  backup creation, retention pruning (2 most recent verified backups), and quarantine
  expired record disposal;
- telemetry tests (`tests/test_telemetry.py`) covering request counters, route classification,
  status codes, limit counters, scan counters, and sensitive field redaction; and
- full quality gate passing (tests, coverage, mypy, ruff, pip-audit, twine, check_distribution).

Exit criteria (met):

- the deployment container profile is fully reproducible from reviewed source and pinned base;
- all exposed routes have documented authentication, authorization, rate, and request-size controls;
- secrets, document bodies, and sensitive data remain absent from container images and telemetry;
- recovery objectives and automated backup retention are verified by tests;
- incident response, secret rotation, and restore procedures are detailed in [runbook](runbook.md); and
- evidence confirms the deployment profile is ready for Phase 11 evaluation.

Explicit non-goals: multi-region clustering, remote distributed databases, arbitrary OCR engines,
customer onboarding, real-document use, or production go-live without Phase 11 evaluation.

## Phase 11: evaluation and readiness decision

Status: complete.

Goal: decide whether one exact Veridoc artifact and Phase 10 deployment profile
is ready for a narrowly defined production use. The decision is based on a
preregistered protocol and traceable evidence, not a demo, aggregate accuracy
number, or absence of observed failures.

The preregistered protocol is documented in [evaluation protocol](evaluation-protocol.md),
and the baseline benchmark decision is recorded in [evaluation report](evaluation-report.md).

Implemented deliverables:

- Architecture Decision Records ([ADR 0018](decisions/0018-preregistered-evaluation-protocol-and-thresholds.md),
  [ADR 0019](decisions/0019-provider-identity-capture-and-drift-triggers.md),
  [ADR 0020](decisions/0020-corpus-governance-and-synthetic-manifest-schema.md))
  establishing preregistered thresholds, observable provider drift triggers,
  and synthetic corpus governance;
- strict evaluation domain models in `veridoc.evaluation.models` (`EvaluationCorpusManifest`,
  `EvaluationRunRecord`, `DecisionReport`, `SliceMetricsSummary`, `WilsonScoreConfidenceInterval`);
- versioned corpus manifest parser and license/provenance validator in `veridoc.evaluation.manifest`
  enforcing SHA-256 integrity, path safety, and prohibited PI/leakage checks;
- slice-level metrics for OCR character and word error rates (CER/WER) in `veridoc.evaluation.metrics.ocr`;
- field-level extraction exact-match, normalized token F1, and evidence grounding metrics in
  `veridoc.evaluation.metrics.extraction`;
- verification rule confusion matrices (TPR/TNR/FPR/FNR) and verdict concordance metrics in
  `veridoc.evaluation.metrics.verification`;
- explanation guardrail violation, fallback necessity, and factual fidelity metrics in
  `veridoc.evaluation.metrics.explanation`;
- runtime artifact and provider identity capture in `veridoc.evaluation.identity` tracking git
  commit, package versions, language data, and model parameters with hard/soft drift classification;
- deterministic evaluation runner in `veridoc.evaluation.runner` computing slice metrics and
  Wilson score confidence intervals (95% confidence) for sample uncertainty;
- threshold-driven decision evaluator in `veridoc.evaluation.decision` mapping observed metrics
  against preregistered gates to yield transparent `go`, `conditional_go`, or `no_go` reports;
- `veridoc-evaluate` CLI entry point producing machine-readable and Markdown
  decision reports from a corpus manifest; and
- synthetic evaluation corpus benchmark in `tests/fixtures/corpus/` enabling offline deterministic
  readiness verification.

Implemented atomic sequence:

1. Recorded the evaluation protocol, drift triggers, and corpus governance decisions (ADR 0018-0020).
2. Added evaluation domain models and schemas.
3. Added corpus manifest schema and license/provenance validator.
4. Added OCR character and word error rate metrics.
5. Added field-level extraction and evidence-grounding metrics.
6. Added verification rule, verdict concordance, and explanation metrics.
7. Added artifact and provider identity capture and drift detection.
8. Added deterministic evaluation runner and uncertainty intervals.
9. Added evaluation decision evaluator and go/no-go report generator.
10. Added `veridoc-evaluate` CLI entry point and synthetic corpus benchmark.
11. Added preregistered evaluation protocol and baseline decision report.
12. Synchronized project documentation, roadmap, and operating guides.
13. Recorded the verified completion snapshot.

Explicit non-goals: training a model, tuning against the final evaluation set,
claiming fraud detection, generalizing beyond the measured corpus, certifying
legal/accounting compliance, autonomous payment approval, or approving future
provider/model/deployment versions without comparison evidence.

## Phase 12: authoritative vendor registry, entity resolution, and bank reconciliation

Status: complete.

Goal: establish authoritative vendor master data, multi-attribute entity
resolution, and deterministic remit-to bank account and tax reconciliation rules
to prevent payment redirection fraud.

Implemented deliverables:

- Architecture Decision Records ([ADR 0021](decisions/0021-vendor-master-registry-and-schema.md),
  [ADR 0022](decisions/0022-multi-attribute-vendor-entity-resolution.md),
  [ADR 0023](decisions/0023-deterministic-vendor-and-bank-reconciliation-rules.md))
  governing vendor master schema, cascading resolution tiers, and deterministic
  bank/tax reconciliation rules;
- strict vendor master domain schemas in `veridoc.vendors.models` (`VendorEntity`,
  `VendorBankAccount`, `VendorTaxId`, `VendorResolutionResult`, `VendorMatchConfidence`);
- SQLite Migration 5 establishing `vendors`, `vendor_aliases`, `vendor_bank_accounts`,
  and `vendor_tax_ids` tables with unique indexes, foreign key constraints, and
  schema validation;
- repository protocol `VendorRepository` and SQLite persistence implementation in
  `veridoc.persistence.sqlite`;
- deterministic cascading multi-attribute entity resolution engine in
  `veridoc.vendors.resolution` matching across tax IDs, bank accounts, canonical keys,
  aliases, and token similarity;
- deterministic verification rules in `veridoc.verification.vendor_rules` for
  `unregistered_vendor`, `suspended_vendor`, `vendor_bank_account_mismatch`, and
  `vendor_tax_id_mismatch`;
- integration into `ProcessingResult`, processing graph, and service attaching
  authoritative vendor resolution outcomes to every processed invoice;
- loopback-isolated, Bearer-authenticated vendor master data administration API
  (`/admin/reference-data/vendors`) and bulk JSON import support;
- `veridoc-reference vendors` CLI subcommands (`list`, `get`, `delete`); and
- authenticated review console integration rendering vendor entity resolution badges
  and bank account verification indicators safely without `innerHTML`.

Explicit non-goals: remote enterprise ERP synchronization, automated ACH/wire
execution, external bank API integration, dynamic fuzzy threshold tuning, or
speculative machine learning classifiers.

## Phase 13: evaluation remediation through corpus expansion

Status: complete (design in
[ADR 0024](decisions/0024-expand-synthetic-corpus-to-slice-minimums.md)).

Goal: remediate the Phase 11 `conditional_go` decision
([evaluation report](evaluation-report.md)), whose only blocking condition is
insufficient sample size across every slice (`eng` 2/10, `ara` 1/10,
`clean` 2/10, `noisy` 1/10, `standard` 2/10, `dense` 1/10). Phase 13 expands
the deterministic synthetic benchmark corpus from 3 to 20 documents so every
preregistered slice value — language, quality, layout, and the protocol's
fourth dimension, page count, which the runner must start bucketing — meets
the preregistered minimum of 10 samples.

Planned deliverables:

- one focused ADR recording the corpus-expansion construction method and
  slice-balance rationale;
- page-count (`single`/`multi`) slice bucketing in the deterministic runner,
  matching the four dimensions the protocol already preregisters;
- eight new `eng`/`clean`/`standard` documents (four single-page, four
  multi-page) and nine new `ara`/`noisy`/`dense` documents (four single-page,
  five multi-page), each with complete ground truth (fields, line items,
  expected findings, expected verdict, OCR transcript);
- only committed deterministic construction: Latin lines rendered with the
  Pillow default font, Arabic content composed from the pixel-verified
  `doc_003` rendering, noisy variants via deterministic Pillow transforms,
  dense variants via compact multi-column layouts, and multi-page PDFs via
  embedded page images or text; no new runtime or fixture dependencies;
- a `veridoc-synthetic-benchmark-v2` manifest with SHA-256 digests, slice
  tags, and synthetic license/provenance records, validated by the existing
  manifest checker;
- corpus validity tests proving slice minimums, ground-truth arithmetic
  self-consistency, transcript coverage, and manifest integrity; and
- a fake-harness benchmark run over the expanded corpus proving the runner,
  slice aggregation, and report rendering stay green end to end.

Acceptance criteria:

- every slice value holds at least 10 documents and the manifest validates;
- the full quality gate passes (tests, coverage floor, lint, format, types,
  lockfile, distribution, smoke);
- the fake-harness benchmark exits 0 with every slice marked sufficient; and
- roadmap, changelog, testing guide, fixture guide, runbook, and release
  evidence match the delivered corpus.

Explicit non-goals: changing preregistered thresholds, tuning against the
corpus, any product behavior or endpoint change, retention/purge work, and
the Tesseract-measured re-run with live providers — that measured
re-verification and the resulting go/no-go update execute in the
Tesseract-equipped operator environment as Phase 14, using
the runbook procedure Phase 13 documents.

## Phase 14: measured re-verification and readiness decision update

Status: planned; blocked on a Tesseract-equipped operator environment.

Goal: convert the Phase 13 remediation corpus into an updated readiness
decision by running the frozen protocol with real Tesseract OCR
(`eng` + `ara` trained data) and the evaluated provider identity, then
recording the resulting go/no-go report. The runbook documents the exact
operator procedure. No implementation work is expected; entry requires the
equipped environment plus the named business, security, privacy,
operations, and quality owners from the Phase 11 entry criteria.

## Phase 15: auditor evidence export for review cases

Status: complete (design in
[ADR 0025](decisions/0025-auditor-evidence-export-for-review-cases.md)).

Goal: complete the audit half of the Phase 9 review/audit workflow. Cases
are immutable and digest-verified but only visible through the API and
console; no artifact exists that an auditor can take away and verify
independently. Phase 15 adds a digest-bound evidence bundle per case —
snapshot, ordered events, schema versions, and export metadata — verifiable
offline without store access, served through an authenticated case route,
the `veridoc-review` CLI, and a console download control.

Planned deliverables:

- one focused ADR recording the bundle format, offline verification
  semantics, and trust bounds;
- a review-domain evidence module that builds bundles from canonical case
  detail and verifies them offline (canonical digest, snapshot digest,
  event-chain continuity, version monotonicity), with typed safe errors;
- an authenticated `GET /review/cases/{case_id}/evidence` route mirroring
  the case-detail authorization and not-found contract;
- `veridoc-review export` and `veridoc-review verify-bundle` CLI
  subcommands with safe exit codes;
- a console download control rendered with DOM text nodes only;
- tamper-evident tests (snapshot edits, dropped/reordered events, digest
  changes all fail verification), route auth/404 tests, CLI tests, and
  console markup tests; and
- distribution and smoke registration for the new module and route.

Acceptance criteria:

- an untampered bundle verifies offline with no store access, and every
  tamper class fails verification;
- export requires the same authentication as case detail; unknown cases
  return the existing not-found contract;
- the CLI export and the route return identical bundles for one case;
- the full quality gate passes; and
- API, architecture, runbook, testing guide, changelog, and release
  evidence match the delivered behavior.

Explicit non-goals: PDF rendering of bundles, redacting case content for
auditors (bundles carry the case as-is; handling rules are documented),
retention/purge behavior, batch export, and any change to case
immutability or the append-only event log.

Phase numbering note: Phase 15 implements while Phase 14 awaits its
environment because the measured re-run needs Tesseract plus live
providers, neither of which this development environment provides. Phase
14 remains planned and unblocked the moment the equipped environment is
available; nothing in Phase 15 changes its entry criteria or procedure.

## Phase 16: reconciliation precision

Status: complete (design in
[ADR 0026](decisions/0026-one-sided-po-ceilings-and-normalized-duplicates.md)).

Goal: remove systematic false-positive findings without losing fraud
recall. Two verified precision gaps: invoice numbers compare verbatim, so
OCR/provider variants (`INV-001` vs `inv 001`) of one invoice evade the
duplicate check while stored verbatim; and purchase-order totals and line
quantities compare exactly, so every routine partial invoice against a PO
flags high-severity. Phase 16 canonicalizes invoice-number identity and
turns PO matching into authorization ceilings: billing at or under the
authorized amount is routine, billing above it is review-worthy.

Planned deliverables:

- one focused ADR recording the fraud-model reasoning (why one-sided
  ceilings lose no over-billing recall) and normalization bounds;
- a canonical invoice-number normalizer (NFKC, dash-folding, whitespace
  removal, casefold) with unit tests;
- duplicate detection over the normalized form for the vendor history,
  keeping the `duplicate_invoice_number` finding type and recording both
  the observed and stored forms;
- one-sided PO total and line-quantity rules (flag only invoiced amounts
  above the authorized values; unit prices stay exact; the redundant PO
  line-total comparison goes away);
- a cumulative PO ceiling rule over the already-loaded vendor history
  (prior same-currency invoices against the same PO plus the current
  total must not exceed the PO total), wired through the verification
  service without new repository methods; and
- updated PO/duplicate tests for the new semantics plus new variant,
  one-sided, and cumulative-ceiling tests.

Acceptance criteria:

- verbatim-identical invoices still flag exactly as before;
- normalized variants, partial invoices, and split over-billing behave per
  the ADR with dedicated tests;
- unit-price changes still always flag;
- the full quality gate passes; and
- architecture, changelog, and release evidence match the new semantics.

Explicit non-goals: unit-price tolerance, currency conversion, goods
receipts, retention/purge, batch intake, threshold changes, new finding
types, and any change to arithmetic, vendor-registry, or history rules.

## Phase 17: reference-data audit trail

Status: complete (design in
[ADR 0027](decisions/0027-append-only-admin-audit-log.md)).

Goal: close the accountability gap around the fraud trust anchor. Phase 12
made vendor bank accounts and tax IDs deterministic reconciliation inputs,
but every reference-data mutation (invoice, purchase-order, and vendor
CRUD plus bulk import) executes without recording what changed, when, or
under which request. Under the Phase 10 threat model an administration
credential guess that rewrites a vendor's remit-to account leaves no trace
beyond an updated timestamp. Phase 17 records an append-only audit entry
per mutated record with server timestamp, request correlation ID,
operation, record identity, and canonical before/after images.

Planned deliverables:

- one focused ADR recording the entry schema, shared-token attribution
  limits, post-commit ordering, and non-goals;
- forward-only migration 6 creating the `admin_audit_log` table with
  lookup indexes, plus schema and maintenance validation for its rows;
- bounded audit entry/page models and repository record/list operations on
  the administration protocol, implemented by the SQLite adapter;
- route integration writing exactly one entry per created, updated,
  deleted, or imported record, carrying the request's `X-Request-ID`;
- a `veridoc-reference audit-log` read command with bounded filters and
  pagination; and
- migration, round-trip, pagination, malformed-row, backup/restore, and
  per-route request-linkage tests.

Acceptance criteria:

- every invoice, purchase-order, and vendor create, update, delete, and
  import writes exactly one entry per record with the calling request's
  correlation ID and canonical before/after images;
- malformed audit rows fail maintenance validation like any other
  persisted row;
- backup and restore preserve the log with the database that owns it;
- the full quality gate passes; and
- architecture, API, data-and-security, changelog, and release evidence
  match the delivered behavior.

Explicit non-goals: per-actor attribution (impossible under the shared
administration token — entries record the token-holder role only),
audit-log integrity digests beyond SQLite file controls, automated
retention/purge of the log, an HTTP read route, dry-run logging (dry runs
write nothing), and any change to mutation semantics or conflict behavior.

## Phase 18: operator surface completion

Status: complete (routine completion of existing surfaces, no ADR required).

Goal: finish two operator surfaces left half-built. The `vendors` CLI
group manages vendor master data but cannot create or update records,
forcing scripted onboarding through raw API calls; and the review console
case list hardcodes `limit=50` with no paging, hiding every older case.
Phase 18 adds JSON-file vendor add/update commands mirroring the import
record schemas and previous/next pagination to the console case list.

Planned deliverables:

- `veridoc-reference vendors add --input vendor.json` and
  `veridoc-reference vendors update --record-id <id> --input
  vendor-update.json`, validated through the existing bounded
  `VendorRecordInput`/`VendorRecordUpdate` schemas with safe CLI errors,
  conflict reporting, and audit-trail entries carrying generated request
  identifiers;
- audit entries for the existing `vendors delete` command, which currently
  bypasses the Phase 17 trail by calling the repository without a context;
- console previous/next pagination over the existing bounded
  offset/limit listing, rendered with DOM text nodes only; and
- CLI contract tests (add/update/conflict/invalid-file), console markup
  tests, and corrected vendor CLI documentation (the guide shows
  positional arguments the parser never accepted).

Acceptance criteria:

- scripted vendor onboarding and correction work end to end through the
  CLI, including conflict and invalid-input behavior;
- console pages beyond the first fifty cases with working previous/next
  controls and no `innerHTML`;
- the full quality gate passes; and
- development guide, changelog, and release evidence match the delivered
  behavior.

Explicit non-goals: invoice/purchase-order CLI record commands, vendor
delete behavior changes, case search or filtering beyond pagination,
session management commands, and any API, schema, or threshold changes.

## Phase 19: reference CLI record completion

Status: complete (routine completion of the Phase 18 pattern, no ADR required).

Goal: complete file-based reference-data writes in the operator CLI.
Phase 18 gave the `vendors` group add/update/delete; invoices and
purchase orders — equally file-shaped reference facts — remain API-only,
forcing scripted onboarding through raw HTTP calls. Phase 19 adds
`invoices` and `purchase-orders` groups with `add`, `update`, and `delete`
subcommands over the same bounded JSON schemas, the same audit-trail
contexts, and the same safe CLI errors. Listing and inspection stay
API-side operations.

Planned deliverables:

- `veridoc-reference invoices add --input` / `update --record-id --input` /
  `delete --record-id` and the same three `purchase-orders` commands, with
  bounded JSON reads, schema validation, conflict reporting, and
  per-command audit contexts carrying generated request identifiers;
- CLI contract tests per entity (add/update/delete/conflict/invalid-file/
  missing-record) proving audit entries link each mutation; and
- development-guide CLI documentation, changelog, and release evidence.

Acceptance criteria:

- scripted invoice and purchase-order onboarding, correction, and removal
  work end to end through the CLI;
- every CLI mutation writes exactly one audit entry;
- the full quality gate passes; and
- documentation matches the delivered commands.

Explicit non-goals: CLI listing or inspection for invoices and purchase
orders (API operations), bulk CLI import (the API import route covers
batches), session management commands, and any API, schema, threshold, or
finding changes.

## Phase 20: review operator inspection, console filtering, and session lifecycle management

Status: complete (routine completion of operator and review surfaces, no ADR required).

Goal: complete the operator and reviewer surfaces for the review subsystem.
Currently, operators on the server have no CLI commands to inspect cases or
manage review sessions (`cases list`, `cases get`, `sessions list`, `sessions
revoke`, and `sessions prune` are absent from `veridoc-review`), expired sessions
accumulate without maintenance pruning, and the review console lacks UI filter
controls for case status and assignee even though the underlying API route supports
them. Phase 20 adds case inspection and session lifecycle subcommands to `veridoc-review`,
integrates session pruning into automated deployment maintenance (`veridoc-backup`),
and adds safe DOM-based status and assignee filtering to the review console.

Planned deliverables:

- `ReviewSessionSummary` and `SessionPage` domain models, plus `list_sessions`,
  `revoke_actor_sessions`, and `prune_sessions` protocol methods implemented on
  `SQLiteReviewRepository`;
- `veridoc-review cases list` with bounded `--status`, `--assignee-id`, `--offset`,
  and `--limit` options, and `veridoc-review cases get --case-id <id>` formatting
  snapshot metadata, extraction summary, findings, and event history;
- `veridoc-review sessions list` with `--actor-id`, `--active-only`, `--offset`,
  and `--limit` options, `veridoc-review sessions revoke` with `--digest` or `--actor-id`,
  and `veridoc-review sessions prune` with `--older-than-days`;
- session pruning integration in `veridoc-backup` (`run_deployment_maintenance`)
  with `--session-retention-days`;
- status and assignee filter controls in the review console UI with safe DOM text node
  construction (no `innerHTML`);
- contract tests covering case inspection, session queries/revocation/pruning,
  CLI commands, maintenance integration, and console DOM safety; and
- updated development guide, runbook, architecture notes, and release evidence.

Acceptance criteria:

- operators can list and inspect review cases from `veridoc-review` with bounded output;
- operators can list, revoke, and prune review sessions from `veridoc-review`;
- deployment maintenance prunes expired sessions based on configured retention;
- review console filters cases by status and assignee without `innerHTML`;
- the full quality gate passes; and
- documentation matches the delivered behavior.

Explicit non-goals: case editing or CLI decision making (decisions require human
review workflow via console or authenticated API), remote identity provider integration,
retention/purge of case records (ADR 0010), and any API, schema, or threshold changes.

## Phase 21: stale invoice detection

### Objective

Add a deterministic `stale_invoice` verification rule to catch backdated or
resubmitted invoices that the existing rule set cannot detect without a vendor
history or purchase-order anchor.

### Problem

The verification layer has no check for invoice age relative to the processing
date.  An invoice dated more than 90 days ago with no purchase-order reference
and a positive total is a meaningful fraud indicator: it may have been backdated
to evade controls, or may be a resubmission of a previously paid invoice whose
number was altered to evade duplicate detection.  The existing rules handle
arithmetic, PO ceilings, duplicate numbers, and vendor-history anomalies, but
none of them catch a stale, anchor-free, positive-total invoice.

### Decision summary

See [ADR 0028](decisions/0028-stale-invoice-detection.md).  The rule fires when
`invoice_date < today - 90 days` and `purchase_order_number` is absent or blank
and `total > 0`.  Severity is `medium` (warrants human review; not proof of
fraud alone).  The reference date is injected as a parameter for determinism.
PO-anchored and zero-total invoices are explicitly excluded.  No migration, new
repository method, or threshold-calibration change is required.

### Deliverables

- `stale_invoice` added to `FindingType` in `veridoc.verification.models`;
- `check_invoice_staleness()` pure function in `veridoc.verification.staleness`
  with injected reference date;
- `VerificationService.verify()` calls `check_invoice_staleness` after
  `check_arithmetic`;
- `tests/test_verification_staleness.py` covering all 21 cases: every exclusion
  path, triggering path, boundary condition, parametrized PO suppression, decimal
  accuracy, immutability, and default-date behavior;
- `docs/decisions/0028-stale-invoice-detection.md` (ADR 0028);
- `docs/testing.md` inventory updated;
- `AGENTS.md` updated to reflect all 21 complete phases;
- `CHANGELOG.md` updated.

### Acceptance criteria

- `stale_invoice` appears in `FindingType` and is accepted by `VerificationFinding`;
- the pure function returns exactly one finding for stale invoices meeting all
  conditions and an empty list for every exclusion case;
- `VerificationService` includes staleness findings in its output;
- all 21 staleness tests pass and the full quality gate passes;
- `test_documentation.py` validates the updated test-module inventory;
- no pre-existing test regressions.

## Phase 22: future invoice date detection

### Objective

Add a deterministic `future_invoice_date` verification rule to catch
post-dated or forward-dated invoices whose issue date occurs after the current
processing date.

### Problem

The verification layer checks relative dates within an invoice
(`invoice_date <= due_date`) and historical staleness (`invoice_date < today - 90 days`),
but has no check for invoices dated in the future. In accounts payable operations,
tax compliance (VAT, GST, sales tax), and accounting standards (GAAP, IFRS), an
invoice dated in the future cannot legally be posted or claimed for input tax
deductions prior to its tax point / issue date. Post-dated invoices are classic
indicators of accounting cutoff manipulation, premature billing fraud, or vision/OCR
date extraction errors (such as year hallucination or month-day transposition).
An invoice dated in the future previously evaded all verification rules and yielded
an unearned `clear` verdict.

### Decision summary

See [ADR 0029](decisions/0029-future-invoice-date-detection.md). The rule fires when
`invoice_date > today`. Severity is `medium` (warrants human review; not fatal
rejection alone, allowing review of timezone drift or clerical errors). The
reference date is injected as a parameter for determinism (defaulting to UTC today).
Unlike staleness, purchase orders and zero/credit totals do not suppress the check:
a purchase order never authorizes billing in the future, and post-dated credit memos
are equally invalid. No migration or threshold calibration is required.

### Deliverables

- `future_invoice_date` added to `FindingType` in `veridoc.verification.models`;
- `check_future_invoice_date()` pure function in `veridoc.verification.future_dates`
  with injected reference date;
- `VerificationService.verify()` calls `check_future_invoice_date` alongside
  `check_invoice_staleness`;
- `tests/test_verification_future_dates.py` covering all paths: non-triggering
  paths (absent date, today, past dates), triggering paths (tomorrow, far future,
  singular/plural day formatting, total independence, PO independence),
  immutability, default reference date, and service/verdict integration;
- `docs/decisions/0029-future-invoice-date-detection.md` (ADR 0029);
- `docs/testing.md` inventory updated;
- `AGENTS.md` updated to reflect all 22 complete phases;
- `CHANGELOG.md` updated.

### Acceptance criteria

- `future_invoice_date` appears in `FindingType` and is accepted by `VerificationFinding`;
- the pure function returns exactly one finding for post-dated invoices and an
  empty list for current, past, or absent dates;
- `VerificationService` includes future invoice date findings in its output;
- all future date tests pass and the full quality gate passes;
- `test_documentation.py` validates the updated test-module inventory and links;
- no pre-existing test regressions.

## Phase 23: duplicate line item detection

### Objective

Add a deterministic `duplicate_line_item` verification rule to detect repeated
or duplicate line items within a single invoice, preventing double-billing fraud,
data entry duplication, and OCR table extraction artifacts from receiving an
unearned `clear` verdict.

### Problem

The verification layer validates arithmetic consistency (subtotals, tax, discounts,
line-item math, totals), temporal dates (future issue dates, stale invoices, due
date ordering), vendor registry compliance, cross-invoice duplicate invoice numbers,
and historical statistics. However, it previously lacked any intra-invoice check for
duplicate line items.

In accounts payable and invoice processing, duplicate line items represent a major
clerical error and billing fraud pattern:

1. **Double-billing fraud and data entry errors** — an issuer inadvertently or
   intentionally lists the same deliverable, fee, or service multiple times
   on a single invoice. Because the arithmetic engine validates the subtotal as the
   sum of line-item totals (`sum(line_item.total_price) == subtotal`), an invoice
   containing duplicated lines passes arithmetic validation without error.
2. **Vision extraction and OCR artifacts** — vision-language models and OCR layout
   engines occasionally re-read table rows, transcribe overlapping bounding boxes,
   or generate duplicate structured line items from repeated headers or page
   transitions.

An invoice with duplicated lines previously passed arithmetic, temporal, and historical
verification, receiving an unearned `clear` processing verdict unless an external
purchase order happened to be attached or total outliers were triggered. Detecting
duplicate line items within an invoice prevents automated acceptance of double-billed
charges.

### Decision summary

See [ADR 0030](decisions/0030-duplicate-line-item-detection.md). The rule inspects
`invoice.line_items` and computes comparison keys using `line_item_key` from
`veridoc.verification.line_items`, canonicalizing whitespace and letter casing.
When two or more line items share the same key, every occurrence after the first
generates a `duplicate_line_item` finding referencing the initial occurrence index.
Severity is differentiated based on matching depth:
- `high` severity for exact duplicates where both `quantity` and `unit_price` match;
- `medium` severity for partial duplicates where the key matches but `quantity` or
  `unit_price` differs (or is omitted), routing split deliveries to human review.
Comparison source is `"invoice_line_items"`, and deterministic rule is
`"line items within an invoice must be unique by product identifier or description"`.
No migration, repository change, or threshold calibration is required.

### Deliverables

- `duplicate_line_item` added to `FindingType` in `veridoc.verification.models`;
- `check_duplicate_line_items()` pure function in `veridoc.verification.duplicate_line_items`;
- `VerificationService.verify()` calls `check_duplicate_line_items`;
- `tests/test_verification_duplicate_line_items.py` covering all paths: empty/single line
  items, distinct lines, missing identifiers, exact matches (product ID, description),
  casing/whitespace normalization, partial matches (differing quantity, differing unit
  price, missing values), triple duplicates, multiple groups, interleaved lines,
  immutability, service integration, and verdict derivation;
- `docs/decisions/0030-duplicate-line-item-detection.md` (ADR 0030);
- `docs/testing.md` inventory updated;
- `AGENTS.md` updated to reflect all 23 complete phases;
- `CHANGELOG.md` updated.

### Acceptance criteria

- `duplicate_line_item` appears in `FindingType` and is accepted by `VerificationFinding`;
- the pure function returns findings for duplicate line items (high for exact, medium for
  partial) and an empty list for unique line items;
- `VerificationService` includes duplicate line item findings in its output;
- all duplicate line item tests pass and the full quality gate passes;
- `test_documentation.py` validates the updated test-module inventory and links;
- no pre-existing test regressions.

## Phase 24: non-positive invoice total detection

### Objective

Add a deterministic `non_positive_invoice_total` verification rule to detect
invoices with zero or negative total amounts, preventing zero-dollar vouchers,
pro-forma documents, credit notes misclassified as invoices, and negative
billing fraud from receiving an unearned `clear` processing verdict.

### Problem

The verification layer validates arithmetic consistency (subtotals, tax, discounts,
line-item multiplication, totals), temporal dates (future issue dates, stale invoices,
due date ordering), duplicate line items, duplicate invoice numbers, purchase-order
authorization ceilings, and vendor registry compliance. However, it previously lacked
any check ensuring that the invoice total payable is strictly positive.

In accounts payable and invoice processing:

1. **Commercial invoices demand positive payment** — A commercial invoice
   (`document_type="invoice"`) is a demand for payment for goods or services delivered.
   Under standard accounting rules (GAAP, IFRS) and tax regulations, an invoice
   must specify a strictly positive payable total (`total > 0`).
2. **Zero-total invoices (`total == 0`)** — An invoice requesting $0.00 is an
   operational anomaly. It may be an informational delivery slip, pro-forma quote,
   warranty replacement slip, or sample notice erroneously submitted as an invoice.
   Alternatively, it is a frequent vision/OCR extraction defect where the monetary total
   was occluded, blanked, or misparsed as zero. Allowing zero-dollar invoices to clear
   automatically risks marking unfulfilled purchase-order lines as completed or
   polluting accounting registers with zero-value vouchers.
3. **Negative-total invoices (`total < 0`)** — An invoice specifying a negative
   payable balance represents a credit memo, debit adjustment, or refund claim.
   Processing a negative amount through a standard invoice pipeline without dedicated
   credit authorization can corrupt accounts payable balances, generate erroneous
   payment batches, or facilitate unauthorized debit manipulation.

Previously, an invoice with `total <= 0` whose arithmetic balanced (e.g.
`-100.00 + 0 - 0 == -100.00` or `0.00 + 0 - 0 == 0.00`) passed arithmetic validation,
was ignored by staleness checks (`total <= 0`), and was less than any positive
purchase-order ceiling, thereby receiving an unearned `clear` verdict.

### Decision summary

See [ADR 0031](decisions/0031-non-positive-invoice-total-detection.md). The rule inspects
`invoice.total`. When `invoice.total <= Decimal(0)`, exactly one `non_positive_invoice_total`
finding is generated. Severity is differentiated based on financial risk:
- `high` severity for negative totals (`total < 0`), flagging credit notes and billing
  reversals requiring immediate human verification;
- `medium` severity for zero totals (`total == 0`), flagging zero-value vouchers and
  extraction artifacts for review.
Absent totals (`total is None`) and strictly positive totals (`total > 0`) produce no
findings. Comparison source is `"invoice_fields"`, and deterministic rule is
`"invoice.total > 0"`. No migration or external dependency is required.

### Deliverables

- `non_positive_invoice_total` added to `FindingType` in `veridoc.verification.models`;
- `check_non_positive_invoice_total()` pure function in `veridoc.verification.invoice_totals`;
- `VerificationService.verify()` calls `check_non_positive_invoice_total`;
- `tests/test_verification_invoice_totals.py` covering all paths: absent total, positive
  totals, minimal positive, zero totals (standard, integer, multi-decimal, Decimal),
  negative totals (standard, minimal, large), currency preservation, negative zero,
  PO/date/line-item independence, immutability, service integration, and verdict derivation;
- `docs/decisions/0031-non-positive-invoice-total-detection.md` (ADR 0031);
- `docs/testing.md` inventory updated;
- `AGENTS.md` updated to reflect all 24 complete phases;
- `CHANGELOG.md` updated.

### Acceptance criteria

- `non_positive_invoice_total` appears in `FindingType` and is accepted by `VerificationFinding`;
- the pure function returns findings for non-positive totals (high for negative, medium
  for zero) and an empty list for positive or absent totals;
- `VerificationService` includes non-positive invoice total findings in its output;
- all 28 non-positive total tests pass and the full quality gate passes;
- `test_documentation.py` validates the updated test-module inventory and links;
- no pre-existing test regressions.

## Phase 25: non-positive line item detection

### Objective

Add a deterministic `non_positive_line_item` verification rule to detect invoice
line items with zero or negative amounts, unit prices, or quantities, preventing
unauthorized credit lines, rebate deductions, returns, zero-dollar vouchers, and
OCR negative-sign artifacts from receiving an unearned `clear` processing verdict.

### Problem

The verification layer validates arithmetic consistency (subtotals, tax, discounts,
line-item math, totals), temporal dates (future issue dates, stale invoices, due
date ordering), intra-invoice duplicate line items, duplicate invoice numbers,
purchase-order authorization ceilings, vendor registry compliance, and overall
invoice total positivity (`total > 0`, Phase 24). However, it previously lacked
any constraint on the positivity of individual line items within an invoice.

In accounts payable, enterprise ERPs, and auditing standards:

1. **Commercial invoices demand positive line items** — Invoices are instruments
   demanding payment for goods or services delivered. Every commercial line item
   must specify strictly positive values for quantity (`quantity > 0`), unit
   price (`unit_price > 0`), and line amount (`total_price > 0`).
2. **Negative line items (`total_price < 0`, `unit_price < 0`, `quantity < 0`)** —
   Represent unauthorized credit lines, debit deductions, returns, trade-ins, or
   rebate offsets embedded into an invoice without dedicated credit-note
   authorization. Netting negative line items inside standard invoices distorts
   sales tax and VAT calculations (such as when standard-rated and zero-rated items
   are netted), evades purchase-order spend authorization limits, and violates AP
   internal controls requiring separate credit notes. Negative line items also
   frequently arise from OCR vision artifacts where hyphens, bullets, dashes, or
   glyphs are erroneously transcribed as negative signs.
3. **Zero line items (`total_price == 0`, `unit_price == 0`, `quantity == 0`)** —
   Zero-quantity lines (`quantity == 0`) indicate unperformed services or
   placeholder rows billed for payment. Zero unit price or zero line totals
   (`unit_price == 0` or `total_price == 0`) represent promotional free samples,
   zero-dollar warranty inclusions, or vision price dropouts. These require human
   review to verify contractual validity or OCR completeness.

Currently, if an invoice has a positive total (`total > 0`), but contains line
items with negative or zero values whose internal multiplication balances
(for example, `quantity = -2, unit_price = 50.00, total_price = -100.00`, netted
against a positive line item), `check_arithmetic` passes, `check_line_items_subtotal`
passes, `check_non_positive_invoice_total` passes, and the invoice receives an
unearned `clear` processing verdict.

### Decision summary

See [ADR 0032](decisions/0032-non-positive-line-item-detection.md). The rule inspects
each line item in `invoice.line_items`. When observed, non-null values for
`quantity`, `unit_price`, or `total_price` are less than or equal to `Decimal(0)`,
a `non_positive_line_item` finding is generated for that line item. Severity is
differentiated based on financial risk:
- `high` severity if any observed non-positive field is negative (`< 0`), flagging
  credit lines, returns, and billing adjustments requiring human review;
- `medium` severity if all observed non-positive fields are zero (`== 0`), flagging
  zero-value promotional items, placeholder lines, or extraction dropouts.
Absent fields (`None`) are ignored to avoid penalizing unextracted optional fields.
Comparison source is `"invoice_line_items"`, and deterministic rule is
`"line_item.quantity > 0 and line_item.unit_price > 0 and line_item.total_price > 0"`.
No database migration, new repository method, or external dependency is required.

### Deliverables

- `non_positive_line_item` added to `FindingType` in `veridoc.verification.models`;
- `check_non_positive_line_items()` pure function in `veridoc.verification.line_item_amounts`;
- `VerificationService.verify()` calls `check_non_positive_line_items`;
- `tests/test_verification_line_item_amounts.py` covering all paths: empty lines, positive
  lines, missing optional fields, negative total price, zero total price, negative quantity,
  zero quantity, negative unit price, zero unit price, multiple non-positive fields,
  multiple line items, structured details, immutability, service integration, and verdict derivation;
- `docs/decisions/0032-non-positive-line-item-detection.md` (ADR 0032);
- `docs/testing.md` inventory updated;
- `docs/architecture.md` updated;
- `AGENTS.md` updated to reflect all 25 complete phases;
- `CHANGELOG.md` updated;
- `docs/release-evidence.md` completion snapshot.

### Acceptance criteria

1. `non_positive_line_item` appears in `FindingType` and is accepted by `VerificationFinding`.
2. The pure function returns findings for non-positive line items (high for negative, medium
   for zero) and an empty list for positive or absent values.
3. `VerificationService` includes non-positive line item findings in its output.
4. Non-positive line item findings drive the processing verdict to `review_required`.
5. All non-positive line item tests pass and the full quality gate passes without regressions.
6. `test_documentation.py` validates the updated test-module inventory and links.

### Validation plan

- Run focused unit tests for `non_positive_line_item` schema and pure function.
- Run `tests/test_verification_line_item_amounts.py` with comprehensive test cases.
- Run full pytest test suite (1224+ tests).
- Run type check (`uv run mypy`), linter (`uv run ruff check .`), and formatter (`uv run ruff format --check .`).
- Run documentation and link validation (`uv run pytest tests/test_documentation.py`).

### Exclusions

- Modifying `InvoiceLineItem` schema or database tables (domain and storage schemas remain unchanged).
- Modifying extraction prompt or OCR logic (verification operates purely on deterministic extraction outputs).
- Modifying evaluation benchmark thresholds or frozen metrics.
- CLI or API route alterations (existing processing endpoints automatically surface verification findings).

### Task list

1. Update `docs/roadmap.md` with Phase 25 scope and create `docs/PROGRESS.md`.
2. Record Phase 25 Architecture Decision Record (ADR 0032) and update decisions index.
3. Add `non_positive_line_item` to `FindingType` union in `veridoc.verification.models` and add model test.
4. Implement pure deterministic function `check_non_positive_line_items` in `veridoc.verification.line_item_amounts`.
5. Integrate `check_non_positive_line_items` into `VerificationService.verify()`.
6. Add comprehensive test suite in `tests/test_verification_line_item_amounts.py`.
7. Update `docs/testing.md` test inventory.
8. Update `docs/architecture.md`.
9. Update `AGENTS.md`.
10. Update `CHANGELOG.md`.
11. Update `docs/roadmap.md` active links and record completion snapshot in `docs/release-evidence.md`.

## Phase 26: invoice header monetary bounds

### Objective

Add deterministic invoice header monetary bound verification rules (`non_positive_subtotal`,
`negative_tax`, and `invalid_discount`) to catch zero or negative subtotals, negative tax
amounts, negative discounts, and discounts exceeding the invoice subtotal, preventing
unauthorized tax/credit deductions, hidden surcharges, and OCR sign/column extraction
defects from receiving an unearned `clear` processing verdict.

### Problem

Phases 24 and 25 enforced positivity on `invoice.total` (`total > 0`, ADR 0031) and
individual `invoice.line_items` (`quantity > 0`, `unit_price > 0`, `total_price > 0`,
ADR 0032), while `arithmetic.py` validates `subtotal + tax - discount == total` only when
all four header monetary fields are simultaneously non-null. However, the three header
component fields (`subtotal`, `tax`, and `discount`) remained unconstrained individually:

1. **Non-positive subtotals (`subtotal <= 0`)** — Under GAAP/IFRS and commercial invoicing
   rules, the pre-tax, pre-discount invoice subtotal (`subtotal`) must be strictly positive
   (`subtotal > 0`). When `line_items` is empty or line-item totals are omitted, or when
   `tax` or `discount` is `None` (causing `_check_invoice_total` to be skipped), an invoice
   with `subtotal <= 0` and `total > 0` (or `subtotal = 0.00, tax = 50.00, discount = 0.00,
   total = 50.00`) passes every existing check and receives an unearned `clear` verdict.
2. **Negative tax amounts (`tax < 0`)** — While `tax == 0` is valid for tax-exempt,
   zero-rated, export, or reverse-charge supplies, a commercial invoice cannot specify a
   negative sales tax, VAT, or GST liability (`tax < 0`). Negative tax amounts represent
   unauthorized tax credits embedded in standard invoices, withholding-tax misclassifications,
   or OCR hyphen/minus-sign extraction artifacts (`Tax - 15.00` extracted as `-15.00`).
   Previously, `subtotal = 100.00, tax = -15.00, discount = 0.00, total = 85.00` satisfied
   `subtotal + tax - discount == total` and `total > 0`, yielding an unearned `clear` verdict.
3. **Invalid discount amounts (`discount < 0` or `discount > subtotal`)** — In Veridoc's
   canonical formula (`subtotal + tax - discount == total`), `discount` is a non-negative
   deduction magnitude (`discount >= 0`). While `discount == 0` is valid, a negative
   `discount` (`discount < 0`) mathematically adds to the payable total (`subtotal + tax - (-d)`),
   acting as an unauthorized hidden surcharge disguised as a discount or an unnormalized sign
   from a printed `-10.00` discount row. Furthermore, when both `subtotal > 0` and
   `discount > 0` are present, a commercial discount cannot exceed 100% of the pre-tax
   subtotal (`discount > subtotal`), which produces a negative net pre-tax base
   (`subtotal - discount < 0`) and indicates an embedded rebate offset or OCR column
   transposition.

### Decision summary

See [ADR 0033](decisions/0033-invoice-header-monetary-bounds.md). Phase 26 adds three focused `FindingType` literals (`non_positive_subtotal`,
`negative_tax`, and `invalid_discount`) and pure deterministic functions in
`veridoc.verification.header_amounts`:

- `check_non_positive_subtotal(invoice)`: fires when `invoice.subtotal is not None` and
  `invoice.subtotal <= Decimal(0)`, with `high` severity for `subtotal < 0` and `medium`
  severity for `subtotal == 0` (`deterministic_rule="invoice.subtotal > 0"`).
- `check_negative_tax(invoice)`: fires when `invoice.tax is not None` and
  `invoice.tax < Decimal(0)`, with `high` severity (`deterministic_rule="invoice.tax >= 0"`).
  Zero tax (`tax == 0`) is permitted.
- `check_invalid_discount(invoice)`: fires with `high` severity when
  `invoice.discount is not None` and either `invoice.discount < Decimal(0)`
  (`deterministic_rule="invoice.discount >= 0"`, `reason="negative_discount"`) or
  `invoice.subtotal is not None and invoice.subtotal > Decimal(0) and invoice.discount > invoice.subtotal`
  (`deterministic_rule="invoice.discount <= invoice.subtotal"`,
  `reason="discount_exceeds_subtotal"`). Zero discount (`discount == 0`) and discounts up to
  100% of `subtotal` (`discount == subtotal`) are permitted.
- `check_header_amounts(invoice)` composes all three checks in deterministic order and is
  wired into `VerificationService.verify()`.

### Deliverables

- `non_positive_subtotal`, `negative_tax`, and `invalid_discount` added to `FindingType` in
  `veridoc.verification.models`;
- `check_non_positive_subtotal()`, `check_negative_tax()`, `check_invalid_discount()`, and
  `check_header_amounts()` pure functions in `veridoc.verification.header_amounts`;
- `VerificationService.verify()` calls `check_header_amounts`;
- `tests/test_verification_header_amounts.py` covering all non-triggering, boundary, and
  triggering paths, currency preservation, immutability, multi-finding composition, service
  integration, explanation rendering, and verdict derivation;
- `docs/decisions/0033-invoice-header-monetary-bounds.md` (ADR 0033) and index update;
- `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`,
  `docs/release-evidence.md`, and `docs/PROGRESS.md` synchronized.

### Acceptance criteria

1. `non_positive_subtotal`, `negative_tax`, and `invalid_discount` appear in `FindingType`
   and are accepted by `VerificationFinding` (verified by `tests/test_verification_models.py`).
2. `check_non_positive_subtotal` returns `high` severity for `subtotal < 0`, `medium`
   severity for `subtotal == 0`, and `[]` for `subtotal > 0` or `None` (verified by
   `tests/test_verification_header_amounts.py`).
3. `check_negative_tax` returns `high` severity for `tax < 0` and `[]` for `tax >= 0` or
   `None` (verified by `tests/test_verification_header_amounts.py`).
4. `check_invalid_discount` returns `high` severity for `discount < 0` and for
   `discount > subtotal` (when `subtotal > 0`), and `[]` for `0 <= discount <= subtotal` or
   `None` (verified by `tests/test_verification_header_amounts.py`).
5. `VerificationService.verify()` includes header amount findings and drives the processing
   verdict to `review_required` (verified by `tests/test_verification_header_amounts.py`).
6. Full quality gate (`pytest --cov=veridoc`, `mypy`, `ruff`, `pip-audit`, distribution build,
   twine, `check_distribution.py`, `smoke_distribution.py`, and `test_documentation.py`)
   passes with zero regressions.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py` and
  `uv run pytest tests/test_verification_header_amounts.py`.
- Run `uv run pytest tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc`.
- Run `uv lock --check`, `uv run pip-audit`, `uv build --clear`, `uv run twine check dist/*`,
  `uv run python scripts/check_distribution.py`, and `scripts/smoke_distribution.py`.

### Exclusions

- Modifying `InvoiceExtraction` field types or SQLite database schemas (persistence remains
  unchanged).
- Enforcing tax-rate percentage caps (jurisdictional tax rates vary globally and belong to
  tax-jurisdiction rules rather than universal sign/bound invariants).
- Modifying evaluation corpus manifests or preregistered thresholds.

### Task list

1. Add Phase 26 specification to `docs/roadmap.md` and initialize `docs/PROGRESS.md`.
2. Record ADR 0033 (`docs/decisions/0033-invoice-header-monetary-bounds.md`) and register it
   in `docs/decisions/README.md` and `docs/roadmap.md`.
3. Add `non_positive_subtotal`, `negative_tax`, and `invalid_discount` to `FindingType` in
   `src/veridoc/verification/models.py` with unit tests in `tests/test_verification_models.py`.
4. Implement `check_non_positive_subtotal`, `check_negative_tax`, `check_invalid_discount`,
   and `check_header_amounts` in `src/veridoc/verification/header_amounts.py` with unit tests
   in `tests/test_verification_header_amounts.py`.
5. Integrate `check_header_amounts` into `VerificationService.verify()` with service,
   explanation, and verdict integration tests.
6. Update `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`,
   `docs/release-evidence.md`, and `docs/PROGRESS.md`, and run the full release gate.

## Phase 27: invoice arithmetic tolerances and fractional rounding bounds

Phase 27 refines Veridoc's deterministic arithmetic verification rules (`veridoc.verification.arithmetic`)
by distinguishing between fractional penny/cent rounding variances and material calculation errors,
and by properly evaluating header arithmetic when optional discount or tax fields are omitted.

### Motivation and context

Under international commercial invoicing and VAT/sales tax standards (such as Peppol BIS Billing 3.0 /
EN 16931 rules BR-CO-10/15 and HMRC/IRS guidelines), minor rounding differences between item-level
accumulations and document-level tax or subtotal calculations naturally arise due to independent half-up
rounding across line items (e.g. fractional tax rates like 8.25% or 7.7%, or fractional unit prices
like $33.3333 rounded to $33.33).

Previously in Veridoc:
1. `_check_invoice_total`, `_check_line_item_amounts`, and `_check_line_items_subtotal` enforced strict,
   zero-tolerance decimal equality. Any discrepancy—even a single cent ($0.01)—immediately triggered
   a `high`-severity finding (`invoice_total_mismatch`, `line_item_amount_mismatch`, or
   `line_items_subtotal_mismatch`), falsely equating an ordinary 1-cent penny rounding difference with
   systemic financial fraud or severe extraction failure.
2. `_check_invoice_total` checked `subtotal + tax - discount == total` only when all four header monetary
   fields (`subtotal`, `tax`, `discount`, and `total`) were simultaneously non-null. In standard commercial
   practice, discounts are absent (`None`) on over 90% of invoices. Skipping arithmetic checks whenever
   `discount` was `None` allowed massive total discrepancies on standard undiscounted invoices to evade
   detection completely.

### Decision summary

See [ADR 0034](decisions/0034-invoice-arithmetic-tolerances-and-fractional-rounding-bounds.md). Phase 27:
- Establishes a standard commercial rounding tolerance constant `DEFAULT_ROUNDING_TOLERANCE = Decimal("0.02")`
  (2 minor currency units, e.g. 2 cents).
- Adds `rounding_discrepancy` to `FindingType` in `veridoc.verification.models` with `severity="low"`,
  capturing fractional rounding differences `<= 0.02` with structured details (`discrepancy`, `tolerance`,
  `component`, and `currency`).
- Retains `high`-severity findings (`invoice_total_mismatch`, `line_item_amount_mismatch`,
  `line_items_subtotal_mismatch`) for material discrepancies exceeding `0.02`.
- Normalizes omitted `discount` to `Decimal(0)` in header arithmetic whenever `subtotal`, `tax`, and `total`
  are present, and normalizes omitted `tax` to `Decimal(0)` when `discount` is present, while safely skipping
  indeterminate cases where both `tax` and `discount` are missing and `subtotal != total`.
- Exposes `check_invoice_total`, `check_line_item_amounts`, `check_line_items_subtotal`, and `check_invoice_dates`
  as public deterministic functions in `veridoc.verification.arithmetic`.

### Deliverables

- `rounding_discrepancy` added to `FindingType` in `veridoc.verification.models`;
- `DEFAULT_ROUNDING_TOLERANCE = Decimal("0.02")` in `veridoc.verification.arithmetic`;
- Parameterized tolerance support across `check_invoice_total`, `check_line_item_amounts`,
  `check_line_items_subtotal`, and `check_arithmetic`;
- Omitted discount and tax normalization in `check_invoice_total`;
- Unit, boundary, and multi-finding tests in `tests/test_verification_arithmetic.py`;
- `docs/decisions/0034-invoice-arithmetic-tolerances-and-fractional-rounding-bounds.md` (ADR 0034) and index update;
- `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`,
  `docs/release-evidence.md`, and `docs/PROGRESS.md` synchronized.

### Acceptance criteria

1. `rounding_discrepancy` appears in `FindingType` and is accepted by `VerificationFinding`
   (verified by `tests/test_verification_models.py`).
2. When discrepancy is between `0` and `0.02` inclusive, arithmetic checks emit `rounding_discrepancy`
   with `severity="low"` and structured details including `discrepancy` and `tolerance`
   (verified by `tests/test_verification_arithmetic.py`).
3. When discrepancy strictly exceeds `0.02`, arithmetic checks emit material mismatch findings
   (`invoice_total_mismatch`, `line_item_amount_mismatch`, `line_items_subtotal_mismatch`) with `severity="high"`
   (verified by `tests/test_verification_arithmetic.py`).
4. When `discount` is omitted (`None`) but `subtotal`, `tax`, and `total` are present, `check_invoice_total`
   correctly evaluates `subtotal + tax == total` rather than skipping (verified by `tests/test_verification_arithmetic.py`).
5. Full quality gate (`pytest --cov=veridoc`, `mypy`, `ruff`, `pip-audit`, distribution build, twine,
   `check_distribution.py`, `smoke_distribution.py`, and `test_documentation.py`) passes with zero regressions.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py` and `uv run pytest tests/test_verification_arithmetic.py`.
- Run `uv run pytest tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc`.
- Run `uv lock --check`, `uv run pip-audit`, `uv build --clear`, `uv run twine check dist/*`,
  `uv run python scripts/check_distribution.py`, and `scripts/smoke_distribution.py`.

### Exclusions

- Modifying `InvoiceExtraction` field types or persistence schemas.
- Modifying evaluation corpus ground truth manifests or preregistered evaluation thresholds.
- Arbitrary floating-point fuzzy matching (all arithmetic uses exact `Decimal` operations).

### Task list

1. Add Phase 27 specification to `docs/roadmap.md` and initialize `docs/PROGRESS.md`.
2. Record ADR 0034 (`docs/decisions/0034-invoice-arithmetic-tolerances-and-fractional-rounding-bounds.md`) and register it in `docs/decisions/README.md` and `docs/roadmap.md`.
3. Add `rounding_discrepancy` to `FindingType` in `src/veridoc/verification/models.py` with unit tests in `tests/test_verification_models.py`.
4. Update `_check_invoice_total` in `src/veridoc/verification/arithmetic.py` to support `DEFAULT_ROUNDING_TOLERANCE`, omitted discount/tax handling, and `rounding_discrepancy` findings, with tests in `tests/test_verification_arithmetic.py`.
5. Update `_check_line_item_amounts` and `_check_line_items_subtotal` in `src/veridoc/verification/arithmetic.py` with rounding tolerance and discrepancy classification, with tests in `tests/test_verification_arithmetic.py`.
6. Add integration, immutability, and verdict tests in `tests/test_verification_arithmetic.py`.
7. Update `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`, `docs/release-evidence.md`, and `docs/PROGRESS.md`, and run the full release gate.

## Phase 28: payment terms and due date consistency verification

Phase 28 implements deterministic payment terms and payable due date cross-field
verification (`veridoc.verification.payment_terms`) to detect predatory term acceleration
(shortened credit windows), calculation errors, and date extraction anomalies.

### Motivation and context

Under standard commercial contracts, payment terms (e.g. "Net 30", "Net 15", "Net 60",
"Due on receipt") establish the binding credit window between an invoice's issue date
(`invoice_date`) and when payment is legally due (`due_date`):
`expected_due_date = invoice_date + timedelta(days=terms_days)`.

Previously in Veridoc:
1. `check_invoice_dates` in `veridoc.verification.arithmetic` only checked that
   `invoice_date <= due_date`. An invoice specifying 30-day credit terms ("Net 30") with a
   due date only 3 days after issue cleared verification without review.
2. `check_payment_terms` in `veridoc.verification.field_history` only verified whether
   `invoice.payment_terms` matched *historical* invoices from the vendor. It never validated
   whether the invoice's own extracted `due_date` was consistent with its stated terms.

This gap allowed two major operational risks:
- **Predatory term acceleration**: Invoices stating standard credit terms ("Net 30") where the
  vendor artificially accelerates the due date (e.g. 5 or 10 days after issue), pressuring buyers
  into early cash disbursements or attempting to trigger unfair late fees.
- **Due date calculation errors & extraction mismatches**: Vendor ERP calendar math errors or
  OCR extraction errors (e.g. extracting a discount cutoff date or statement date instead of the
  net due date).

### Decision summary

See [ADR 0035](decisions/0035-payment-terms-due-date-consistency.md). Phase 28 adds:
- `payment_terms_due_date_mismatch` to `FindingType` in `veridoc.verification.models`.
- `parse_payment_terms_days(terms: str | None) -> int | None` pure parser supporting standard
  terms (`Net <N>`, cash discount `<D>/<T> Net <N>`, and immediate/`Due on receipt` terms) while
  safely returning `None` for unparseable or non-standard terms.
- Deterministic weekend business-day adjustment: accepting Monday due dates when the calculated
  due date lands on Saturday (+2 days) or Sunday (+1 day).
- `check_payment_terms_due_date(invoice: InvoiceExtraction) -> list[VerificationFinding]` pure function
  in `veridoc.verification.payment_terms`.
- Severity model: `high` severity for accelerated due dates (`due_date < expected_due_date`), protecting
  buyer working capital, and `medium` severity for extended due dates (`due_date > expected_due_date`).
- Integrated into `VerificationService.verify()`, routing non-conforming invoices to `review_required`.

### Deliverables

- `payment_terms_due_date_mismatch` added to `FindingType` in `veridoc.verification.models`;
- `parse_payment_terms_days()` and `check_payment_terms_due_date()` pure functions in
  `veridoc.verification.payment_terms`;
- `VerificationService.verify()` calls `check_payment_terms_due_date`;
- Focused unit and integration tests in `tests/test_verification_payment_terms.py` covering standard
  net terms, immediate terms, cash discounts, weekend adjustments, accelerated due dates, extended
  due dates, missing fields, immutability, service integration, and verdict derivation;
- `docs/decisions/0035-payment-terms-due-date-consistency.md` (ADR 0035) and index update;
- `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`,
  `docs/release-evidence.md`, and `docs/PROGRESS.md` synchronized.

### Acceptance criteria

1. `payment_terms_due_date_mismatch` appears in `FindingType` and is accepted by `VerificationFinding`
   (verified by `tests/test_verification_models.py`).
2. `parse_payment_terms_days` correctly parses standard Net terms (`Net 10`, `Net 15`, `Net 30`, `Net 45`,
   `Net 60`, `Net 90`, `Net 120`), cash discount net terms (`2/10 Net 30`), and immediate terms (`Due on receipt`,
   `Immediate`, `COD`), returning `None` for unparseable or non-standard terms
   (verified by `tests/test_verification_payment_terms.py`).
3. `check_payment_terms_due_date` returns `[]` when `invoice_date`, `due_date`, or `payment_terms` is missing,
   when terms are unparseable, when `due_date == expected_due_date`, or when `due_date` incorporates a valid
   weekend business-day roll (verified by `tests/test_verification_payment_terms.py`).
4. `check_payment_terms_due_date` returns `high` severity when `due_date < expected_due_date` (accelerated)
   and `medium` severity when `due_date > expected_due_date` (extended), with structured details
   (verified by `tests/test_verification_payment_terms.py`).
5. `VerificationService.verify()` includes payment terms due date findings and routes non-conforming invoices
   to `review_required` (verified by `tests/test_verification_payment_terms.py`).
6. Full quality gate (`pytest --cov=veridoc`, `mypy`, `ruff`, `pip-audit`, distribution build, twine,
   `check_distribution.py`, `smoke_distribution.py`, and `test_documentation.py`) passes with zero regressions.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py` and `uv run pytest tests/test_verification_payment_terms.py`.
- Run `uv run pytest tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc`.
- Run `uv lock --check`, `uv run pip-audit`, `uv build --clear`, `uv run twine check dist/*`,
  `uv run python scripts/check_distribution.py`, and `scripts/smoke_distribution.py`.

### Exclusions

- Modifying `InvoiceExtraction` field types or database schemas.
- Modifying evaluation corpus ground truth manifests or preregistered evaluation thresholds.
- Speculative parsing of complex non-standard contractual conditions (e.g. multi-stage milestones).

### Task list

1. Add Phase 28 specification to `docs/roadmap.md` and record ADR 0035 in `docs/decisions/`.
2. Register ADR 0035 in `docs/decisions/README.md` and initialize `docs/PROGRESS.md`.
3. Add `payment_terms_due_date_mismatch` to `FindingType` in `src/veridoc/verification/models.py` with unit tests in `tests/test_verification_models.py`.
4. Implement `parse_payment_terms_days` and `check_payment_terms_due_date` in `src/veridoc/verification/payment_terms.py` with unit tests in `tests/test_verification_payment_terms.py`.
5. Integrate `check_payment_terms_due_date` into `VerificationService.verify()` with service, immutability, and verdict tests in `tests/test_verification_payment_terms.py`.
6. Update `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`, `docs/release-evidence.md`, and `docs/PROGRESS.md`, and run the full release gate.

## Phase 29: CI quality gate restoration & tracked whitespace hygiene

Phase 29 restores GitHub Actions CI workflow to 100% green status by remediating
the trailing blank line whitespace violations causing git diff-check step failure
in `.github/workflows/ci.yml`.

### Motivation and context

The repository's CI pipeline executes `git diff --check "$(git hash-object -t tree /dev/null)" HEAD`
as its first quality gate step to enforce strict whitespace cleanliness across all tracked files.
Trailing blank lines at end of file in tracked documents caused remote CI runs to fail.
Per the autonomous engineering contract (§3 Priority 1), broken CI is top priority.

### Scope and deliverables

- Remediate trailing newline formatting in `docs/PROGRESS.md` to satisfy `git diff --check`.
- Add a local pre-commit verification command/test enforcing `git diff --check` so whitespace regressions are caught immediately.
- Verify full local CI parity (whitespace check, ruff check, ruff format, mypy, pytest coverage, pip-audit, twine, distribution smoke).
- Push phase branch, monitor GitHub Actions CI, and verify 100% green build.

### Acceptance criteria

1. `git diff --check "$(git hash-object -t tree /dev/null)" HEAD` exits 0 locally and in CI.
2. All local CI-parity checks and remote CI workflow runs pass 100%.
3. Full quality gate passes with zero regressions.

## Phase 30: excessive credit window and due date bound verification

Phase 30 introduces deterministic excessive credit window and due date bound verification
(ADR 0036) detecting invoices whose payable credit window (`due_date - invoice_date`)
exceeds standard commercial limits (`MAXIMUM_CREDIT_WINDOW_DAYS = 365`).

### Motivation and context

While Phase 28 (ADR 0035) flags payment terms and due date inconsistencies when explicit
contractual terms (such as "Net 30") are present, many commercial invoices lack an explicit
payment terms string or use free-form phrasing. When vision/OCR models hallucinate years
(e.g., misreading 2026 as 2036), confuse due dates with multi-year warranty termination dates,
or extract dates years into the future, the invoice previously bypassed verification and cleared
silently if `invoice_date <= due_date`.

Such multi-year due dates distort AP aging schedules, mislead cash forecasting, and indicate
either severe extraction errors or fictitious zombie liability schemes. Establishing an absolute
deterministic bound (`MAXIMUM_CREDIT_WINDOW_DAYS = 365`) ensures every invoice with an abnormal
credit window is routed to `review_required`.

### Scope and deliverables

- Pure constant `MAXIMUM_CREDIT_WINDOW_DAYS: Final[int] = 365` in `veridoc.verification.due_date_bounds`.
- `excessive_due_date_window` finding type added to `FindingType` in `veridoc.verification.models`.
- Pure deterministic check `check_excessive_due_date_window(invoice: InvoiceExtraction) -> list[VerificationFinding]`
  in `veridoc.verification.due_date_bounds`.
- Exclusion paths: returns `[]` when `invoice_date` is `None`, `due_date` is `None`, `due_date < invoice_date`,
  or `(due_date - invoice_date).days <= 365`.
- Triggering paths: returns one `excessive_due_date_window` finding (`severity="medium"`) when
  `(due_date - invoice_date).days > 365`, with structured details (`credit_window_days`, `max_allowed_days`,
  `invoice_date`, `due_date`).
- Integrated into `VerificationService.verify()`, routing violating invoices to `review_required`.
- Unit and integration tests in `tests/test_verification_due_date_bounds.py` covering standard credit
  windows, leap years, boundary conditions, excessive windows, missing fields, inverted dates,
  immutability, service integration, and verdict derivation.
- Documentation and release evidence synchronized across `docs/testing.md`, `docs/architecture.md`,
  `AGENTS.md`, `README.md`, `CHANGELOG.md`, `docs/release-evidence.md`, and `docs/PROGRESS.md`.

### Acceptance criteria

1. `excessive_due_date_window` appears in `FindingType` and is accepted by `VerificationFinding`
   (verified by `tests/test_verification_models.py`).
2. `check_excessive_due_date_window` returns `[]` when `invoice_date` or `due_date` is None,
   when `due_date < invoice_date`, or when `(due_date - invoice_date).days <= 365`
   (verified by `tests/test_verification_due_date_bounds.py`).
3. `check_excessive_due_date_window` returns one `excessive_due_date_window` finding with
   `severity="medium"` and structured details when `(due_date - invoice_date).days > 365`
   (verified by `tests/test_verification_due_date_bounds.py`).
4. `check_excessive_due_date_window` does not mutate the input invoice extraction
   (verified by `tests/test_verification_due_date_bounds.py`).
5. `VerificationService.verify()` includes `excessive_due_date_window` findings and routes
   violating invoices to `review_required` (verified by `tests/test_verification_due_date_bounds.py`).
6. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py` and `uv run pytest tests/test_verification_due_date_bounds.py`.
- Run `uv run pytest tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc`.
- Run `uv lock --check`, `uv run pip-audit`, `uv build --clear`, `uv run twine check dist/*`,
  `uv run python scripts/check_distribution.py`, and `scripts/smoke_distribution.py`.

### Exclusions

- Modifying `InvoiceExtraction` field types or persistence schemas.
- Modifying evaluation corpus ground truth manifests or preregistered evaluation thresholds.
- Overriding contractual terms shorter than 365 days (owned by Phase 28 `check_payment_terms_due_date`).

### Task list

1. Add Phase 30 specification to `docs/roadmap.md` and record ADR 0036 in `docs/decisions/`.
2. Register ADR 0036 in `docs/decisions/README.md` and initialize `docs/PROGRESS.md`.
3. Add `excessive_due_date_window` to `FindingType` in `src/veridoc/verification/models.py` with unit tests in `tests/test_verification_models.py`.
4. Implement `MAXIMUM_CREDIT_WINDOW_DAYS` and `check_excessive_due_date_window` in `src/veridoc/verification/due_date_bounds.py` with unit tests in `tests/test_verification_due_date_bounds.py`.
5. Integrate `check_excessive_due_date_window` into `VerificationService.verify()` with service, immutability, and verdict tests in `tests/test_verification_due_date_bounds.py`.
6. Update `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`, `docs/release-evidence.md`, and `docs/PROGRESS.md`, and run the full release gate.

## Phase 31: document type verification

Phase 31 introduces deterministic document type verification (ADR 0037) detecting
non-invoice documents (`document_type != "invoice"`, including `"purchase_order"` and
`"unknown"`) to prevent unearned `clear` verdicts on non-invoice instruments.

### Motivation and context

Veridoc's version 1 reconciliation pipeline is engineered specifically for invoice and
purchase-order reconciliation. Document extraction produces a structured `document_type`
field (`Literal["invoice", "purchase_order", "unknown"]`). However, prior to Phase 31,
`VerificationService` did not inspect `invoice.document_type`.

When upstream workflows or operators upload an internal purchase order, a vendor's
copy of a purchase order, or an unclassified document (e.g., quotes, packing slips,
receipts, or terms pages extracted as `unknown`), `VerificationService` previously
evaluated the document against invoice rules. If the line items and arithmetic balanced
and reference data produced no conflicts, non-invoice documents could receive an unearned
`clear` processing verdict.

Allowing purchase orders to clear invoice verification risks duplicate payment or
unauthorized disbursement. Allowing unknown documents to clear pollutes accounts payable
ledgers with invalid records. Establishing an explicit deterministic check ensures that only
genuine invoices (`document_type == "invoice"`) can clear processing, while non-invoice
documents are immediately flagged with `severity="high"` for mandatory human review.

### Scope and deliverables

- `unsupported_document_type` finding type added to `FindingType` in `veridoc.verification.models`.
- Pure deterministic check `check_document_type(invoice: InvoiceExtraction) -> list[VerificationFinding]`
  in `veridoc.verification.document_type`.
- Exclusion paths: returns `[]` when `invoice.document_type == "invoice"`.
- Triggering paths: returns one `unsupported_document_type` finding (`severity="high"`) when
  `invoice.document_type == "purchase_order"` or `invoice.document_type == "unknown"`, with
  structured details (`document_type`).
- Integrated into `VerificationService.verify()`, routing violating non-invoice documents to `review_required`.
- Unit and integration tests in `tests/test_verification_document_type.py` covering valid invoices,
  purchase orders, unknown documents, immutability, service integration, and verdict derivation.
- Documentation and release evidence synchronized across `docs/testing.md`, `docs/architecture.md`,
  `AGENTS.md`, `README.md`, `CHANGELOG.md`, `docs/release-evidence.md`, and `docs/PROGRESS.md`.

### Acceptance criteria

1. `unsupported_document_type` appears in `FindingType` and is accepted by `VerificationFinding`
   (verified by `tests/test_verification_models.py`).
2. `check_document_type` returns `[]` when `invoice.document_type == "invoice"`
   (verified by `tests/test_verification_document_type.py`).
3. `check_document_type` returns one `unsupported_document_type` finding with `severity="high"`
   and structured details when `invoice.document_type == "purchase_order"` or `"unknown"`
   (verified by `tests/test_verification_document_type.py`).
4. `check_document_type` does not mutate the input invoice extraction
   (verified by `tests/test_verification_document_type.py`).
5. `VerificationService.verify()` includes `unsupported_document_type` findings and routes
   violating documents to `review_required` with `highest_severity="high"`
   (verified by `tests/test_verification_document_type.py`).
6. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py` and `uv run pytest tests/test_verification_document_type.py`.
- Run `uv run pytest tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc`.
- Run `uv lock --check`, `uv run pip-audit`, `uv build --clear`, `uv run twine check dist/*`,
  `uv run python scripts/check_distribution.py`, and `scripts/smoke_distribution.py`.

### Exclusions

- Modifying `DocumentType` literals or `InvoiceExtraction` field types.
- Rejecting non-invoice documents at the ingestion/extraction boundary before review snapshot creation.
- Modifying evaluation corpus ground truth manifests or preregistered evaluation thresholds.

### Task list

1. Record ADR 0037 in `docs/decisions/` and register in decisions index.
2. Define Phase 31 specification in `docs/roadmap.md`.
3. Initialize `docs/PROGRESS.md` for Phase 31.
4. Add `unsupported_document_type` to `FindingType` in `src/veridoc/verification/models.py` with unit test in `tests/test_verification_models.py`.
5. Implement `check_document_type` in `src/veridoc/verification/document_type.py` with unit tests in `tests/test_verification_document_type.py`.
6. Integrate `check_document_type` into `VerificationService.verify()` with service, immutability, and verdict tests in `tests/test_verification_document_type.py`.
7. Update `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`, `docs/release-evidence.md`, and `docs/PROGRESS.md`, and run the full release gate.

## Phase 32: extraction uncertainty verification

Phase 32 introduces deterministic extraction uncertainty verification (ADR 0038)
detecting declared extraction ambiguities (`len(invoice.uncertainties) > 0`)
to prevent unearned `clear` processing verdicts when upstream extraction explicitly
declares that extracted fields or the document could not be determined with certainty.

### Motivation and context

Veridoc's document-intelligence pipeline relies on structured extraction models
that populate `uncertainties: list[ExtractionUncertainty] = Field(default_factory=list)`.
Each uncertainty captures an optional `field: str | None` and a required `reason: str`.
Extraction prompts explicitly instruct models: "If a field is not present or cannot be
determined with certainty, leave it null or unknown. Record ambiguities in uncertainties."

Prior to Phase 32, `VerificationService` did not inspect `invoice.uncertainties`.
Consequently, an invoice with explicit perceptual ambiguities (e.g., watermarks obscuring
the total, torn edges obscuring the invoice date, ambiguous handwriting, or unreadable
line-item prices) could pass arithmetic and reference checks and receive an unearned
`clear` processing verdict.

Allowing invoices with declared extraction uncertainties to clear automated reconciliation
introduces severe financial and operational hazards:
1. **False Straight-Through Processing**:
   Accounts payable automation relies on the guarantee that `clear` invoices require no
   human intervention. Posting data with known perceptual ambiguities directly to ledgers
   risks undetected accounting discrepancies.
2. **Breach of the Document-Intelligence Contract**:
   Veridoc's core mission is deciding whether data extracted from invoices can be trusted.
   Ignoring explicit uncertainty declarations from the extraction stage contradicts this
   foundational purpose.
3. **Audit Trail Blindspot**:
   Downstream reviewers and auditors cannot easily distinguish between high-confidence
   extractions and extractions where the model explicitly recorded ambiguities unless
   those ambiguities are elevated into first-class verification findings.

Establishing a deterministic check over `invoice.uncertainties` ensures that any invoice
with declared extraction ambiguities is immediately flagged with `severity="medium"`,
routing the document to mandatory human review (`review_required`).

### Scope and deliverables

- `extraction_uncertainty` finding type added to `FindingType` in `veridoc.verification.models`.
- Pure deterministic check `check_extraction_uncertainties(invoice: InvoiceExtraction) -> list[VerificationFinding]`
  in `veridoc.verification.uncertainties`.
- Exclusion paths: returns `[]` when `not invoice.uncertainties`.
- Triggering paths: returns one `extraction_uncertainty` finding (`severity="medium"`) for each
  entry in `invoice.uncertainties`, preserving original list order, with structured details
  (`field`, `reason`, `uncertainty_index`).
- Integrated into `VerificationService.verify()`, routing violating invoices to `review_required`.
- Unit and integration tests in `tests/test_verification_uncertainties.py` covering empty uncertainties,
  single uncertainty with field, general document uncertainty (`field=None`), multiple uncertainties,
  input immutability, service integration, and verdict derivation.
- Documentation and release evidence synchronized across `docs/testing.md`, `docs/architecture.md`,
  `AGENTS.md`, `README.md`, `CHANGELOG.md`, `docs/release-evidence.md`, and `docs/PROGRESS.md`.

### Acceptance criteria

1. `extraction_uncertainty` appears in `FindingType` and is accepted by `VerificationFinding`
   (verified by `tests/test_verification_models.py`).
2. `check_extraction_uncertainties` returns `[]` when `invoice.uncertainties` is empty
   (verified by `tests/test_verification_uncertainties.py`).
3. `check_extraction_uncertainties` returns one `extraction_uncertainty` finding with `severity="medium"`
   and structured details for each declared uncertainty in `invoice.uncertainties`
   (verified by `tests/test_verification_uncertainties.py`).
4. `check_extraction_uncertainties` does not mutate the input invoice extraction
   (verified by `tests/test_verification_uncertainties.py`).
5. `VerificationService.verify()` includes `extraction_uncertainty` findings and routes
   violating documents to `review_required` (verified by `tests/test_verification_uncertainties.py`).
6. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py` and `uv run pytest tests/test_verification_uncertainties.py`.
- Run `uv run pytest tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc`.
- Run `uv lock --check`, `uv run pip-audit`, `uv build --clear`, `uv run twine check dist/*`,
  `uv run python scripts/check_distribution.py`, and `scripts/smoke_distribution.py`.

### Exclusions

- Modifying `ExtractionUncertainty` schema or `InvoiceExtraction.uncertainties` field types.
- Modifying extraction prompt instructions or mock models.
- Modifying evaluation corpus ground truth manifests or preregistered evaluation thresholds.

### Micro-task breakdown

1. Record ADR 0038 in `docs/decisions/` and register in decisions index.
2. Define Phase 32 specification in `docs/ROADMAP.md`.
3. Initialize `docs/PROGRESS.md` for Phase 32.
4. Add `extraction_uncertainty` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add unit tests for `extraction_uncertainty` in `tests/test_verification_models.py`.
6. Implement `check_extraction_uncertainties` in `src/veridoc/verification/uncertainties.py`.
7. Add unit tests for `check_extraction_uncertainties` in `tests/test_verification_uncertainties.py`.
8. Integrate `check_extraction_uncertainties` into `VerificationService.verify()`.
9. Add immutability, service integration, and verdict tests in `tests/test_verification_uncertainties.py`.
10. Update `docs/testing.md` test inventory and guide.
11. Update `docs/architecture.md`, `AGENTS.md`, and `README.md`.
12. Update `CHANGELOG.md` for Phase 32.
13. Record Phase 32 completion snapshot in `docs/release-evidence.md`.
14. Mark Phase 32 complete in `docs/ROADMAP.md` and update approval rule.
15. Finalize `docs/PROGRESS.md` and verify full CI parity.

## Phase 33: required invoice field completeness verification

Phase 33 introduces deterministic required-field completeness verification
(ADR 0039) detecting extractions that omit critical invoice identity or
monetary fields, preventing sparse or partially blank extractions from
receiving an unearned `clear` processing verdict.

### Motivation and context

Every existing deterministic rule is conditional on at least one extracted
field being present. For example, `check_duplicate_invoice_number` returns no
finding when `invoice_number` is `None`, `check_invoice_staleness`,
`check_future_invoice_date`, `check_payment_terms_due_date`, and
`check_excessive_due_date_window` all return no finding when `invoice_date` or
`due_date` is `None`, `check_non_positive_invoice_total` and the arithmetic
checks return no finding when `total` is `None`, and same-currency historical
comparisons silently skip when `currency` is `None`. A particularly sparse
extraction—or a document that is an invoice in name only—can therefore pass
every check and clear automatically even though the facts required for
accounts-payable posting and audit identity are absent.

Four fields are required for a genuinely verifiable invoice:

1. `invoice_number` — the vendor-scoped identity used for duplicate detection,
   review evidence, and AP posting. Without it the same invoice can be paid
   repeatedly.
2. `invoice_date` — the anchor for staleness, future-date, payment-term, and
   credit-window checks. Without it every date rule is silently skipped.
3. `currency` — the unit of every monetary amount. Without it historical
   comparisons are skipped and the payable amount is ambiguous.
4. `total` — the payable amount. Without it positivity, arithmetic, purchase
   order ceiling, and historical-outlier checks are all skipped.

Vendor identity is deliberately excluded from this rule: it already produces a
dedicated `insufficient_history` finding and a vendor-resolution result.

### Decision summary

See [ADR 0039](decisions/0039-required-invoice-field-completeness.md). Phase 33 adds:

- `missing_required_field` to `FindingType` in `veridoc.verification.models`;
- `REQUIRED_INVOICE_FIELDS` and `check_required_fields(invoice)` in
  `veridoc.verification.completeness`;
- one `missing_required_field` finding per absent required field, in fixed
  order, with `invoice_number` and `total` at `high` severity and
  `invoice_date` and `currency` at `medium` severity;
- `VerificationService.verify()` calls `check_required_fields` first;
- `tests/test_verification_completeness.py` covering each excluded and
  triggering field, multiple missing fields, empty extractions, structured
  details, input immutability, service integration, and verdict derivation;

### Deliverables

- `missing_required_field` added to `FindingType` in `veridoc.verification.models`;
- `REQUIRED_INVOICE_FIELDS` constant and `check_required_fields()` pure function
  in `veridoc.verification.completeness`;
- `VerificationService.verify()` invokes `check_required_fields`;
- focused module tests covering every required field independently and in
  combination;
- ADR 0039 and the decisions index;
- synchronized `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`,
  `README.md`, `CHANGELOG.md`, `docs/release-evidence.md`, and
  `docs/PROGRESS.md`.

### Acceptance criteria

1. `missing_required_field` appears in `FindingType` and is accepted by
   `VerificationFinding` (verified by `tests/test_verification_models.py`).
2. `check_required_fields` returns `[]` for an invoice with `invoice_number`,
   `invoice_date`, `currency`, and `total` populated (verified by
   `tests/test_verification_completeness.py`).
3. `check_required_fields` returns exactly one `missing_required_field` finding
   per absent required field, in fixed field order, with the documented
   severities and `details={"field": <name>}` (verified by
   `tests/test_verification_completeness.py`).
4. A completely empty invoice extraction yields four findings and cannot clear
   (verified by `tests/test_verification_completeness.py`).
5. `check_required_fields` does not mutate the input extraction (verified by
   `tests/test_verification_completeness.py`).
6. `VerificationService.verify()` includes completeness findings and routes
   violating invoices to `review_required` (verified by
   `tests/test_verification_completeness.py`).
7. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py` and
  `uv run pytest tests/test_verification_completeness.py`.
- Run `uv run pytest tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc`.
- Run `uv lock --check`, `uv run pip-audit`, `uv build --clear`,
  `uv run twine check dist/*`, `uv run python scripts/check_distribution.py`,
  and the isolated distribution smoke tests.
- Push the phase branch and verify the GitHub Actions workflow is green.

### Exclusions

- Requiring vendor identity, `due_date`, `payment_terms`, `subtotal`, `tax`,
  `discount`, or line items, all of which are legitimately optional and in
  several cases already covered by other rules.
- Modifying `InvoiceExtraction` schemas, extraction prompts, persistence
  schemas, or evaluation corpus manifests.
- Rejecting incomplete documents at the ingestion or extraction boundary.

### Micro-task breakdown

1. Add the Phase 33 specification to `docs/roadmap.md`.
2. Record ADR 0039 and register it in the decisions index.
3. Add `missing_required_field` to `FindingType` with a model test.
4. Implement `REQUIRED_INVOICE_FIELDS` and `check_required_fields` with tests.
5. Integrate `check_required_fields` into `VerificationService.verify()` with
   service and verdict tests.
6. Update `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`, `README.md`,
   `CHANGELOG.md`, `docs/release-evidence.md`, and `docs/PROGRESS.md`.
7. Run the full release gate, push, and verify remote CI.

## Phase 34: line item completeness and derived subtotal verification

Phase 34 adds deterministic line-item completeness verification and closes the
subtotal bypass caused by omitted line totals (ADR 0040), preventing line items
that cannot be identified or priced from being silently skipped.

### Motivation and context

Phase 33 requires header identity and monetary fields. Line items remained a
blind spot:

- `line_item_key` returns `None` when both `product_identifier` and
  `description` are absent or blank. Duplicate detection, vendor-history
  occurrence, historical price/quantity statistics, and purchase-order matching
  all skip such a line, so it can never be reconciled.
- A line item may have no monetary data, or only one of `quantity` and
  `unit_price`. Its amount is then neither checked by line-item arithmetic nor
  usable by subtotal verification.
- `check_line_items_subtotal` returned early when any `total_price` was absent,
  even when `quantity * unit_price` was derivable. One omitted line total
  disabled subtotal verification for the entire invoice.

### Decision summary

See [ADR 0040](decisions/0040-line-item-completeness-and-derived-subtotals.md).
Phase 34 adds:

- `incomplete_line_item` to `FindingType` in `veridoc.verification.models`;
- `check_line_item_completeness(invoice)` in
  `veridoc.verification.line_item_completeness`;
- identity and amount requirements per line item, in line-item order with
  identity before amount, both at `medium` severity;
- derived `quantity * unit_price` line totals inside
  `check_line_items_subtotal` when `total_price` is absent;
- `VerificationService.verify()` integration after header completeness;
- `tests/test_verification_line_item_completeness.py` and extended arithmetic
  tests covering all paths.

### Deliverables

- `incomplete_line_item` finding type;
- `check_line_item_completeness` pure function with the documented requirements;
- `check_line_items_subtotal` derives omitted line totals instead of returning
  early;
- focused unit, ordering, immutability, service integration, verdict, and
  subtotal-derivation tests;
- ADR 0040 and decisions-index registration;
- synchronized `docs/testing.md`, `docs/architecture.md`, `AGENTS.md`,
  `README.md`, `CHANGELOG.md`, `docs/release-evidence.md`, and
  `docs/PROGRESS.md`.

### Acceptance criteria

1. `incomplete_line_item` appears in `FindingType` and is accepted by
   `VerificationFinding` (verified by `tests/test_verification_models.py`).
2. `check_line_item_completeness` returns `[]` for an invoice with no line items
   and for line items that have an identity and a total or both quantity and
   unit price (verified by `tests/test_verification_line_item_completeness.py`).
3. Missing identity yields one `medium` finding with `field="identity"`; an
   amount that cannot be derived yields one `medium` finding with
   `field="amount"` (verified by
   `tests/test_verification_line_item_completeness.py`).
4. Multiple line items produce findings in line-item order with identity before
   amount, and `total_price=0` counts as present (verified by
   `tests/test_verification_line_item_completeness.py`).
5. `check_line_item_completeness` does not mutate the input extraction
   (verified by `tests/test_verification_line_item_completeness.py`).
6. `VerificationService.verify()` reports completeness findings and routes to
   `review_required` (verified by
   `tests/test_verification_line_item_completeness.py`).
7. `check_line_items_subtotal` derives `quantity * unit_price` when a line total
   is absent, still honors rounding tolerance, and flags material mismatches
   (verified by `tests/test_verification_arithmetic.py`).
8. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_line_item_completeness.py tests/test_verification_arithmetic.py`.
- Run `uv run pytest tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc`.
- Run `uv lock --check`, `uv run pip-audit`, `uv build --clear`,
  `uv run twine check dist/*`, `uv run python scripts/check_distribution.py`,
  and the isolated distribution smoke tests.
- Push the phase branch and verify the GitHub Actions workflow is green.

### Exclusions

- Requiring line items on every invoice; summary invoices remain valid.
- Requiring quantity or unit price when `total_price` is present.
- Judging line-item sign or value; Phases 25 and 27 own those rules.
- Modifying extraction schemas, persistence, prompts, or evaluation manifests.

### Micro-task breakdown

1. Add the Phase 34 specification and ADR 0040.
2. Add `incomplete_line_item` to `FindingType` with a model test.
3. Implement `check_line_item_completeness` with unit tests.
4. Integrate the completeness check into `VerificationService.verify()`.
5. Derive omitted line totals in `check_line_items_subtotal` with tests.
6. Update affected graph, service, and integration fixtures.
7. Update documentation, release evidence, and the progress record.
8. Run the full release gate, push, and verify remote CI.

## Phase 35: vendor bank account checksum verification

Phase 35 adds deterministic ISO 13616 IBAN structure and mod-97 checksum
verification for the extracted `vendor_bank_account` (ADR 0041), so that OCR
digit misreads and fabricated remit-to accounts are routed to review even when
the vendor registry cannot reconcile them.

### Objective

An invoice whose `vendor_bank_account` is IBAN-shaped but fails its country
length or mod-97 checksum yields a `high` `invalid_bank_account` finding and a
`review_required` verdict through the real `VerificationService` and
processing graph. Valid IBANs, absent accounts, and non-IBAN domestic account
numbers produce no finding.

### Scope

- `invalid_bank_account` added to `FindingType`;
- pure `check_bank_account_checksum(invoice)` in
  `veridoc.verification.bank_account`, with an IBAN country-length table;
- `VerificationService.verify()` integration after line-item completeness;
- fixtures that use a checksum-invalid IBAN-shaped value are corrected;
- ADR 0041, decisions index, testing/architecture/AGENTS/README/CHANGELOG,
  release evidence, and progress record updates.

### Acceptance criteria

1. `invalid_bank_account` is accepted by `VerificationFinding`.
2. A valid IBAN (spaced or compact, mixed case) produces no finding.
3. An IBAN-shaped value with a wrong checksum produces one `high` finding with
   `details` carrying the normalized account and `reason="checksum"`.
4. An IBAN-shaped value whose length differs from the country length produces
   one `high` finding with `reason="length"`.
5. Absent, blank, and non-IBAN-shaped (domestic) accounts produce no finding.
6. The check does not mutate the input extraction.
7. `VerificationService.verify()` reports the finding and routes to
   `review_required`.
8. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- `uv run pytest tests/test_verification_bank_account.py tests/test_verification_models.py tests/test_documentation.py`
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`
- `uv run pytest --cov=veridoc`
- `uv lock --check`, `uv run pip-audit`, `uv build --clear`,
  `uv run twine check dist/*`, `uv run python scripts/check_distribution.py`,
  and the isolated wheel/sdist smoke tests.
- End to end: run `VerificationService` on a valid and an invalid IBAN; push
  and verify GitHub Actions is green.

### Exclusions

- National account-number (BBAN) checksums beyond IBAN: per-country rules are
  large and brittle.
- Tax identifier format validation: formats vary and need a separate decision.
- Extending vendor-registry matching or changing persistence schemas.

### Micro-task breakdown

1. Add the Phase 35 specification and ADR 0041.
2. Register ADR 0041 in the decisions index.
3. Add `invalid_bank_account` to `FindingType` with a model test.
4. Add the IBAN length table and mod-97 helper with tests.
5. Implement `check_bank_account_checksum` with unit tests per path.
6. Integrate into `VerificationService.verify()` with service/verdict tests.
7. Correct any fixture using a checksum-invalid IBAN-shaped value.
8. Update documentation, release evidence, and the progress record.
9. Run the full release gate, push, open a draft PR, and verify remote CI.

## Phase 36: vendor VAT identifier format verification

Phase 36 adds deterministic national VAT number structure verification for the
extracted `vendor_tax_id` (ADR 0042), so that OCR misreads and fabricated
tax identifiers are routed to review even when the vendor registry cannot
reconcile them. It is the tax-identifier counterpart of Phase 35.

### Objective

An invoice whose `vendor_tax_id` carries a recognized EU/UK VAT country prefix
but violates that country's structure yields a `medium` `invalid_tax_id`
finding and a `review_required` verdict through the real
`VerificationService`. Structurally valid VAT numbers, absent identifiers, and
identifiers without a recognized prefix produce no finding.

### Scope

- `invalid_tax_id` added to `FindingType`;
- pure `check_tax_id_format(invoice)` in `veridoc.verification.tax_id`, with a
  per-country structure table (format only, no checksums);
- `VerificationService.verify()` integration after bank account verification;
- ADR 0042, decisions index, testing/architecture/AGENTS/README/CHANGELOG,
  release evidence, and progress record updates.

### Acceptance criteria

1. `invalid_tax_id` is accepted by `VerificationFinding`.
2. Structurally valid VAT numbers (spaced, punctuated, lowercase) produce no
   finding for every table country.
3. A recognized-prefix identifier with the wrong structure produces one
   `medium` finding whose `details` carry `field`, the normalized `tax_id`,
   and the `country` prefix.
4. Absent, blank, and unrecognized-prefix (domestic) identifiers produce no
   finding.
5. The check does not mutate the input extraction.
6. `VerificationService.verify()` reports the finding and routes to
   `review_required`.
7. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- `uv run pytest tests/test_verification_tax_id.py tests/test_verification_models.py tests/test_documentation.py`
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`
- `uv run pytest --cov=veridoc`
- `uv lock --check`, `uv run pip-audit`, `uv build --clear`,
  `uv run twine check dist/*`, `uv run python scripts/check_distribution.py`,
  and the isolated wheel/sdist smoke tests.
- End to end: run `VerificationService` on a valid and an invalid VAT number;
  push and verify GitHub Actions is green.

### Exclusions

- Per-country VAT checksum algorithms: large, brittle, and a separate decision.
- Online VIES validation: needs network access and credentials.
- Non-European tax identifier schemes: no recognized prefix, so ignored.

### Micro-task breakdown

1. Add the Phase 36 specification and ADR 0042.
2. Register ADR 0042 in the decisions index.
3. Add `invalid_tax_id` to `FindingType` with a model test.
4. Add the per-country VAT structure table with a test.
5. Implement `check_tax_id_format` with unit tests per path.
6. Integrate into `VerificationService.verify()` with service/verdict tests.
7. Update documentation, release evidence, and the progress record.
8. Run the full release gate, push, open a draft PR, and verify remote CI.


## Phase 37: ISO 4217 currency code verification

Phase 37 adds deterministic currency code verification against the authoritative
ISO 4217 standard (ADR 0043), ensuring that extracted 3-letter currency codes
that do not correspond to any recognized international currency are flagged and
routed to review before accounting or payment systems process them. It is the
currency counterpart of Phase 35 (IBAN format/checksum) and Phase 36 (VAT format).

### Objective

An invoice whose extracted `currency` is present but does not match any recognized
ISO 4217 three-letter currency code (e.g. `XYZ`, `INV`, `TOT`, `FOO`) yields a
`medium` `invalid_currency` finding and a `review_required` verdict through the
real `VerificationService`. Recognized ISO 4217 currency codes (e.g. `USD`, `EUR`,
`GBP`, `CAD`, `JPY`) and absent (`None`) currencies produce no finding (omitted
currency is handled by Phase 33 required-field completeness).

### Scope

- `invalid_currency` added to `FindingType`;
- pure `check_currency_code(invoice)` in `veridoc.verification.currency`, with the
  authoritative ISO 4217 currency code table;
- `VerificationService.verify()` integration after tax ID format verification;
- ADR 0043, decisions index, testing/architecture/AGENTS/README/CHANGELOG,
  release evidence, and progress record updates.

### Acceptance criteria

1. `invalid_currency` is accepted by `VerificationFinding`.
2. Valid ISO 4217 currency codes produce no finding.
3. Lowercase or whitespace-padded valid codes normalize cleanly and produce no finding.
4. An unrecognized / invalid 3-letter code produces one `medium` finding whose
   `details` carry `field="currency"` and the normalized `currency`.
5. Absent (`None`) or empty string currency produces no finding.
6. The check does not mutate the input extraction.
7. `VerificationService.verify()` reports the finding and routes to `review_required`.
8. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- `uv run pytest tests/test_verification_currency.py tests/test_verification_models.py tests/test_documentation.py`
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`
- `uv run pytest --cov=veridoc`
- `uv lock --check`, `uv run pip-audit`, `uv build --clear`,
  `uv run twine check dist/*`, `uv run python scripts/check_distribution.py`,
  and the isolated wheel/sdist smoke tests.
- End to end: run `VerificationService` on a valid and an invalid currency code;
  push and verify GitHub Actions is green.

### Exclusions

- Historical / discontinued currency conversion rates.
- Crypto-asset or non-fiat codes not recognized by ISO 4217.
- Automated currency conversion or FX rate lookups.

### Micro-task breakdown

1. Add the Phase 37 specification and ADR 0043.
2. Register ADR 0043 in the decisions index.
3. Add `invalid_currency` to `FindingType` with a model test.
4. Add the ISO 4217 currency code table and `check_currency_code` rule.
5. Add unit tests covering all paths and input immutability.
6. Register test module in documentation.
7. Integrate into `VerificationService.verify()` with service/verdict tests.
8. Update documentation, release evidence, and the progress record.
9. Run the full release gate, push, open a draft PR, and verify remote CI.

## Phase 38: excessive tax amount verification

Phase 38 adds deterministic verification of invoice tax amounts against pre-tax
subtotals and payable totals (ADR 0044). In standard commercial taxation (VAT,
GST, sales tax), statutory rates represent a bounded fraction of the taxable
base. An extracted tax amount exceeding the subtotal (`tax > subtotal` when
`subtotal > 0`), or exceeding the total payable amount (`tax > total` when
`subtotal` is omitted and `total > 0`), indicates an OCR decimal-shift defect,
field transposition, or invoice distortion, which must be routed to human review.

### Objective

An invoice whose extracted `tax` amount exceeds the `subtotal` (an effective
tax rate > 100%), or exceeds the `total` when `subtotal` is absent, yields a
`high`-severity `excessive_tax` finding and a `review_required` verdict through
`VerificationService`. Invoices with valid commercial tax proportions
(`tax <= subtotal`), zero tax, absent tax, or absent subtotal and total produce
no finding.

### Scope

- `excessive_tax` added to `FindingType` in `veridoc.verification.models`;
- pure `check_excessive_tax(invoice: InvoiceExtraction, max_tax_rate: Decimal = Decimal("1.00"))`
  in `veridoc.verification.tax_bounds`;
- structured details: `"field": "tax"`, `"tax"`, `"subtotal"`, `"effective_tax_rate"`,
  and `"max_tax_rate"` (or `"total"` when subtotal is omitted);
- `VerificationService.verify()` integration before arithmetic checks;
- ADR 0044, decisions index, testing/architecture/AGENTS/README/CHANGELOG,
  release evidence, and progress record updates.

### Acceptance criteria

1. `excessive_tax` appears in `FindingType` and is accepted by `VerificationFinding`.
2. Invoices with `tax <= subtotal` (including 0%, standard commercial rates 5-27%, and 100%) produce no finding.
3. Invoices where `subtotal > 0` and `tax > subtotal` produce one `high`-severity finding with `field="tax"`, `tax`, `subtotal`, and `effective_tax_rate`.
4. Invoices where `subtotal is None`, `total > 0`, and `tax > total` produce one `high`-severity finding with `field="tax"`, `tax`, and `total`.
5. Invoices with absent (`None`) tax or absent subtotal and total produce no finding.
6. Invoices with non-positive subtotals or totals (`<= 0`) produce no finding here (deferred to `non_positive_subtotal` / `non_positive_invoice_total`).
7. The check does not mutate the input extraction.
8. `VerificationService.verify()` reports the finding and routes the verdict to `review_required`.
9. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- `uv run pytest tests/test_verification_tax_bounds.py tests/test_verification_models.py tests/test_documentation.py`
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`
- `uv run pytest --cov=veridoc`
- `uv lock --check`, `uv run pip-audit`, `uv build --clear`,
  `uv run twine check dist/*`, `uv run python scripts/check_distribution.py`,
  and the isolated wheel/sdist smoke tests.
- End to end: run `VerificationService` on valid and excessive tax amounts; push and verify GitHub Actions CI is green.

### Exclusions

- Multi-rate line-item level VAT schedule attribution.
- Product-category tax exemption certificates.
- Municipal/state bracket breakdown calculation.

### Micro-task breakdown

1. Add Phase 38 specification in `docs/roadmap.md`.
2. Record ADR 0044 in `docs/decisions/0044-excessive-tax-amount-verification.md`.
3. Register ADR 0044 in the decisions index.
4. Add `excessive_tax` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance test for `excessive_tax` in `tests/test_verification_models.py`.
6. Implement `check_excessive_tax` in `src/veridoc/verification/tax_bounds.py`.
7. Add unit tests covering all paths and input immutability in `tests/test_verification_tax_bounds.py`.
8. Register `test_verification_tax_bounds` in `docs/testing.md`.
9. Integrate `check_excessive_tax` into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
10. Add `VerificationService` integration and verdict tests in `tests/test_verification_tax_bounds.py`.
11. Update documentation (`README.md`, `CHANGELOG.md`, `docs/architecture.md`, `AGENTS.md`).
12. Mark Phase 38 complete in `docs/roadmap.md` approval rule.
13. Record Phase 38 completion snapshot in `docs/release-evidence.md`.
14. Record Phase 38 progress in `docs/PROGRESS.md`.
15. Push micro-commits, open draft PR, monitor and verify remote CI.

## Phase 39: invoice number format and placeholder verification

Phase 39 adds deterministic verification of invoice number syntax, length, and
placeholder detection (ADR 0045). In commercial accounts payable (AP) and ERP
reconciliation, `invoice_number` is the core transaction identifier. Vision/OCR
models frequently transcribe generic field labels (e.g. `INVOICE`, `INV#`,
`BILL NO`), placeholder tokens (`N/A`, `NONE`, `NULL`, `UNKNOWN`, `TBD`), pure
punctuation (`-`, `/`, `.`), multi-line blocks with control characters, or
runaway paragraphs (> 64 characters) into the invoice number field. When unflagged,
such extractions corrupt accounts-payable ledgers and defeat duplicate invoice
detection.

### Objective

An invoice whose extracted `invoice_number` is a generic placeholder, field
label, blank or punctuation-only string, contains control characters or newlines,
or exceeds 64 characters yields a `high`-severity `invalid_invoice_number`
finding and routes to `review_required` in `VerificationService`. Genuine
commercial invoice numbers (e.g. `INV-2026-001`, `987654`, `A/102-B`) and absent
(`None`) invoice numbers produce no finding (omitted invoice number is cleanly
handled by Phase 33 required-field completeness).

### Scope

- `invalid_invoice_number` added to `FindingType` in `veridoc.verification.models`;
- pure `check_invoice_number_format(invoice: InvoiceExtraction)` in
  `veridoc.verification.invoice_number`;
- comprehensive canonical placeholder set and label pattern matching;
- structured details: `"field": "invoice_number"`, `"invoice_number"`, and `"reason"`;
- `VerificationService.verify()` integration;
- ADR 0045, decisions index, testing/architecture/AGENTS/README/CHANGELOG,
  release evidence, and progress record updates.

### Acceptance criteria

1. `invalid_invoice_number` appears in `FindingType` and is accepted by `VerificationFinding`.
2. Valid commercial invoice numbers (e.g. `INV-2026-001`, `987654`, `A/102-B`) produce no finding.
3. Invoices with placeholder numbers (`N/A`, `NONE`, `NULL`, `UNKNOWN`, `TBD`, `PENDING`, `VOID`, `SAMPLE`) produce one `high`-severity finding with `reason="placeholder"`.
4. Invoices with generic header labels (`INVOICE`, `INVOICE NUMBER`, `INV #`, `BILL NO`, `NUMBER`) produce one `high`-severity finding with `reason="generic_label"`.
5. Invoices with blank or pure punctuation strings (`"-"`, `"---"`, `"."`, `"/"`, `"   "`) produce one `high`-severity finding with `reason="blank_or_punctuation"`.
6. Invoices with control characters or newlines produce one `high`-severity finding with `reason="control_characters"`.
7. Invoices with runaway length (> 64 characters) produce one `high`-severity finding with `reason="excessive_length"`.
8. Invoices with absent (`None`) invoice number produce no finding.
9. The check does not mutate the input extraction.
10. `VerificationService.verify()` reports the finding and routes the verdict to `review_required`.
11. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- `uv run pytest tests/test_verification_invoice_number.py tests/test_verification_models.py tests/test_documentation.py`
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`
- `uv run pytest --cov=veridoc`
- `uv lock --check`, `uv run pip-audit`, `uv build --clear`,
  `uv run twine check dist/*`, `uv run python scripts/check_distribution.py`,
  and the isolated wheel/sdist smoke tests.
- End to end: run `VerificationService` on valid and placeholder invoice numbers; push and verify GitHub Actions CI is green.

### Exclusions

- Vendor-specific proprietary regex pattern enforcement.
- Domestic statutory invoice clearance checksum schemes (e.g. Mexican CFDI UUIDs).
- Cross-vendor uniqueness constraints.

### Micro-task breakdown

1. Add Phase 39 specification in `docs/roadmap.md`.
2. Record ADR 0045 in `docs/decisions/0045-invoice-number-format-verification.md`.
3. Register ADR 0045 in the decisions index.
4. Add `invalid_invoice_number` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance test for `invalid_invoice_number` in `tests/test_verification_models.py`.
6. Implement `check_invoice_number_format` in `src/veridoc/verification/invoice_number.py`.
7. Add unit tests covering all paths and input immutability in `tests/test_verification_invoice_number.py`.
8. Register `test_verification_invoice_number` in `docs/testing.md`.
9. Integrate `check_invoice_number_format` into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
10. Add `VerificationService` integration and verdict tests in `tests/test_verification_invoice_number.py`.
11. Update documentation (`README.md`, `CHANGELOG.md`, `docs/architecture.md`, `AGENTS.md`).
12. Mark Phase 39 complete in `docs/roadmap.md` approval rule.
13. Record Phase 39 completion snapshot in `docs/release-evidence.md`.
14. Record Phase 39 progress in `docs/PROGRESS.md`.
15. Push micro-commits, open draft PR, monitor and verify remote CI.

## Phase 40: line-item derived unit price arithmetic verification

Phase 40 adds deterministic verification of derived line-item pricing (ADR 0046).
In commercial invoices, OCR and vision extractors often extract `total_price` and
`quantity` while `unit_price` is omitted on the document (or missed by the OCR model),
or extract all three fields where `unit_price` was derived or rounded on the document.
Phase 34 completed the derivation of omitted `total_price` from `quantity * unit_price`
for subtotal verification. Phase 40 closes the dual path: when `total_price` and `quantity`
are present (`quantity > 0`) but `unit_price` is omitted, the implied unit price is
`total_price / quantity`; when `unit_price` is also present alongside `quantity` and
`total_price`, any fractional discrepancy between `quantity * unit_price` and `total_price`
is evaluated against rounding tolerances. Phase 40 formalizes and strengthens line-item
price consistency, ensuring that when unit price is omitted, downstream reconciliation and
historical unit price outlier analysis (e.g., `check_line_item_statistics`) can reliably evaluate
unit economics, and flagging any unphysical zero/negative quantity divisions before arithmetic evaluation.

### Objective

Extend deterministic line-item arithmetic in `veridoc.verification.arithmetic` so that:
1. When a line item provides `total_price` and `quantity` (`quantity > 0`) but omits `unit_price`,
   no false arithmetic errors are raised, and the derived unit price is accessible for verification.
2. In `check_line_item_amounts`, line items with present `quantity`, `unit_price`, and `total_price`
   continue strict tolerance-bounded verification.
3. In `check_line_item_occurrence` and `check_line_item_statistics` (historical analysis), line items
   with omitted `unit_price` but valid `quantity > 0` and `total_price` utilize the derived unit price
   `total_price / quantity` for historical unit price outlier comparisons, rather than silently skipping
   unit price outlier detection.
4. If `quantity == 0` when deriving unit price, no division by zero occurs (already flagged by Phase 25).
5. All local CI-parity checks and remote CI workflow runs pass 100%.

### Scope

- Helper `derive_unit_price(quantity: Decimal, total_price: Decimal) -> Decimal` with bounded decimal division (rounding to 4 decimal places).
- Verification and historical statistics integration in `src/veridoc/verification/line_items.py` to evaluate derived unit prices for lines with omitted `unit_price`.
- Unit tests covering derived unit price calculation, precision, zero quantity handling, and historical price outlier detection with derived unit prices.
- ADR 0046 in `docs/decisions/0046-line-item-derived-unit-price-verification.md` and registered in `docs/decisions/README.md`.
- Documentation (`docs/ROADMAP.md`, `docs/PROGRESS.md`, `docs/testing.md`, `docs/architecture.md`, `README.md`, `CHANGELOG.md`, `AGENTS.md`).

### Acceptance criteria

1. `derive_unit_price` safely calculates `total_price / quantity` rounded to 4 decimal places when `quantity > 0`.
2. When `quantity <= 0`, `derive_unit_price` returns `None` without raising `DivisionByZero` or `InvalidOperation`.
3. Invoices with line items having omitted `unit_price` but valid `total_price` and `quantity > 0` participate in historical line-item unit price outlier detection (`historical_line_item_price_outlier`).
4. If a derived unit price deviates significantly from historical mean (z-score >= 3.0), `historical_line_item_price_outlier` is emitted with details indicating derived unit price.
5. Invoices with already present `unit_price` continue using the explicit `unit_price` without behavior change.
6. Input extractions and historical records remain immutable.
7. `VerificationService.verify()` and the complete processing pipeline run cleanly with 100% green tests.
8. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- `uv run pytest tests/test_verification_arithmetic.py tests/test_verification_line_items.py tests/test_documentation.py`
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`
- `uv run pytest --cov=veridoc`
- `uv lock --check`, `uv run pip-audit`, `uv build --clear`, `uv run twine check dist/*`, `uv run python scripts/check_distribution.py`, and isolated smoke tests.
- Push phase branch and verify GitHub Actions CI is green.

### Exclusions

- Modifying the immutable `InvoiceLineItem` schema or mutating extracted data.
- Enforcing mandatory `unit_price` on all line items (summary lines remain valid under Phase 34).
- External currency conversion or catalog lookups.

### Micro-task breakdown

1. Add Phase 40 specification in `docs/ROADMAP.md`.
2. Record ADR 0046 in `docs/decisions/0046-line-item-derived-unit-price-verification.md`.
3. Register ADR 0046 in `docs/decisions/README.md`.
4. Implement `derive_unit_price` in `src/veridoc/verification/arithmetic.py`.
5. Add unit tests for `derive_unit_price` in `tests/test_verification_arithmetic.py`.
6. Integrate derived unit price into `check_line_item_statistics` in `src/veridoc/verification/line_items.py`.
7. Add tests for derived unit price historical outlier detection in `tests/test_verification_line_items.py`.
8. Update `docs/testing.md` and documentation files.
9. Record Phase 40 completion snapshot in `docs/release-evidence.md`.
10. Update `docs/PROGRESS.md`.
11. Push micro-commits, open draft PR, monitor and verify remote CI.

## Phase 41: cross-field vendor country and bank account consistency verification

Phase 41 adds deterministic cross-field geographic consistency verification between
the extracted vendor VAT tax identifier prefix and the vendor bank account IBAN
country code (ADR 0047). In accounts payable fraud and invoice redirection attacks,
adversaries or compromised suppliers often present legitimate-looking local invoices
with a genuine domestic VAT registration number (e.g. German `DE` or French `FR`)
while redirecting payment funds to an offshore bank account in an unrelated country
(e.g. Cyprus `CY` or Malta `MT`). While Phase 35 verifies that the IBAN has a valid
checksum and Phase 36 verifies that the VAT number has a valid structure, neither check
cross-references the geographic identities embedded within those fields on the document.
Phase 41 closes this gap deterministically without external network lookups: when both
`vendor_tax_id` (with a recognized 2-letter country prefix) and `vendor_bank_account`
(with a recognized 2-letter IBAN country prefix) are present on the invoice, the two
country prefixes must match (with standard cross-border exceptions such as `GB` and `XI`
for Northern Ireland, or `EL` and `GR` for Greece). When a geographic divergence is detected,
a `high`-severity `tax_id_bank_country_mismatch` finding is emitted, routing the invoice
to human review (`review_required`).

### Objective

Establish deterministic cross-field geographic verification between `vendor_tax_id` and
`vendor_bank_account`:
1. When both fields are present and carry recognized country prefixes, compare their
   canonical ISO country codes.
2. If the country codes diverge (e.g. `DE` VAT with `CY` IBAN), emit one `high`-severity
   `tax_id_bank_country_mismatch` finding with structured details (`tax_country`, `bank_country`,
   `vendor_tax_id`, `vendor_bank_account`).
3. Allow recognized equivalence mappings: `EL` (VAT prefix for Greece) matches `GR` (IBAN prefix
   for Greece), and `XI` (Northern Ireland VAT) matches `GB` (UK IBAN).
4. When either field is absent, blank, or does not carry a recognized country prefix (e.g. domestic
   account or non-prefixed tax ID), produce no finding (handled independently by Phase 35/36).
5. Input extractions remain strictly immutable.
6. `VerificationService.verify()` routes the finding to `review_required`.
7. All local CI-parity checks and remote CI workflow runs pass 100%.

### Scope

- `tax_id_bank_country_mismatch` added to `FindingType` in `veridoc.verification.models`.
- Pure rule `check_tax_id_bank_country_consistency(invoice: InvoiceExtraction)` in
  `src/veridoc/verification/country_consistency.py`.
- Recognized country equivalence mappings (`EL` <-> `GR`, `XI` <-> `GB`).
- Structured details: `tax_country`, `bank_country`, `vendor_tax_id`, `vendor_bank_account`.
- Integration into `VerificationService.verify()` immediately following `check_tax_id_format`.
- ADR 0047 in `docs/decisions/0047-cross-field-tax-id-bank-country-consistency.md` and registered in `docs/decisions/README.md`.
- Documentation (`docs/ROADMAP.md`, `docs/PROGRESS.md`, `docs/testing.md`, `docs/architecture.md`, `README.md`, `CHANGELOG.md`, `AGENTS.md`).

### Acceptance criteria

1. `tax_id_bank_country_mismatch` is accepted by `VerificationFinding`.
2. Invoices where the VAT country prefix and IBAN country prefix match (e.g. `DE` / `DE`, `FR` / `FR`, `GB` / `GB`) produce no finding.
3. Invoices with equivalent cross-border mappings (`EL` VAT with `GR` IBAN, `XI` VAT with `GB` IBAN) produce no finding.
4. Invoices where the VAT country prefix and IBAN country prefix diverge (e.g. `FR` VAT with `CY` IBAN) produce one `high`-severity finding with `tax_country="FR"` and `bank_country="CY"`.
5. Invoices where either `vendor_tax_id` or `vendor_bank_account` is absent, blank, or has an unrecognized prefix produce no finding.
6. The check does not mutate the input extraction.
7. `VerificationService.verify()` reports the finding and routes the verdict to `review_required`.
8. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- `uv run pytest tests/test_verification_country_consistency.py tests/test_verification_models.py tests/test_documentation.py`
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`
- `uv run pytest --cov=veridoc`
- `uv lock --check`, `uv run pip-audit`, `uv build --clear`, `uv run twine check dist/*`, `uv run python scripts/check_distribution.py`, and isolated smoke tests.
- Push phase branch and verify GitHub Actions CI is green.

### Exclusions

- Validating multi-currency foreign exchange bank accounts where supplier policy explicitly permits foreign banks.
- Querying external registries or banking routing directories.
- Evaluating non-European domestic accounts without ISO country codes.

### Micro-task breakdown

1. Add Phase 41 specification in `docs/ROADMAP.md`.
2. Record ADR 0047 in `docs/decisions/0047-cross-field-tax-id-bank-country-consistency.md`.
3. Register ADR 0047 in `docs/decisions/README.md`.
4. Add `tax_id_bank_country_mismatch` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance test for `tax_id_bank_country_mismatch` in `tests/test_verification_models.py`.
6. Implement `check_tax_id_bank_country_consistency` in `src/veridoc/verification/country_consistency.py`.
7. Add unit tests covering matching, divergence, equivalence, absent fields, and immutability in `tests/test_verification_country_consistency.py`.
8. Register `test_verification_country_consistency` in `docs/testing.md`.
9. Integrate `check_tax_id_bank_country_consistency` into `VerificationService.verify()`.
10. Add `VerificationService` integration and verdict tests in `tests/test_verification_country_consistency.py`.
11. Update documentation (`README.md`, `CHANGELOG.md`, `docs/architecture.md`, `AGENTS.md`).
12. Mark Phase 41 complete in `docs/roadmap.md` approval rule and phase table.
13. Record Phase 41 completion snapshot in `docs/release-evidence.md`.
14. Record Phase 41 progress in `docs/PROGRESS.md`.
15. Push micro-commits, open draft PR, monitor and verify remote CI.

## Phase 42: purchase order number format and placeholder verification

Phase 42 adds deterministic verification of purchase order number syntax, length bounds, and placeholder/label detection (ADR 0048).

### Objective

In accounts payable and ERP systems, `purchase_order_number` references an authorizing commercial purchase contract. When present on an invoice, it serves as the key for two-way and three-way purchase order matching and provides an anchor that exempts genuine contracts from stale-invoice flags.

Vision and OCR extraction models frequently capture generic placeholder tokens (e.g. `N/A`, `NONE`, `NULL`, `TBD`, `PENDING`, `NO PO`), generic column headers/labels (e.g. `PO`, `PO #`, `PO NO`, `PURCHASE ORDER`), control characters or newlines, pure punctuation (e.g. `-`, `---`, `...`), or runaway multi-line text paragraphs (> 64 characters) when a purchase order number is omitted or misaligned on the document.

Phase 42 implements deterministic verification of extracted `purchase_order_number` values:
1. When `purchase_order_number` is present and matches a placeholder token, generic label, control character/newline sequence, punctuation-only string, or exceeds 64 characters, emit one `medium`-severity `invalid_purchase_order_number` finding with structured details (`field`, `purchase_order_number`, `reason`).
2. When `purchase_order_number` is absent (`None`), emit zero findings (non-PO invoices are valid commercial documents and are handled by downstream PO matching policies).
3. Provide `is_valid_purchase_order_number(raw_value)` helper to prevent placeholder strings from acting as false PO anchors in downstream rules.
4. Integrate into `VerificationService.verify()`, evaluating `check_purchase_order_number_format(invoice)` alongside invoice number checks.

### Scope

- Architecture Decision Record 0048.
- Add `invalid_purchase_order_number` to `FindingType` union in `src/veridoc/verification/models.py`.
- Pure rule `check_purchase_order_number_format(invoice, max_length=64)` and helper `is_valid_purchase_order_number(raw_value)` in `src/veridoc/verification/purchase_order_number.py`.
- Unit tests in `tests/test_verification_purchase_order_number.py`.
- Integration into `VerificationService.verify()`.
- Documentation and release evidence updates.

### Acceptance criteria

1. `invalid_purchase_order_number` is a recognized `FindingType` literal union member.
2. When `purchase_order_number` is `None`, zero findings are emitted.
3. When `purchase_order_number` contains control characters or line breaks, emits `invalid_purchase_order_number` with `reason="control_characters"`.
4. When `purchase_order_number` contains only whitespace or punctuation, emits `invalid_purchase_order_number` with `reason="blank_or_punctuation"`.
5. When `purchase_order_number` exceeds 64 characters, emits `invalid_purchase_order_number` with `reason="excessive_length"`.
6. When `purchase_order_number` matches a placeholder token (case- and whitespace-insensitive), emits `invalid_purchase_order_number` with `reason="placeholder"`.
7. When `purchase_order_number` matches a generic label token (case- and whitespace-insensitive), emits `invalid_purchase_order_number` with `reason="generic_label"`.
8. Valid purchase order numbers (e.g. `PO-12345`, `PO/2026/099`, `4500012345`, `ENG-PO-882`) emit zero findings.
9. Input invoice extractions remain strictly immutable.
10. `VerificationService.verify()` runs the check and routes invoices with invalid PO numbers to `review_required`.
11. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Unit tests covering every placeholder token, generic label, control character, punctuation string, length boundary (64 vs 65 characters), and custom `max_length`.
- Immutability tests asserting extractions are not mutated.
- Integration tests in `tests/test_verification_purchase_order_number.py` verifying `VerificationService` verdict routing.
- Full local CI-parity suite: `ruff check`, `ruff format --check`, `mypy`, `pytest --cov=veridoc` (>= 90% floor), `twine check`, `check_distribution.py`, and isolated smoke tests.
- Remote GitHub Actions CI green across all jobs.

### Exclusions

- Enforcing mandatory purchase orders on all invoices (non-PO invoices are valid in standard business operations).
- Modifying repository persistence schemas (database columns already store valid strings).
- External procurement system API queries.

### Micro-task breakdown

1. Add Phase 42 specification in `docs/roadmap.md`.
2. Record ADR 0048 in `docs/decisions/0048-purchase-order-number-format-verification.md`.
3. Register ADR 0048 in `docs/decisions/README.md`.
4. Add `invalid_purchase_order_number` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance test for `invalid_purchase_order_number` in `tests/test_verification_models.py`.
6. Implement `check_purchase_order_number_format` and helper in `src/veridoc/verification/purchase_order_number.py`.
7. Add unit tests covering placeholder, label, control character, punctuation, and length paths in `tests/test_verification_purchase_order_number.py`.
8. Register `test_verification_purchase_order_number` in `docs/testing.md`.
9. Integrate `check_purchase_order_number_format` into `VerificationService.verify()`.
10. Add `VerificationService` integration and verdict tests in `tests/test_verification_purchase_order_number.py`.
11. Update documentation (`README.md`, `CHANGELOG.md`, `docs/architecture.md`, `AGENTS.md`).
12. Mark Phase 42 complete in `docs/roadmap.md` approval rule and phase table.
13. Record Phase 42 completion snapshot in `docs/release-evidence.md`.
14. Record Phase 42 progress in `docs/PROGRESS.md`.
15. Push micro-commits, open draft PR, monitor and verify remote CI.

## Phase 43: OCR and extraction confidence threshold verification

Phase 43 adds deterministic verification of upstream `ocr_confidence` and `extraction_confidence` scores against configurable minimum confidence thresholds (ADR 0049).

### Objective

`InvoiceExtraction` carries two percentage confidence scores (`ocr_confidence` and `extraction_confidence`, bounded `[0, 100]`). Previously, `VerificationService` never inspected these confidence scores: a severely degraded scan (e.g., `ocr_confidence = 32.0`) or low-confidence structured extraction (`extraction_confidence = 40.0`) could receive an unearned `clear` verdict whenever extracted fields happened to satisfy arithmetic and format checks.

Phase 43 implements deterministic confidence threshold verification:
1. When `ocr_confidence` is present and strictly below `min_ocr_confidence` (default `70.0`), emit one `medium`-severity `low_ocr_confidence` finding with structured details (`field`, `confidence`, `threshold`).
2. When `extraction_confidence` is present and strictly below `min_extraction_confidence` (default `70.0`), emit one `medium`-severity `low_extraction_confidence` finding with structured details (`field`, `confidence`, `threshold`).
3. When either confidence field is `None` or greater than or equal to its threshold, emit zero findings for that field.
4. Integrate `check_confidence_thresholds(invoice)` into `VerificationService.verify()`, routing low-confidence invoices to `review_required`.

### Scope

- Architecture Decision Record 0049.
- Add `low_ocr_confidence` and `low_extraction_confidence` to `FindingType` union in `src/veridoc/verification/models.py`.
- Constants `DEFAULT_MIN_OCR_CONFIDENCE = 70.0` and `DEFAULT_MIN_EXTRACTION_CONFIDENCE = 70.0` and pure rule `check_confidence_thresholds(invoice, min_ocr_confidence=70.0, min_extraction_confidence=70.0)` in `src/veridoc/verification/confidence.py`.
- Unit and integration tests in `tests/test_verification_confidence.py`.
- Integration into `VerificationService.verify()`.
- Documentation and release evidence updates.

### Acceptance criteria

1. `low_ocr_confidence` and `low_extraction_confidence` are recognized `FindingType` literal union members.
2. When `ocr_confidence` and `extraction_confidence` are both `None`, zero findings are emitted.
3. When `ocr_confidence` and `extraction_confidence` meet or exceed `70.0` (including exact boundary `70.0` and `100.0`), zero findings are emitted.
4. When `ocr_confidence < 70.0` (including `0.0` and `69.99`), emits `low_ocr_confidence` with `severity="medium"` and structured details.
5. When `extraction_confidence < 70.0` (including `0.0` and `69.99`), emits `low_extraction_confidence` with `severity="medium"` and structured details.
6. When both scores are below threshold, emits both findings in deterministic order (`low_ocr_confidence` before `low_extraction_confidence`).
7. Custom threshold parameters (`min_ocr_confidence`, `min_extraction_confidence`) are respected, and invalid non-finite or out-of-bounds values are handled safely.
8. Input invoice extractions remain strictly immutable.
9. `VerificationService.verify()` runs the check and routes invoices with low confidence to `review_required`.
10. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_confidence.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Modifying `InvoiceExtraction` schema or extraction provider prompts.
- Modifying OCR engine confidence calculation or persistence schemas.
- Automatically rejecting low-confidence documents at ingestion (they must route to human review).

### Micro-task breakdown

1. Add Phase 43 specification to `docs/roadmap.md`.
2. Record ADR 0049 in `docs/decisions/0049-ocr-and-extraction-confidence-verification.md`.
3. Register ADR 0049 in `docs/decisions/README.md`.
4. Add `low_ocr_confidence` and `low_extraction_confidence` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance tests in `tests/test_verification_models.py`.
6. Implement `DEFAULT_MIN_OCR_CONFIDENCE`, `DEFAULT_MIN_EXTRACTION_CONFIDENCE`, and `check_confidence_thresholds` in `src/veridoc/verification/confidence.py`.
7. Add unit tests covering all threshold, boundary, both-low, custom-threshold, and immutability paths in `tests/test_verification_confidence.py`.
8. Register `test_verification_confidence` in `docs/testing.md`.
9. Integrate `check_confidence_thresholds` into `VerificationService.verify()`.
10. Add `VerificationService` integration and verdict tests in `tests/test_verification_confidence.py`.
11. Update documentation (`README.md`, `CHANGELOG.md`, `docs/architecture.md`, `AGENTS.md`).
12. Mark Phase 43 complete in `docs/roadmap.md` approval rule and phase table.
13. Record Phase 43 completion snapshot in `docs/release-evidence.md`.
14. Record Phase 43 progress in `docs/PROGRESS.md`.
15. Push micro-commits, verify remote CI is 100% green.

## Phase 44: extraction evidence grounding verification

Phase 44 adds deterministic verification of field-level and line-item-level `EvidenceReference` provenance when upstream extraction operates in evidence-grounded mode (ADR 0050).

### Objective

`InvoiceExtraction` carries `evidence: dict[str, list[EvidenceReference]]` and per-line `InvoiceLineItem.evidence: list[EvidenceReference]`. Previously, `VerificationService` never inspected provenance references: when a grounding-capable extractor provided evidence for some fields while leaving populated critical header fields (`invoice_number`, `invoice_date`, `currency`, `total`) or line items ungrounded, the ungrounded values could still clear verification silently.

Phase 44 implements deterministic evidence grounding verification:
1. When an extraction carries no evidence anywhere (`not invoice.evidence` and all line items have empty `evidence`), emit zero findings (evidence-free synthetic fixture or non-grounding adapter passthrough).
2. When any evidence is present on the extraction, emit one `medium`-severity `ungrounded_extracted_field` finding for each populated critical header field (`invoice_number`, `invoice_date`, `currency`, `total`) lacking a valid `EvidenceReference` (`page_number >= 1` and non-blank `text_span` when `text_span` is provided).
3. In evidence-grounded mode, emit one `medium`-severity `ungrounded_extracted_field` finding for each line item in `invoice.line_items` lacking a valid `EvidenceReference`.
4. Integrate `check_evidence_grounding(invoice)` into `VerificationService.verify()`, routing partially grounded extractions to `review_required`.

### Scope

- Architecture Decision Record 0050.
- Add `ungrounded_extracted_field` to `FindingType` union in `src/veridoc/verification/models.py`.
- Constant `REQUIRED_GROUNDED_HEADER_FIELDS` and pure rule `check_evidence_grounding(invoice)` in `src/veridoc/verification/evidence_grounding.py`.
- Unit and integration tests in `tests/test_verification_evidence_grounding.py`.
- Integration into `VerificationService.verify()`.
- Documentation and release evidence updates.

### Acceptance criteria

1. `ungrounded_extracted_field` is a recognized `FindingType` literal union member.
2. When `invoice.evidence` is empty and all `line_items` have empty `evidence`, zero findings are emitted.
3. When all populated critical header fields (`invoice_number`, `invoice_date`, `currency`, `total`) and all line items carry valid `EvidenceReference` entries, zero findings are emitted.
4. When evidence is present on the extraction, each populated critical header field lacking valid evidence emits one `ungrounded_extracted_field` finding (`severity="medium"`, `comparison_source="invoice_fields"`) in fixed field order.
5. Absent (`None`) optional header fields do not require evidence even in grounded mode.
6. When evidence is present on the extraction, each line item lacking valid evidence emits one `ungrounded_extracted_field` finding (`severity="medium"`, `comparison_source="invoice_line_items"`, `line_item_index` in `details`) in line-item order.
7. An `EvidenceReference` with a whitespace-only `text_span` (when `text_span is not None`) does not satisfy grounding.
8. Input invoice extractions remain strictly immutable.
9. `VerificationService.verify()` runs the check and routes partially grounded invoices to `review_required`.
10. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_evidence_grounding.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Requiring evidence when an upstream adapter emits no evidence map at all.
- Verifying OCR substring exactness against raw page text (handled by evaluation metrics).
- Modifying `InvoiceExtraction` or `EvidenceReference` schemas.

### Micro-task breakdown

1. Add Phase 44 specification to `docs/roadmap.md`.
2. Record ADR 0050 in `docs/decisions/0050-extraction-evidence-grounding-verification.md`.
3. Register ADR 0050 in `docs/decisions/README.md`.
4. Add `ungrounded_extracted_field` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance test in `tests/test_verification_models.py`.
6. Implement `REQUIRED_GROUNDED_HEADER_FIELDS` and `check_evidence_grounding` in `src/veridoc/verification/evidence_grounding.py`.
7. Add unit tests covering all grounding, partial-grounding, whitespace `text_span`, line-item, and immutability paths in `tests/test_verification_evidence_grounding.py`.
8. Register `test_verification_evidence_grounding` in `docs/testing.md`.
9. Integrate `check_evidence_grounding` into `VerificationService.verify()`.
10. Add `VerificationService` integration and verdict tests in `tests/test_verification_evidence_grounding.py`.
11. Update documentation (`README.md`, `CHANGELOG.md`, `docs/architecture.md`, `AGENTS.md`).
12. Mark Phase 44 complete in `docs/roadmap.md` approval rule and phase table.
13. Record Phase 44 completion snapshot in `docs/release-evidence.md`.
14. Record Phase 44 progress in `docs/PROGRESS.md`.
15. Push micro-commits, verify remote CI is 100% green.

## Phase 45: vendor name and registry consistency verification

Phase 45 adds deterministic verification that an extracted `vendor_name` is consistent with the resolved `VendorEntity`'s registered `legal_name` and `aliases` when vendor entity resolution succeeds via tax ID, bank account, or canonical identifier (ADR 0051).

### Objective

In Veridoc's multi-attribute vendor entity resolution (`veridoc.vendors.resolution.resolve_vendor`), exact tax ID (`exact_tax`) and exact bank account (`exact_bank`) matches take precedence over name matching. Consequently, if an invoice carries a registered vendor's tax ID or bank account alongside an unrelated or spoofed `vendor_name` (e.g., `"Shell Consulting LLC"` instead of `"Acme Corporation Ltd"`), entity resolution still resolves to Acme Corporation Ltd and `check_vendor_registry` previously emitted zero findings.

Phase 45 implements deterministic vendor name consistency verification:
1. When `resolution` is unresolved, `vendor` is `None`, or `invoice.vendor_name` is absent/blank, emit zero findings.
2. When `invoice.vendor_name` matches `vendor.canonical_key`, any canonicalized alias in `vendor.aliases`, or achieves `calculate_token_similarity >= fuzzy_threshold` (default `0.85`) against `vendor.legal_name` or any alias, emit zero findings.
3. Otherwise, emit one `medium`-severity `vendor_name_mismatch` finding with `comparison_source="vendor_registry"` and structured details (`extracted_vendor_name`, `resolved_legal_name`, `vendor_id`, `best_similarity_score`).
4. Invoke `check_vendor_name(resolution, invoice, vendor)` inside `check_vendor_registry()`, routing mismatched invoices to `review_required`.

### Scope

- Architecture Decision Record 0051.
- Add `vendor_name_mismatch` to `FindingType` union in `src/veridoc/verification/models.py`.
- Pure rule `check_vendor_name(resolution, invoice, vendor, *, fuzzy_threshold=0.85)` in `src/veridoc/verification/vendor_rules.py`, called by `check_vendor_registry()`.
- Unit and integration tests in `tests/test_verification_vendor_rules.py` and `tests/test_verification_models.py`.
- Documentation and release evidence updates.

### Acceptance criteria

1. `vendor_name_mismatch` is a recognized `FindingType` literal union member.
2. When `resolution` is `None` or unresolved, `vendor` is `None`, or `invoice.vendor_name` is absent/blank, zero findings are emitted.
3. Exact `legal_name` matches (case-, punctuation-, and whitespace-insensitive) emit zero findings.
4. Registered `aliases` matches (canonical or fuzzy token similarity `>= 0.85`) emit zero findings.
5. Token-reordered or minor-typo `vendor_name` variants with similarity `>= 0.85` emit zero findings.
6. Materially divergent `vendor_name` values when resolved via `exact_tax`, `exact_bank`, or `vendor_identifier` emit one `vendor_name_mismatch` finding (`severity="medium"`, `comparison_source="vendor_registry"`) with structured details.
7. Input invoice extractions and vendor entities remain strictly immutable.
8. `check_vendor_registry()` and `VerificationService.verify()` surface `vendor_name_mismatch` and route violating invoices to `review_required`.
9. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_vendor_rules.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Altering `resolve_vendor` priority ordering or fuzzy matching thresholds in `veridoc.vendors.resolution`.
- Modifying `VendorEntity` or persistence schemas.

### Micro-task breakdown

1. Add Phase 45 specification to `docs/roadmap.md`.
2. Record ADR 0051 in `docs/decisions/0051-vendor-name-consistency-verification.md`.
3. Register ADR 0051 in `docs/decisions/README.md`.
4. Add `vendor_name_mismatch` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance test in `tests/test_verification_models.py`.
6. Implement `check_vendor_name` in `src/veridoc/verification/vendor_rules.py`.
7. Integrate `check_vendor_name` into `check_vendor_registry` in `src/veridoc/verification/vendor_rules.py`.
8. Add unit and `VerificationService` integration tests in `tests/test_verification_vendor_rules.py`.
9. Update documentation (`README.md`, `CHANGELOG.md`, `docs/architecture.md`, `AGENTS.md`).
10. Mark Phase 45 complete in `docs/roadmap.md` approval rule and phase table.
11. Record Phase 45 completion snapshot in `docs/release-evidence.md`.
12. Record Phase 45 progress in `docs/PROGRESS.md`.
13. Push micro-commits, verify remote CI is 100% green.

## Phase 46: historical currency consistency verification

Phase 46 adds deterministic verification that an invoice's extracted `currency` matches the vendor's established historical invoicing currency whenever at least `MINIMUM_HISTORY_SAMPLE_SIZE` (3) prior invoices share a single consistent currency (ADR 0052).

### Objective

Historical statistical checks (`check_historical_total`, `check_line_item_statistics`, `check_payment_terms`) filter vendor history by `historical_invoice.currency == invoice.currency`. Consequently, when an OCR symbol misread (`EUR` vs `USD`) or an unexpected billing-currency change occurs for a single-currency vendor, those checks find zero same-currency history and silently emit only `insufficient_history` (`info`), failing to flag the currency anomaly itself.

Phase 46 implements deterministic historical currency consistency verification:
1. When `invoice.currency` is `None`, or when fewer than `MINIMUM_HISTORY_SAMPLE_SIZE` (3) historical invoices carry a non-blank currency, or when historical invoices span multiple currencies, emit zero findings.
2. When at least 3 historical invoices share a single consistent currency and `invoice.currency` differs (case- and whitespace-normalized), emit one `medium`-severity `historical_currency_mismatch` finding with `comparison_source="vendor_history"`, `historical_sample_size`, `observed_value`, `expected_value`, and structured details (`field`, `observed_currency`, `expected_currency`).
3. Integrate `check_historical_currency(invoice, history)` into `VerificationService.verify()`, routing unexpected currency changes to `review_required`.

### Scope

- Architecture Decision Record 0052.
- Add `historical_currency_mismatch` to `FindingType` union in `src/veridoc/verification/models.py`.
- Pure rule `check_historical_currency(invoice, history)` in `src/veridoc/verification/field_history.py`.
- Integration into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
- Unit and integration tests in `tests/test_verification_field_history.py` and `tests/test_verification_models.py`.
- Documentation and release evidence updates.

### Acceptance criteria

1. `historical_currency_mismatch` is a recognized `FindingType` literal union member.
2. When `invoice.currency` is `None`, zero findings are emitted.
3. When fewer than 3 historical invoices have a non-blank currency, zero findings are emitted.
4. When historical invoices span multiple distinct currencies, zero findings are emitted.
5. When at least 3 historical invoices share one currency and `invoice.currency` matches (including case normalization), zero findings are emitted.
6. When at least 3 historical invoices share one currency and `invoice.currency` differs, emits one `historical_currency_mismatch` finding (`severity="medium"`, `comparison_source="vendor_history"`, `historical_sample_size`, and structured details).
7. Input invoice extractions and historical sequences remain strictly immutable.
8. `VerificationService.verify()` runs `check_historical_currency` and routes mismatched invoices to `review_required`.
9. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_field_history.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Multi-currency FX conversion or exchange-rate lookups.
- Emitting duplicate `insufficient_history` findings (already owned by `check_historical_total` and `check_payment_terms`).

### Micro-task breakdown

1. Add Phase 46 specification to `docs/roadmap.md`.
2. Record ADR 0052 in `docs/decisions/0052-historical-currency-consistency-verification.md`.
3. Register ADR 0052 in `docs/decisions/README.md`.
4. Add `historical_currency_mismatch` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance test in `tests/test_verification_models.py`.
6. Implement `check_historical_currency` in `src/veridoc/verification/field_history.py`.
7. Integrate `check_historical_currency` into `VerificationService.verify()`.
8. Add unit and `VerificationService` integration tests in `tests/test_verification_field_history.py`.
9. Update documentation (`README.md`, `CHANGELOG.md`, `docs/architecture.md`, `AGENTS.md`).
10. Mark Phase 46 complete in `docs/roadmap.md` approval rule and phase table.
11. Record Phase 46 completion snapshot in `docs/release-evidence.md`.
12. Record Phase 46 progress in `docs/PROGRESS.md`.
13. Push micro-commits, verify remote CI is 100% green.

## Phase 47: historical effective tax rate consistency verification

Phase 47 adds deterministic verification that an invoice's effective tax rate (`tax / subtotal`) aligns with the vendor's established same-currency historical effective tax rate whenever at least `MINIMUM_HISTORY_SAMPLE_SIZE` (3) prior invoices share a consistent rate (ADR 0053).

### Objective

Existing tax checks validate non-negativity (`tax >= 0`, Phase 26) and statutory upper bounds (`tax <= subtotal`, Phase 38). However, if a vendor consistently bills 20% VAT across prior invoices and an incoming invoice drops to 0% or jumps to 10% or 40% while still balancing `subtotal + tax == total`, neither header-amount checks nor historical-total checks catch the tax-rate shift.

Phase 47 implements deterministic historical effective tax rate verification:
1. When `invoice.currency`, `invoice.subtotal`, or `invoice.tax` is absent, or `subtotal <= 0`, or `tax < 0`, emit zero findings.
2. When fewer than `MINIMUM_HISTORY_SAMPLE_SIZE` (3) same-currency historical invoices have valid `subtotal > 0` and `tax >= 0`, or when historical rates vary beyond `TAX_RATE_TOLERANCE` (`0.005`), emit zero findings.
3. When historical rates are consistent within tolerance and `abs(observed_rate - expected_rate) > tolerance`, emit one `medium`-severity `historical_tax_rate_mismatch` finding with `comparison_source="vendor_history"`, `historical_sample_size`, formatted percentage `observed_value` / `expected_value`, and structured details (`field`, `currency`, `observed_tax_rate`, `expected_tax_rate`, `tolerance`).
4. Integrate `check_historical_tax_rate(invoice, history)` into `VerificationService.verify()`, routing unexpected tax-rate shifts to `review_required`.

### Scope

- Architecture Decision Record 0053.
- Add `historical_tax_rate_mismatch` to `FindingType` union in `src/veridoc/verification/models.py`.
- Constants `TAX_RATE_TOLERANCE`, `TAX_RATE_PRECISION`, and pure rule `check_historical_tax_rate(invoice, history, *, tolerance=TAX_RATE_TOLERANCE)` in `src/veridoc/verification/field_history.py`.
- Integration into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
- Unit and integration tests in `tests/test_verification_field_history.py` and `tests/test_verification_models.py`.
- Documentation and release evidence updates.

### Acceptance criteria

1. `historical_tax_rate_mismatch` is a recognized `FindingType` literal union member.
2. Absent `currency`, `subtotal`, `tax`, or `subtotal <= 0` / `tax < 0` emits `[]`.
3. Fewer than 3 same-currency historical tax-rate observations emit `[]`.
4. Mixed-rate history (range `> tolerance`) emits `[]`.
5. Consistent rate within `tolerance` (default `0.005`) emits `[]`.
6. Divergent rate beyond `tolerance` emits one `historical_tax_rate_mismatch` finding (`severity="medium"`, `comparison_source="vendor_history"`, `historical_sample_size`, and structured details).
7. Negative `tolerance` raises `ValueError`.
8. Input `InvoiceExtraction` and `history` remain strictly immutable.
9. `VerificationService.verify()` routes tax-rate mismatches to `review_required`.
10. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_field_history.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Per-line-item tax code lookup or jurisdiction tax-table inference.
- Emitting duplicate `insufficient_history` findings.

### Micro-task breakdown

1. Add Phase 47 specification to `docs/roadmap.md`.
2. Record ADR 0053 in `docs/decisions/0053-historical-tax-rate-consistency-verification.md`.
3. Register ADR 0053 in `docs/decisions/README.md`.
4. Add `historical_tax_rate_mismatch` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance test in `tests/test_verification_models.py`.
6. Implement `check_historical_tax_rate` in `src/veridoc/verification/field_history.py`.
7. Integrate `check_historical_tax_rate` into `VerificationService.verify()`.
8. Add unit and `VerificationService` integration tests in `tests/test_verification_field_history.py`.
9. Update documentation (`README.md`, `CHANGELOG.md`, `docs/architecture.md`, `AGENTS.md`).
10. Mark Phase 47 complete in `docs/roadmap.md` approval rule and phase table.
11. Record Phase 47 completion snapshot in `docs/release-evidence.md`.
12. Record Phase 47 progress in `docs/PROGRESS.md`.
13. Push micro-commits, verify remote CI is 100% green.

## Phase 48: potential duplicate invoice detection

Phase 48 adds deterministic detection of potential duplicate invoices submitted by the same vendor with the same `invoice_date`, `currency`, and positive `total` under a different (or absent) `invoice_number` (ADR 0054).

### Objective

`check_duplicate_invoice_number` detects duplicate billing only when the canonicalized `invoice_number` matches a prior invoice for the same vendor. If an invoice is resubmitted with an altered invoice number (e.g., `INV-1001-A`, a newly generated number, or an OCR digit confusion such as `INV-1001` vs `INV-1007`) on the same date for the exact same currency and positive total, neither `check_duplicate_invoice_number` nor statistical total checks catch the collision.

Phase 48 implements deterministic potential duplicate invoice detection:
1. When `vendor_key`, `invoice_date`, `currency`, or `total` is absent, or `total <= 0`, emit zero findings.
2. When a prior historical invoice for the same vendor shares the exact same `invoice_date`, normalized `currency`, and `total` — and does **not** share the same canonical `invoice_number` (which is already owned by `duplicate_invoice_number`) — emit one `medium`-severity `potential_duplicate_invoice` finding with `comparison_source="invoice_register"` and structured details (`vendor_key`, `invoice_date`, `currency`, `total`, `observed_invoice_number`, `existing_invoice_number`).
3. Integrate `check_potential_duplicate_invoice(invoice, history)` into `VerificationService.verify()`, routing potential duplicate invoices to `review_required`.

### Scope

- Architecture Decision Record 0054.
- Add `potential_duplicate_invoice` to `FindingType` union in `src/veridoc/verification/models.py`.
- Helper and pure rule `check_potential_duplicate_invoice(invoice, history)` in `src/veridoc/verification/repository_checks.py`.
- Integration into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
- Unit, edge-case, immutability, and `VerificationService` integration tests in `tests/test_verification_repository_checks.py` and `tests/test_verification_models.py`.
- Documentation, roadmap status, progress record, and release evidence updates.

### Acceptance criteria

1. `potential_duplicate_invoice` is a recognized `FindingType` literal union member.
2. Absent `vendor_key`, `invoice_date`, `currency`, or `total`, or non-positive `total <= 0`, emits `[]`.
3. Exact canonical `invoice_number` matches are skipped by `check_potential_duplicate_invoice` so they are not double-flagged alongside `duplicate_invoice_number`.
4. Historical invoices differing in `invoice_date`, `currency`, or `total` emit `[]`.
5. Matching `vendor_key`, `invoice_date`, normalized `currency`, and positive `total` under a different (or absent) `invoice_number` emits one `potential_duplicate_invoice` finding (`severity="medium"`, `comparison_source="invoice_register"`, and structured details).
6. Input `InvoiceExtraction` and `history` remain strictly immutable.
7. `VerificationService.verify()` runs `check_potential_duplicate_invoice` and routes potential duplicates to `review_required`.
8. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_repository_checks.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch, open Draft PR, and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Multi-day fuzzy date windows or amount tolerances (exact date + exact currency + exact positive total only, to avoid false positives on recurring billing).
- Cross-vendor duplicate matching or line-item fuzzy similarity.

### Micro-task breakdown

1. Add Phase 48 specification to `docs/roadmap.md`.
2. Record ADR 0054 in `docs/decisions/0054-potential-duplicate-invoice-detection.md`.
3. Register ADR 0054 in `docs/decisions/README.md`.
4. Add `potential_duplicate_invoice` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance test in `tests/test_verification_models.py`.
6. Add matching helper in `src/veridoc/verification/repository_checks.py`.
7. Implement `check_potential_duplicate_invoice` in `src/veridoc/verification/repository_checks.py`.
8. Add unit tests for happy path, exact-duplicate exclusion, missing/non-positive passthrough, distinct fields, and immutability in `tests/test_verification_repository_checks.py`.
9. Integrate `check_potential_duplicate_invoice` into `VerificationService.verify()`.
10. Add `VerificationService` and verdict integration tests in `tests/test_verification_repository_checks.py`.
11. Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`).
12. Mark Phase 48 complete in `docs/roadmap.md` status table and approval rule.
13. Record Phase 48 completion snapshot in `docs/release-evidence.md`.
14. Record Phase 48 progress and Decision Log in `docs/PROGRESS.md`.
15. Push micro-commits, open Draft PR, and verify remote CI is 100% green.

## Phase 49: cumulative purchase-order line-item quantity ceiling verification

Phase 49 extends `check_purchase_order_ceiling` in `veridoc.verification.purchase_orders` so split invoices against a single purchase order cannot cumulatively over-bill any individual line item's authorized quantity while remaining under the overall purchase-order total (ADR 0055).

### Objective

Phase 16 (ADR 0026) converted purchase-order matching into one-sided authorization ceilings and added a cumulative PO total ceiling (`check_purchase_order_ceiling`). However, when a purchase order authorizes multiple line items, a supplier can split-bill a single line item above its authorized quantity across multiple invoices while staying below the overall PO total and below the single-invoice line-item quantity limit on each individual invoice.

Phase 49 implements deterministic cumulative purchase-order line-item quantity ceiling verification:
1. Aggregate authorized quantities per canonical `line_item_key` across the referenced purchase order's line items, conservatively excluding any key where a PO line omits `quantity`.
2. Aggregate current-invoice quantities and prior matching-PO, currency-compatible historical invoice quantities per `line_item_key`.
3. For each line item key present on both the current invoice and at least one prior matching-PO invoice, when `prior_quantity + current_quantity > authorized_quantity`, emit one `high`-severity `purchase_order_mismatch` finding with `comparison_source="purchase_order"` and structured details (`field="purchase_order_billed_line_item_quantity"`, `line_item_key`, `prior_invoice_count`).
4. Run line-item quantity ceiling checks inside `check_purchase_order_ceiling` even when `purchase_order.total` or `invoice.total` is absent, while keeping the no-prior-invoices case owned exclusively by `check_purchase_order`.

### Scope

- Architecture Decision Record 0055.
- Pure helpers `_authorized_po_line_quantities`, `_prior_po_line_quantities`, and `_check_line_item_quantity_ceilings` in `src/veridoc/verification/purchase_orders.py`.
- Integration into `check_purchase_order_ceiling` in `src/veridoc/verification/purchase_orders.py` (automatically invoked by `VerificationService.verify()`).
- Unit, edge-case, multi-line PO, currency-filtering, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_purchase_orders.py`.
- Documentation, roadmap status, progress record, and release evidence updates.

### Acceptance criteria

1. Split invoices whose cumulative line-item quantity exceeds the PO's authorized quantity emit one `high`-severity `purchase_order_mismatch` finding per exceeded `line_item_key` with `field="purchase_order_billed_line_item_quantity"`, `line_item_key`, and `prior_invoice_count`, even when cumulative header totals remain within `purchase_order.total`.
2. Split invoices whose cumulative line-item quantity is at or below the authorized quantity emit `[]`.
3. Single-invoice over-billing with zero prior matching-PO invoices emits `[]` from `check_purchase_order_ceiling` (owned exclusively by `check_purchase_order`).
4. Multi-line POs with repeated `line_item_key` sum their authorized quantities; any key with an omitted (`None`) PO quantity is conservatively excluded.
5. Prior invoices for other POs or incompatible currencies are ignored; POs without a header `total` still enforce line-item quantity ceilings.
6. Input `InvoiceExtraction`, `PurchaseOrder`, and `history` remain strictly immutable.
7. `VerificationService.verify()` routes cumulative line-item quantity over-billing to `review_required`.
8. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_purchase_orders.py tests/test_verification_service.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch, open Draft PR, and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Per-line-item monetary amount ceilings (unit prices are already exact-matched in `check_purchase_order`, and header cumulative totals are already enforced).
- Goods-receipt (3-way match) tracking or cross-currency FX conversion.

### Micro-task breakdown

1. Add Phase 49 specification to `docs/roadmap.md`.
2. Record ADR 0055 in `docs/decisions/0055-cumulative-po-line-item-quantity-ceiling.md`.
3. Register ADR 0055 in `docs/decisions/README.md`.
4. Add `_authorized_po_line_quantities` helper in `src/veridoc/verification/purchase_orders.py`.
5. Add `_prior_po_line_quantities` helper in `src/veridoc/verification/purchase_orders.py`.
6. Add `_check_line_item_quantity_ceilings` helper in `src/veridoc/verification/purchase_orders.py`.
7. Wire `_check_line_item_quantity_ceilings` into `check_purchase_order_ceiling` in `src/veridoc/verification/purchase_orders.py`.
8. Add unit tests for split line-item over-billing under PO total, within-ceiling acceptance, and no-prior-invoice passthrough in `tests/test_verification_purchase_orders.py`.
9. Add unit tests for repeated PO keys, omitted PO quantity exclusion, currency/PO filtering, and immutability in `tests/test_verification_purchase_orders.py`.
10. Add SQLite `VerificationService` + verdict integration test in `tests/test_verification_purchase_orders.py`.
11. Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`).
12. Mark Phase 49 complete in `docs/roadmap.md` status table and approval rule.
13. Record Phase 49 completion snapshot in `docs/release-evidence.md`.
14. Record Phase 49 progress and Decision Log in `docs/PROGRESS.md`.
15. Push micro-commits, open Draft PR, and verify remote CI is 100% green.

## Phase 50: normalized purchase-order number matching

Phase 50 extends the Phase 16 canonical document-number normalization (NFKC, dash-folding, whitespace removal, casefold) to purchase-order numbers across `SQLiteInvoiceRepository.get_purchase_order` and cumulative PO ceiling aggregation in `veridoc.verification.purchase_orders` (ADR 0056).

### Objective

Phase 16 (ADR 0026) canonicalized `invoice_number` for duplicate detection so OCR and formatting variants (`INV-001` vs `inv – 001`) resolve to one identity while keeping stored numbers verbatim. However, purchase-order numbers still compare verbatim in two places:
1. `SQLiteInvoiceRepository.get_purchase_order` runs exact `WHERE vendor_key = ? AND purchase_order_number = ?`, so an OCR variant like `PO – 001` or `po-001` misses stored `PO-001` and triggers a false-positive `high`-severity `purchase_order_mismatch`.
2. `check_purchase_order_ceiling` and `_prior_po_line_quantities` compare `prior.purchase_order_number != invoice.purchase_order_number` verbatim, allowing split invoices using formatting variants (`PO-001` vs `po – 001`) to evade cumulative PO total and line-item quantity ceilings.

Phase 50 implements deterministic normalized purchase-order number matching:
1. Add `normalize_purchase_order_number` in `veridoc.verification.vendors` sharing the exact NFKC, dash-folding, whitespace-removal, and casefold canonicalizer with `normalize_invoice_number`.
2. Add a normalized fallback scan in `SQLiteInvoiceRepository.get_purchase_order` when exact lookup misses, preserving fast exact indexed lookups and keeping stored PO numbers verbatim with zero schema changes.
3. Compare canonical PO numbers in `check_purchase_order_ceiling` and `_prior_po_line_quantities` so split invoices with OCR/formatting PO variants aggregate accurately under cumulative PO total and line-item quantity ceilings.

### Scope

- Architecture Decision Record 0056.
- `normalize_purchase_order_number` helper in `src/veridoc/verification/vendors.py`.
- Normalized fallback lookup in `SQLiteInvoiceRepository.get_purchase_order` in `src/veridoc/persistence/sqlite.py`.
- Canonical PO-number matching in `check_purchase_order_ceiling` and `_prior_po_line_quantities` in `src/veridoc/verification/purchase_orders.py`.
- Unit, repository, and SQLite `VerificationService` integration tests in `tests/test_verification_vendors.py`, `tests/test_sqlite_repository.py`, and `tests/test_verification_purchase_orders.py`.
- Documentation, roadmap status, progress record, and release evidence updates.

### Acceptance criteria

1. `normalize_purchase_order_number` folds NFKC, Unicode dashes, whitespace, and case (`PO – 001`, `po-001`, `ＰＯ－００１` -> `po-001`), keeps structural differences distinct (`PO001` != `PO-001`), and returns `None` for `None` or whitespace-only inputs.
2. `SQLiteInvoiceRepository.get_purchase_order` resolves exact matches via the indexed fast path and resolves formatting/OCR variants via normalized fallback without modifying stored PO numbers.
3. `check_purchase_order_ceiling` aggregates prior invoices whose `purchase_order_number` matches canonically for both cumulative header totals and cumulative line-item quantities.
4. Structural differences (`PO001` vs `PO-001`) remain distinct in both repository lookup and ceiling aggregation.
5. `VerificationService.verify()` resolves OCR/formatting PO variants end to end against `SQLiteInvoiceRepository` without false-positive missing-PO findings and catches split over-billing across formatting variants.
6. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_vendors.py tests/test_sqlite_repository.py tests/test_verification_purchase_orders.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch, open Draft PR, and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Schema migrations or storing an extra `canonical_purchase_order_number` column (deferred unless vendor PO counts make per-vendor fallback scans measurable).
- Cross-vendor PO resolution or fuzzy edit-distance PO matching.

### Micro-task breakdown

1. Add Phase 50 specification to `docs/roadmap.md`.
2. Record ADR 0056 in `docs/decisions/0056-normalized-purchase-order-number-matching.md`.
3. Register ADR 0056 in `docs/decisions/README.md`.
4. Add `normalize_purchase_order_number` in `src/veridoc/verification/vendors.py`.
5. Add unit tests for `normalize_purchase_order_number` in `tests/test_verification_vendors.py`.
6. Add normalized PO lookup fallback in `SQLiteInvoiceRepository.get_purchase_order` in `src/veridoc/persistence/sqlite.py`.
7. Add repository tests for exact, variant, and distinct PO lookup in `tests/test_sqlite_repository.py`.
8. Use `normalize_purchase_order_number` in `check_purchase_order_ceiling` and `_prior_po_line_quantities` in `src/veridoc/verification/purchase_orders.py`.
9. Add ceiling aggregation and SQLite `VerificationService` integration tests for PO number variants in `tests/test_verification_purchase_orders.py`.
10. Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`).
11. Mark Phase 50 complete in `docs/roadmap.md` status table and approval rule.
12. Record Phase 50 completion snapshot in `docs/release-evidence.md`.
13. Record Phase 50 progress and Decision Log in `docs/PROGRESS.md`.
14. Push micro-commits, open Draft PR, and verify remote CI is 100% green.

## Phase 51: derived unit-price purchase-order reconciliation

Phase 51 extends `_check_line_items` in `veridoc.verification.purchase_orders` to fall back to `derive_unit_price(quantity, total_price)` (Phase 40, ADR 0046) when an invoice or purchase-order line item omits an explicit `unit_price`, closing the PO unit-price bypass gap (ADR 0057).

### Objective

`_check_line_items` currently compares `invoice_line_item.unit_price != purchase_order_line_item.unit_price` only when both explicit `unit_price` values are present. If an invoice omits the `unit_price` column (or OCR misses it) while supplying `quantity=2` and `total_price=150.00` against a PO authorizing `quantity=10` at `unit_price=50.00` (`total_price=500.00`), the 50% unit-price inflation bypasses `_check_line_items`, passes single-invoice quantity (`2 <= 10`), and passes PO total (`150 <= 500`), receiving an unearned `clear` verdict.

Phase 51 implements deterministic derived unit-price PO reconciliation:
1. Add `_effective_unit_price(unit_price, quantity, total_price)` in `veridoc.verification.purchase_orders` returning `(unit_price, False)` when explicit, or `(derive_unit_price(quantity, total_price), True)` when derivable (`quantity > 0` and `total_price is not None`), or `(None, False)` otherwise.
2. Apply `_effective_unit_price` symmetrically to both invoice line items and matched purchase-order line items inside `_check_line_items`.
3. When the effective unit prices differ, emit the existing `high`-severity `purchase_order_mismatch` (`details.field="line_item_unit_price"`), adding `details["derived_unit_price"] = True` and/or `details["derived_purchase_order_unit_price"] = True` when derived, while keeping explicit-price findings byte-for-byte identical.

### Scope

- Architecture Decision Record 0057.
- Pure helper `_effective_unit_price` and `_check_line_items` integration in `src/veridoc/verification/purchase_orders.py`.
- Unit, edge-case (zero/negative/absent quantity, matching derived price, PO-derived price, immutability), and SQLite `VerificationService` integration tests in `tests/test_verification_purchase_orders.py`.
- Documentation, roadmap status, progress record, and release evidence updates.

### Acceptance criteria

1. When an invoice line item omits `unit_price` but supplies `quantity > 0` and `total_price`, `_check_line_items` derives the effective unit price and flags `purchase_order_mismatch` (`severity="high"`, `field="line_item_unit_price"`, `derived_unit_price=True`) when it differs from the PO's unit price.
2. When a derived invoice unit price equals the PO's unit price (e.g., `Decimal("50.0000") == Decimal("50.00")`), zero unit-price findings are emitted.
3. When a PO line item omits `unit_price` but supplies `quantity > 0` and `total_price`, `_check_line_items` derives the PO's effective unit price and sets `derived_purchase_order_unit_price=True` on mismatch.
4. When `unit_price` is omitted and `quantity` is absent, zero, or negative (or `total_price` is absent), `_effective_unit_price` returns `(None, False)` safely without raising division exceptions or emitting false positives.
5. Explicit unit-price comparisons keep existing finding structure byte-for-byte unchanged (`details={"field": "line_item_unit_price", "line_item_index": index}`).
6. `VerificationService.verify()` routes derived unit-price PO mismatches to `review_required`.
7. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_purchase_orders.py tests/test_verification_arithmetic.py tests/test_verification_service.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch, open Draft PR, and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Unit-price rounding tolerances (per ADR 0026, PO unit prices remain exact).
- Modifying `InvoiceLineItem` or `ReferenceLineItem` schemas.

### Micro-task breakdown

1. Add Phase 51 specification to `docs/roadmap.md`.
2. Record ADR 0057 in `docs/decisions/0057-derived-unit-price-po-reconciliation.md`.
3. Register ADR 0057 in `docs/decisions/README.md`.
4. Add `_effective_unit_price` helper in `src/veridoc/verification/purchase_orders.py`.
5. Wire `_effective_unit_price` into `_check_line_items` in `src/veridoc/verification/purchase_orders.py`.
6. Add unit tests for derived invoice unit-price mismatch and exact match in `tests/test_verification_purchase_orders.py`.
7. Add unit tests for derived PO unit price and non-derivable (`None`/zero/negative qty) safe passthrough in `tests/test_verification_purchase_orders.py`.
8. Add SQLite `VerificationService` + verdict integration test in `tests/test_verification_purchase_orders.py`.
9. Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`).
10. Mark Phase 51 complete in `docs/roadmap.md` status table and approval rule.
11. Record Phase 51 completion snapshot in `docs/release-evidence.md`.
12. Record Phase 51 progress and Decision Log in `docs/PROGRESS.md`.
13. Push micro-commits, open Draft PR, and verify remote CI is 100% green.

## Phase 52: historical effective discount rate consistency verification

Phase 52 adds deterministic verification that an invoice's effective discount rate (`discount / subtotal`) aligns with the vendor's established same-currency historical effective discount rate whenever at least `MINIMUM_HISTORY_SAMPLE_SIZE` (3) prior invoices share a consistent rate (ADR 0058).

### Objective

Existing discount checks validate bounds (`0 <= discount <= subtotal`, Phase 26). However, if a vendor consistently grants a fixed contractual discount (e.g., 10% volume rebate across prior invoices) and an incoming invoice silently drops the discount to 0% or jumps to an unusual discount rate while still balancing `subtotal + tax - discount == total` and remaining within 3-sigma of historical totals, no deterministic rule currently flags the discount-rate shift.

Phase 52 implements deterministic historical effective discount-rate verification:
1. When `invoice.currency`, `invoice.subtotal`, or `invoice.discount` is absent, or `subtotal <= 0`, or `discount < 0`, or `discount > subtotal`, emit zero findings.
2. When fewer than `MINIMUM_HISTORY_SAMPLE_SIZE` (3) same-currency historical invoices have valid discount rates, or when historical rates vary beyond `DISCOUNT_RATE_TOLERANCE` (`0.005`), emit zero findings.
3. When historical rates are consistent within tolerance and `abs(observed_rate - expected_rate) > tolerance`, emit one `medium`-severity `historical_discount_rate_mismatch` finding with `comparison_source="vendor_history"`, `historical_sample_size`, formatted percentage `observed_value` / `expected_value`, and structured details (`field="discount"`, `currency`, `observed_discount_rate`, `expected_discount_rate`, `tolerance`).
4. Integrate `check_historical_discount_rate(invoice, history)` into `VerificationService.verify()`, routing unexpected discount-rate shifts to `review_required`.

### Scope

- Architecture Decision Record 0058.
- Add `historical_discount_rate_mismatch` to `FindingType` union in `src/veridoc/verification/models.py`.
- Constants `DISCOUNT_RATE_TOLERANCE`, `DISCOUNT_RATE_PRECISION`, helper `_derive_discount_rate`, and pure rule `check_historical_discount_rate(invoice, history, *, tolerance=DISCOUNT_RATE_TOLERANCE)` in `src/veridoc/verification/field_history.py`.
- Integration into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
- Unit, edge-case, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_models.py` and `tests/test_verification_field_history.py`.
- Documentation, roadmap status, progress record, and release evidence updates.

### Acceptance criteria

1. `historical_discount_rate_mismatch` is a recognized `FindingType` literal union member.
2. Absent `currency`, `subtotal`, or `discount`, or `subtotal <= 0`, `discount < 0`, or `discount > subtotal` emits `[]`.
3. Fewer than 3 same-currency historical discount-rate observations emit `[]`.
4. Mixed-rate history (range `> tolerance`) emits `[]`.
5. Consistent rate within `tolerance` (default `0.005`) emits `[]`.
6. Divergent rate beyond `tolerance` emits one `historical_discount_rate_mismatch` finding (`severity="medium"`, `comparison_source="vendor_history"`, `historical_sample_size`, and structured details).
7. Negative `tolerance` raises `ValueError`.
8. Input `InvoiceExtraction` and `history` remain strictly immutable.
9. `VerificationService.verify()` routes discount-rate mismatches to `review_required`.
10. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_field_history.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch, open Draft PR, and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Per-line-item promotional discount modeling or contract-tier volume lookup tables.
- Emitting duplicate `insufficient_history` findings.

### Micro-task breakdown

1. Add Phase 52 specification to `docs/roadmap.md`.
2. Record ADR 0058 in `docs/decisions/0058-historical-discount-rate-consistency-verification.md`.
3. Register ADR 0058 in `docs/decisions/README.md`.
4. Add `historical_discount_rate_mismatch` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model acceptance test in `tests/test_verification_models.py`.
6. Add `DISCOUNT_RATE_TOLERANCE`, `DISCOUNT_RATE_PRECISION`, and `_derive_discount_rate` in `src/veridoc/verification/field_history.py`.
7. Implement `check_historical_discount_rate` in `src/veridoc/verification/field_history.py`.
8. Integrate `check_historical_discount_rate` into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
9. Add unit, boundary, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_field_history.py`.
10. Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`).
11. Mark Phase 52 complete in `docs/roadmap.md` status table and approval rule.
12. Record Phase 52 completion snapshot in `docs/release-evidence.md`.
13. Record Phase 52 progress and Decision Log in `docs/PROGRESS.md`.
14. Push micro-commits, open Draft PR, and verify remote CI is 100% green.

## Phase 53: historical purchase-order presence consistency verification

Phase 53 adds deterministic detection of omitted `purchase_order_number` on invoices from vendors whose comparable same-currency history (`>= MINIMUM_HISTORY_SAMPLE_SIZE` prior invoices) consistently references a purchase order, closing the PO-bypass omission gap (ADR 0059).

### Objective

Veridoc enforces PO existence, currency, total, line-item quantity, derived unit-price, and cumulative ceiling reconciliation whenever `invoice.purchase_order_number` is present. However, if a vendor that always bills under purchase orders (`100%` of `>= 3` prior same-currency invoices carry a non-blank `purchase_order_number`) submits an invoice omitting `purchase_order_number` (intentionally to bypass PO authorization controls, or due to an OCR omission), every PO rule skips and the invoice can receive an unearned `clear` verdict.

Phase 53 implements deterministic historical purchase-order presence verification:
1. When `invoice.currency` is absent, or `invoice.purchase_order_number` is present and non-blank, emit zero findings.
2. When fewer than `MINIMUM_HISTORY_SAMPLE_SIZE` (3) same-currency historical invoices exist, or any comparable historical invoice omits `purchase_order_number` (meaning non-PO billing is routine for this vendor), emit zero findings.
3. When all `>= 3` comparable same-currency historical invoices carry a non-blank `purchase_order_number` and the incoming invoice omits it (or has only whitespace), emit one `medium`-severity `missing_historical_field` finding with `comparison_source="vendor_history"`, `historical_sample_size`, and structured `details={"field": "purchase_order_number", "currency": invoice.currency}`.
4. Integrate `check_historical_purchase_order_presence(invoice, history)` into `VerificationService.verify()`, routing PO omissions on PO-consistent vendors to `review_required`.

### Scope

- Architecture Decision Record 0059.
- Pure rule `check_historical_purchase_order_presence(invoice, history)` in `src/veridoc/verification/field_history.py` (reusing existing `FindingType` literal `"missing_historical_field"`).
- Integration into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
- Unit, edge-case (present PO, absent currency, sparse history, mixed PO/non-PO history, cross-currency history, whitespace PO, immutability), and SQLite `VerificationService` integration tests in `tests/test_verification_field_history.py`.
- Documentation, roadmap status, progress record, and release evidence updates.

### Acceptance criteria

1. When `invoice.currency` is `None` or `invoice.purchase_order_number` is non-blank, emits `[]`.
2. When fewer than 3 same-currency historical invoices exist, emits `[]`.
3. When any comparable same-currency historical invoice omits `purchase_order_number` (mixed PO/non-PO vendor), emits `[]`.
4. When at least 3 comparable same-currency historical invoices all carry a non-blank `purchase_order_number` and `invoice.purchase_order_number` is `None` or blank, emits one `medium`-severity `missing_historical_field` finding (`comparison_source="vendor_history"`, `historical_sample_size`, `details={"field": "purchase_order_number", "currency": invoice.currency}`).
5. Different-currency historical invoices do not count toward the sample size.
6. Input `InvoiceExtraction` and `history` remain strictly immutable.
7. `VerificationService.verify()` routes missing historical PO numbers to `review_required`.
8. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_field_history.py tests/test_verification_service.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch, open Draft PR, and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Requiring a PO on new vendors with fewer than 3 historical invoices (would generate false positives on non-PO service vendors).
- Changing `check_payment_terms` severity or behavior.

### Micro-task breakdown

1. Add Phase 53 specification to `docs/roadmap.md`.
2. Record ADR 0059 in `docs/decisions/0059-historical-po-presence-consistency.md`.
3. Register ADR 0059 in `docs/decisions/README.md`.
4. Implement `check_historical_purchase_order_presence` in `src/veridoc/verification/field_history.py`.
5. Integrate `check_historical_purchase_order_presence` into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
6. Add unit, boundary, mixed-history, and immutability tests in `tests/test_verification_field_history.py`.
7. Add SQLite `VerificationService` + verdict integration test in `tests/test_verification_field_history.py`.
8. Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`).
9. Mark Phase 53 complete in `docs/roadmap.md` status table and approval rule.
10. Record Phase 53 completion snapshot in `docs/release-evidence.md`.
11. Record Phase 53 progress and Decision Log in `docs/PROGRESS.md`.
12. Push micro-commits, open Draft PR, and verify remote CI is 100% green.

## Phase 54: historical credit window consistency verification

Phase 54 adds deterministic detection of anomalous invoice credit windows (`due_date - invoice_date`) on invoices from vendors whose comparable same-currency history (`>= MINIMUM_HISTORY_SAMPLE_SIZE` prior invoices) exhibits a consistent credit window, closing the unstated-terms due-date acceleration and drift gap (ADR 0060).

### Objective

Veridoc validates stated payment terms against due dates (`check_payment_terms_due_date`, ADR 0035), exact string consistency of `payment_terms` (`check_payment_terms`), and the absolute 365-day credit-window ceiling (`check_excessive_due_date_window`, ADR 0036). However, when an invoice omits `payment_terms` (or uses unparseable wording) and compresses `due_date` relative to `invoice_date` (for example, 5 days instead of a vendor's consistent 30-day window — a classic urgent-payment acceleration signal) or unexpectedly extends it (for example, 90 days instead of 30 days), no deterministic rule flags the shift.

Phase 54 implements deterministic historical credit-window consistency verification:
1. Add `"historical_credit_window_mismatch"` to `FindingType` in `src/veridoc/verification/models.py`.
2. Define `CREDIT_WINDOW_TOLERANCE_DAYS = 3` and `_derive_credit_window_days(invoice_date, due_date)` in `src/veridoc/verification/field_history.py`, returning `None` when either date is absent or `due_date < invoice_date`.
3. Implement `check_historical_credit_window(invoice, history, *, tolerance_days=CREDIT_WINDOW_TOLERANCE_DAYS)`:
   - Raise `ValueError` if `tolerance_days < 0`.
   - Emit `[]` when `invoice.currency` is absent, when `invoice.invoice_date` or `invoice.due_date` is absent, or when `due_date < invoice_date`.
   - Collect non-negative credit windows `(due_date - invoice_date).days` across same-currency historical invoices; emit `[]` if fewer than `MINIMUM_HISTORY_SAMPLE_SIZE` (3) exist or if `max(windows) - min(windows) > tolerance_days`.
   - Compute deterministic expected credit window using `Decimal` `ROUND_HALF_UP`; emit `[]` if `abs(observed_days - expected_days) <= tolerance_days`.
   - Otherwise emit one `historical_credit_window_mismatch` finding with `severity="high"` when `observed_days < expected_days` (accelerated due date) and `severity="medium"` when `observed_days > expected_days` (extended due date), `comparison_source="vendor_history"`, `historical_sample_size`, and structured `details`.
4. Integrate `check_historical_credit_window(invoice, history)` into `VerificationService.verify()`, routing historical credit-window anomalies to `review_required`.

### Scope

- Architecture Decision Record 0060.
- New `FindingType` literal `"historical_credit_window_mismatch"` in `src/veridoc/verification/models.py`.
- Pure helper `_derive_credit_window_days` and rule `check_historical_credit_window` in `src/veridoc/verification/field_history.py`.
- Integration into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
- Model contract test in `tests/test_verification_models.py`, plus unit, tolerance boundary, accelerated/extended severity, immutability, invalid tolerance, and SQLite `VerificationService` integration tests in `tests/test_verification_field_history.py`.
- Documentation, roadmap status, progress record, and release evidence updates.

### Acceptance criteria

1. Absent `currency`, `invoice_date`, or `due_date`, or inverted dates (`due_date < invoice_date`), emits `[]`.
2. Fewer than 3 same-currency historical invoices with valid non-negative credit windows, or variable history (`max - min > tolerance_days`), emits `[]`.
3. Observed credit windows within `tolerance_days` (default `3` days) of the historical mean emit `[]`.
4. Accelerated credit windows (`observed_days < expected_days - tolerance_days`) emit one `high`-severity `historical_credit_window_mismatch` finding (`is_accelerated=True`), and extended credit windows (`observed_days > expected_days + tolerance_days`) emit one `medium`-severity finding (`is_accelerated=False`), both with `comparison_source="vendor_history"`, `historical_sample_size`, and structured `details`.
5. Different-currency historical invoices do not count toward the sample size, and negative `tolerance_days` raises `ValueError`.
6. Input `InvoiceExtraction` and `history` remain strictly immutable.
7. `VerificationService.verify()` routes historical credit-window mismatches to `review_required`.
8. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_field_history.py tests/test_documentation.py`.
- Run `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch, open Draft PR, and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Holiday calendars or country-specific banking-day schedules (the 3-day default tolerance absorbs standard weekend rolls and 28/30/31-day calendar-month differences).
- Emitting duplicate `insufficient_history` findings.

### Micro-task breakdown

1. Add Phase 54 specification to `docs/roadmap.md`.
2. Record ADR 0060 in `docs/decisions/0060-historical-credit-window-consistency.md`.
3. Register ADR 0060 in `docs/decisions/README.md`.
4. Add `historical_credit_window_mismatch` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model contract test in `tests/test_verification_models.py`.
6. Add `CREDIT_WINDOW_TOLERANCE_DAYS` and `_derive_credit_window_days` in `src/veridoc/verification/field_history.py`.
7. Implement `check_historical_credit_window` in `src/veridoc/verification/field_history.py`.
8. Integrate `check_historical_credit_window` into `VerificationService.verify()` in `src/veridoc/verification/service.py`.
9. Add unit, boundary, accelerated/extended severity, immutability, custom-tolerance, and SQLite `VerificationService` integration tests in `tests/test_verification_field_history.py`.
10. Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`).
11. Mark Phase 54 complete in `docs/roadmap.md` status table and approval rule.
12. Record Phase 54 completion snapshot in `docs/release-evidence.md`.
13. Record Phase 54 progress and Decision Log in `docs/PROGRESS.md`.
14. Push micro-commits, open Draft PR, and verify remote CI is 100% green.

## Phase 55: purchase-order line-item total-price ceiling verification

Phase 55 closes the lump-sum and service purchase-order line-item over-billing gap by enforcing one-sided `total_price` ceilings on matched PO line items — both for single invoices (`check_purchase_order`) and cumulatively across split milestone invoices (`check_purchase_order_ceiling`) (ADR 0061) — and remediates the transitive `orjson 3.12.0` CVEs blocking `pip-audit` CI.

### Objective

Veridoc validates PO line-item `quantity` ceilings (single-invoice in ADR 0026; cumulative in ADR 0055) and `unit_price` equality (exact and derived in ADR 0057). However, service, retainer, and milestone PO line items frequently omit `quantity` and `unit_price`, specifying only `total_price`. Today, neither `check_purchase_order` nor `check_purchase_order_ceiling` compares line-item `total_price` against the PO's authorized `total_price`, allowing a supplier to over-bill an individual lump-sum line item (on one invoice or across split milestone invoices) whenever the overall invoice total remains within `purchase_order.total` (or when `purchase_order.total` is omitted).

Phase 55 implements deterministic PO line-item total-price ceiling verification:
1. Remediate the 4 newly disclosed `orjson 3.12.0` CVEs (`PYSEC-2026-4403` through `PYSEC-2026-4406`) in `uv.lock` by upgrading `langgraph-sdk` and `langsmith` (which replace `orjson` with `meteorjson`).
2. Extend `_check_line_items` in `src/veridoc/verification/purchase_orders.py` to accept `comparable_amounts: bool` and emit a `high`-severity `purchase_order_mismatch` (`details={"field": "line_item_total_price", "line_item_index": index}`) when `_comparable_amounts(invoice, purchase_order)` holds, neither `line_item_quantity` nor `line_item_unit_price` already flagged that line item, and `invoice_line_item.total_price > po_line_item.total_price`.
3. Add `_authorized_po_line_totals`, `_prior_po_line_totals`, and `_check_line_item_total_ceilings` in `src/veridoc/verification/purchase_orders.py` and invoke them from `check_purchase_order_ceiling`, emitting `high`-severity `purchase_order_mismatch` (`details={"field": "purchase_order_billed_line_item_total", "line_item_key": key, "prior_invoice_count": prior_count}`) when cumulative split-invoice line-item `total_price` exceeds the PO's authorized `total_price` for any line-item key not already flagged by cumulative quantity ceiling.

### Scope

- Dependency lockfile remediation for `orjson` CVEs (`uv.lock`).
- Architecture Decision Record 0061 (`docs/decisions/0061-po-line-item-total-price-ceiling.md`).
- Single-invoice and cumulative PO line-item total-price ceiling helpers and checks in `src/veridoc/verification/purchase_orders.py`.
- Unit, boundary, currency-mismatch, partial-metadata, deduplication, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_purchase_orders.py`.
- Documentation, roadmap status, progress record, and release evidence updates.

### Acceptance criteria

1. `uv run pip-audit` passes with 0 known vulnerabilities after remediating `orjson`.
2. Single-invoice lump-sum/service PO line items with `invoice.line_item.total_price <= po.line_item.total_price`, absent `total_price`, or mismatched currencies emit `[]` for `line_item_total_price`.
3. Single-invoice PO line items with `invoice.line_item.total_price > po.line_item.total_price` under comparable currencies emit one `high`-severity `purchase_order_mismatch` with `details={"field": "line_item_total_price", "line_item_index": index}`, without duplicating findings when `line_item_quantity` or `line_item_unit_price` already flagged the same line item.
4. Cumulative split invoices against a PO whose summed line-item `total_price` exceeds the PO's authorized `total_price` for a key emit one `high`-severity `purchase_order_mismatch` with `details={"field": "purchase_order_billed_line_item_total", "line_item_key": key, "prior_invoice_count": prior_count}` (including normalized PO variants and header-total-absent POs).
5. Cumulative line-item total ceiling skips keys with `prior_invoice_count == 0`, keys where any PO line omits `total_price`, incompatible currencies, unrelated POs, and keys already flagged by cumulative quantity ceiling.
6. Input `InvoiceExtraction` and `history` remain strictly immutable.
7. `VerificationService.verify()` routes both single-invoice and cumulative PO line-item total-price over-billing to `review_required`.
8. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_purchase_orders.py tests/test_documentation.py`.
- Run `uv lock --check`, `uv run pip-audit`, `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch, open Draft PR, and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Flagging under-billed partial milestone invoices (`total_price < po.total_price`), which are routine partial billings.
- Adding a new `FindingType` literal (per ADR 0026 and ADR 0055, PO authorization violations use `purchase_order_mismatch` distinguished by `details["field"]`).

### Micro-task breakdown

1. Remediate `orjson 3.12.0` CVEs in `uv.lock` via `langgraph-sdk`/`langsmith` upgrade.
2. Add Phase 55 specification to `docs/roadmap.md`.
3. Record ADR 0061 in `docs/decisions/0061-po-line-item-total-price-ceiling.md`.
4. Register ADR 0061 in `docs/decisions/README.md`.
5. Enforce single-invoice line-item `total_price` ceiling in `_check_line_items` in `src/veridoc/verification/purchase_orders.py`.
6. Add `_authorized_po_line_totals` and `_prior_po_line_totals` helpers in `src/veridoc/verification/purchase_orders.py`.
7. Implement `_check_line_item_total_ceilings` and wire it into `check_purchase_order_ceiling` in `src/veridoc/verification/purchase_orders.py`.
8. Add single-invoice line-item total-price unit tests in `tests/test_verification_purchase_orders.py`.
9. Add cumulative split-invoice line-item total-price ceiling unit tests in `tests/test_verification_purchase_orders.py`.
10. Add SQLite `VerificationService` + verdict integration test in `tests/test_verification_purchase_orders.py`.
11. Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`).
12. Mark Phase 55 complete in `docs/roadmap.md` status table and approval rule.
13. Record Phase 55 completion snapshot in `docs/release-evidence.md`.
14. Record Phase 55 progress and Decision Log in `docs/PROGRESS.md`.
15. Push micro-commits, open Draft PR, and verify remote CI is 100% green.

## Phase 56: cross-vendor shared bank account collision detection

Phase 56 adds deterministic detection of remit-to bank accounts or IBANs registered to multiple distinct vendors in the vendor master registry (or belonging to a different registered vendor than the resolved supplier), closing the shell-vendor collusion and cross-vendor payment-redirection blind spot (ADR 0062).

### Objective

Veridoc checks whether an invoice's remit-to bank account matches the resolved vendor's own approved accounts (`check_vendor_bank_account`, Phase 12) and validates IBAN Mod-97 checksums (ADR 0041) and cross-field tax/bank country consistency (ADR 0047). However, if two distinct vendors in the vendor master registry share the same bank account or IBAN (a classic shell-vendor / employee-vendor collusion indicator):
- An invoice resolved by exact Tax ID (`exact_tax`) passes `check_vendor_bank_account` silently because the account appears on the resolved vendor's own record.
- An invoice without a Tax ID hits `ambiguous_bank_account` during resolution and emits only a generic `medium`-severity `unregistered_vendor` finding, masking the `high`-severity cross-vendor bank-account collision.
- An invoice resolved to Vendor A that carries Vendor B's registered bank account flags `vendor_bank_account_mismatch` without identifying that the account belongs to another registered supplier.

Phase 56 implements deterministic cross-vendor shared bank account collision detection:
1. Add `"shared_vendor_bank_account"` to `FindingType` in `src/veridoc/verification/models.py`.
2. Add pure helper `_unique_sorted_vendors(vendors)` and rule `check_shared_vendor_bank_account(resolution, invoice, vendor_repository)` in `src/veridoc/verification/vendor_rules.py`:
   - Return `[]` when `vendor_repository is None`, `invoice.vendor_bank_account` is absent, or `normalize_bank_account(invoice.vendor_bank_account)` is empty.
   - Query `vendor_repository.find_vendors_by_bank_account(clean_extracted)` and deduplicate/sort matching vendors by `vendor_id`.
   - When `resolution` resolves to a vendor (`resolution.resolved_vendor_id`), collect colliding vendors with `vendor_id != resolution.resolved_vendor_id`; if none exist, return `[]`.
   - When `resolution` is absent or unresolved, require `len(unique_vendors) >= 2` (so 0 or 1 vendor emits `[]`).
   - Otherwise emit one `high`-severity `shared_vendor_bank_account` finding with `comparison_source="vendor_registry"`, `observed_value=invoice.vendor_bank_account`, `expected_value="bank account uniquely owned by one vendor"`, and structured `details` (`extracted_bank_account`, `normalized_bank_account`, `resolved_vendor_id`, `colliding_vendor_ids`, `colliding_vendor_count`, `matched_vendor_count`).
3. Wire `check_shared_vendor_bank_account(resolution, invoice, vendor_repository)` into `check_vendor_registry()` so `VerificationService.verify()` routes shared/colliding vendor bank accounts deterministically to `review_required`.

### Scope

- Architecture Decision Record 0062 (`docs/decisions/0062-shared-vendor-bank-account-detection.md`).
- New `FindingType` literal `"shared_vendor_bank_account"` in `src/veridoc/verification/models.py`.
- Helper `_unique_sorted_vendors` and rule `check_shared_vendor_bank_account` integrated into `check_vendor_registry` in `src/veridoc/verification/vendor_rules.py`.
- Model contract test in `tests/test_verification_models.py`, plus unit, formatting-variant, resolved-collision, unresolved-ambiguity, cross-vendor-redirection, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_vendor_rules.py`.
- Documentation, roadmap status, progress record, and release evidence updates.

### Acceptance criteria

1. Absent `vendor_repository`, absent/blank `vendor_bank_account`, or bank accounts uniquely owned by the resolved vendor (or unregistered accounts) emit `[]`.
2. When a resolved vendor's invoice carries a bank account or IBAN that is also registered to another vendor (including spacing/hyphen/case formatting variants), `check_shared_vendor_bank_account` emits one `high`-severity `shared_vendor_bank_account` finding naming the colliding vendor(s) with sorted `colliding_vendor_ids`.
3. When an unresolved invoice carries a bank account or IBAN shared by 2 or more registered vendors (`ambiguous_bank_account`), `check_shared_vendor_bank_account` emits one `high`-severity `shared_vendor_bank_account` finding (and emits `[]` when matched by 0 or 1 vendor).
4. When an invoice resolved to Vendor A carries a bank account registered only to Vendor B, both `vendor_bank_account_mismatch` and `shared_vendor_bank_account` surface the cross-vendor account redirection.
5. Input `InvoiceExtraction` remains strictly immutable.
6. `VerificationService.verify()` routes shared/colliding vendor bank accounts to `review_required`.
7. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_vendor_rules.py tests/test_documentation.py`.
- Run `uv lock --check`, `uv run pip-audit`, `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch, open Draft PR, and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Blocking shared bank accounts at vendor-master ingestion time via database `UNIQUE` constraints (some corporate groups legitimately onboard subsidiaries before review; flagging at invoice verification preserves existing administration APIs and lets reviewers adjudicate).
- Modifying `resolve_vendor()` priority ordering.

### Micro-task breakdown

1. Add Phase 56 specification to `docs/roadmap.md`.
2. Record ADR 0062 in `docs/decisions/0062-shared-vendor-bank-account-detection.md`.
3. Register ADR 0062 in `docs/decisions/README.md`.
4. Add `"shared_vendor_bank_account"` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model contract test in `tests/test_verification_models.py`.
6. Add `_unique_sorted_vendors` helper in `src/veridoc/verification/vendor_rules.py`.
7. Implement `check_shared_vendor_bank_account` in `src/veridoc/verification/vendor_rules.py`.
8. Integrate `check_shared_vendor_bank_account` into `check_vendor_registry` in `src/veridoc/verification/vendor_rules.py`.
9. Add non-triggering and resolved-vendor shared bank account tests in `tests/test_verification_vendor_rules.py`.
10. Add unresolved ambiguous-bank and cross-vendor redirection tests in `tests/test_verification_vendor_rules.py`.
11. Add SQLite `VerificationService` + verdict + immutability integration test in `tests/test_verification_vendor_rules.py`.
12. Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`).
13. Mark Phase 56 complete in `docs/roadmap.md` status table and approval rule.
14. Record Phase 56 completion snapshot in `docs/release-evidence.md`.
15. Record Phase 56 progress and Decision Log in `docs/PROGRESS.md`.
16. Push micro-commits, open Draft PR, and verify remote CI is 100% green.

## Phase 57: cross-vendor shared tax ID collision detection

Phase 57 adds deterministic detection of tax or VAT identifiers registered to multiple distinct vendors in the vendor master registry (or belonging to a different registered vendor than the resolved supplier), closing the shell-vendor duplicate-onboarding and tax-ID spoofing blind spot (ADR 0063).

### Objective

Veridoc checks whether an invoice's declared tax ID matches the resolved vendor's own registered tax records (`check_vendor_tax_id`, Phase 12), validates per-country VAT formats (ADR 0042), and verifies cross-field tax/bank country consistency (ADR 0047). However, when two distinct suppliers in the vendor master registry share the same tax or VAT identifier (a classic shell-vendor collusion, duplicate vendor onboarding, or tax-ID hijacking indicator):
- An invoice carrying a tax ID registered to 2 or more vendors hits `ambiguous_tax_id` during Priority 1 resolution in `resolve_vendor()` and returns `unresolved`, so `check_vendor_registration` emits only a `medium`-severity `unregistered_vendor` finding while masking the `high`-severity cross-vendor tax-ID collision and bypassing `check_vendor_tax_id`, `check_vendor_bank_account`, `check_vendor_status`, and `check_vendor_name`.
- An invoice resolved to Vendor A that carries a tax ID also registered to Vendor B passes `check_vendor_tax_id` silently because the tax ID appears on Vendor A's own record.
- An invoice resolved to Vendor A that carries a tax ID registered only to Vendor B flags `vendor_tax_id_mismatch` without identifying that the tax identifier belongs to another registered supplier.

Phase 57 implements deterministic cross-vendor shared tax ID collision detection:
1. Add `"shared_vendor_tax_id"` to `FindingType` in `src/veridoc/verification/models.py`.
2. Add pure rule `check_shared_vendor_tax_id(resolution, invoice, vendor_repository)` in `src/veridoc/verification/vendor_rules.py`:
   - Return `[]` when `vendor_repository is None`, `invoice.vendor_tax_id` is absent, or `normalize_tax_id(invoice.vendor_tax_id)` is empty.
   - Query `vendor_repository.find_vendors_by_tax_id(clean_extracted)` and deduplicate/sort matching vendors by `vendor_id` via `_unique_sorted_vendors`.
   - When `resolution` resolves to a vendor (`resolution.resolved_vendor_id`), collect colliding vendors with `vendor_id != resolution.resolved_vendor_id`; if none exist, return `[]`.
   - When `resolution` is absent or unresolved, require `len(unique_vendors) >= 2` (so 0 or 1 vendor emits `[]`).
   - Otherwise emit one `high`-severity `shared_vendor_tax_id` finding with `comparison_source="vendor_registry"`, `observed_value=invoice.vendor_tax_id`, `expected_value="tax ID uniquely owned by one vendor"`, and structured `details` (`extracted_tax_id`, `normalized_tax_id`, `resolved_vendor_id`, `colliding_vendor_ids`, `colliding_vendor_count`, `matched_vendor_count`).
3. Wire `check_shared_vendor_tax_id(resolution, invoice, vendor_repository)` into `check_vendor_registry()` so `VerificationService.verify()` routes shared/colliding vendor tax IDs deterministically to `review_required`.

### Scope

- Architecture Decision Record 0063 (`docs/decisions/0063-shared-vendor-tax-id-detection.md`).
- New `FindingType` literal `"shared_vendor_tax_id"` in `src/veridoc/verification/models.py`.
- Rule `check_shared_vendor_tax_id` integrated into `check_vendor_registry` in `src/veridoc/verification/vendor_rules.py`.
- Model contract test in `tests/test_verification_models.py`, plus unit, formatting-variant, unresolved-ambiguity, resolved-collision, cross-vendor-spoofing, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_vendor_rules.py`.
- Documentation, roadmap status, progress record, and release evidence updates.

### Acceptance criteria

1. Absent `vendor_repository`, absent/blank `vendor_tax_id`, or tax IDs uniquely owned by the resolved vendor (or unregistered tax IDs) emit `[]`.
2. When an unresolved invoice carries a tax ID shared by 2 or more registered vendors (`ambiguous_tax_id`, including spacing/hyphen/dot/case formatting variants), `check_shared_vendor_tax_id` emits one `high`-severity `shared_vendor_tax_id` finding naming the colliding vendors with sorted `colliding_vendor_ids` (and emits `[]` when matched by 0 or 1 vendor).
3. When a resolved vendor's invoice carries a tax ID that is also registered to another vendor, `check_shared_vendor_tax_id` emits one `high`-severity `shared_vendor_tax_id` finding naming the colliding vendor(s).
4. When a resolved Vendor A invoice carries a tax ID registered only to Vendor B, both `vendor_tax_id_mismatch` and `shared_vendor_tax_id` surface the cross-vendor tax-ID collision.
5. Input `InvoiceExtraction` remains strictly immutable.
6. `VerificationService.verify()` routes shared/colliding vendor tax IDs to `review_required`.
7. All local CI-parity checks and remote CI workflow runs pass 100%.

### Validation plan

- Run `uv run pytest tests/test_verification_models.py tests/test_verification_vendor_rules.py tests/test_documentation.py`.
- Run `uv lock --check`, `uv run pip-audit`, `uv run ruff check .`, `uv run ruff format --check .`, and `uv run mypy`.
- Run `uv run pytest --cov=veridoc` (>= 90% branch coverage).
- Run distribution checks (`uv build --clear`, `twine check`, `check_distribution.py`, `smoke_distribution.py`).
- Push phase branch, open Draft PR, and verify remote GitHub Actions CI passes 100%.

### Exclusions

- Blocking shared tax IDs at vendor-master ingestion time via database `UNIQUE` constraints (some corporate groups or VAT groups legitimately share a single group VAT registration across subsidiaries; flagging at invoice verification preserves existing administration APIs and lets human reviewers adjudicate with full audit evidence).
- Modifying `resolve_vendor()` priority ordering.

### Micro-task breakdown

1. Add Phase 57 specification to `docs/roadmap.md`.
2. Record ADR 0063 in `docs/decisions/0063-shared-vendor-tax-id-detection.md`.
3. Register ADR 0063 in `docs/decisions/README.md`.
4. Add `"shared_vendor_tax_id"` to `FindingType` in `src/veridoc/verification/models.py`.
5. Add model contract test in `tests/test_verification_models.py`.
6. Implement `check_shared_vendor_tax_id` in `src/veridoc/verification/vendor_rules.py`.
7. Integrate `check_shared_vendor_tax_id` into `check_vendor_registry` in `src/veridoc/verification/vendor_rules.py`.
8. Add absent, unique, and unresolved shared tax ID unit tests in `tests/test_verification_vendor_rules.py`.
9. Add resolved collision and cross-vendor tax-ID spoofing unit tests in `tests/test_verification_vendor_rules.py`.
10. Add SQLite `VerificationService` + verdict + immutability integration test in `tests/test_verification_vendor_rules.py`.
11. Update documentation (`docs/architecture.md`, `CHANGELOG.md`, `README.md`, `AGENTS.md`).
12. Mark Phase 57 complete in `docs/roadmap.md` status table and approval rule.
13. Record Phase 57 completion snapshot in `docs/release-evidence.md`.
14. Record Phase 57 progress and Decision Log in `docs/PROGRESS.md`.
15. Push micro-commits, open Draft PR, and verify remote CI is 100% green.

## Phase 58: derived historical unit-price line-item statistics

Phase 58 closes the symmetric historical blind spot left by Phase 40 (ADR 0046) and Phase 51 (ADR 0057): `check_line_item_statistics` derives `unit_price = total_price / quantity` for the current invoice when `unit_price` is omitted, yet drops historical line items whose `unit_price` is omitted even when `quantity` and `total_price` allow deterministic derivation (ADR 0064).

### Objective

When a vendor's prior invoices record `quantity` and `total_price` without an explicit `unit_price` column (common with lump-sum service descriptions or OCR omissions), `check_line_item_statistics` currently reports `insufficient_history` instead of detecting a price spike.

Phase 58 implements symmetric derived unit-price resolution for historical line items:
1. Reuse `derive_unit_price(quantity, total_price)` from `veridoc.verification.arithmetic` when collecting historical unit prices inside `check_line_item_statistics` (`src/veridoc/verification/line_items.py`).
2. Skip non-derivable historical line items (`quantity is None`, `quantity <= 0`, or `total_price is None`) safely without raising division exceptions.
3. Preserve backward compatibility: when all historical unit prices used in a comparison are explicit, finding details remain byte-for-byte unchanged. When at least one derived historical unit price contributes, include `derived_historical_unit_price: True` and `derived_historical_unit_price_count: <int>` in `details`.

### Scope

- Architecture Decision Record 0064 (`docs/decisions/0064-derived-historical-unit-price-statistics.md`).
- Helper `_historical_unit_prices` (or equivalent pure helper) and wiring in `check_line_item_statistics` in `src/veridoc/verification/line_items.py`.
- Focused unit, boundary, mixed-history, immutability, and `VerificationService` integration tests in `tests/test_verification_line_items.py`.
- Documentation, roadmap status, release evidence, and progress record updates.

### Acceptance criteria

1. Historical line items with omitted `unit_price` and valid `quantity > 0` plus `total_price` contribute their derived unit price (`total_price / quantity`, quantized to 4 decimals) to `check_line_item_statistics`.
2. Non-derivable historical line items (`quantity is None`, `quantity <= 0`, or `total_price is None`) are safely skipped without exceptions.
3. Explicit-only historical unit-price comparisons keep their finding `details` unchanged (no `derived_historical_unit_price` keys).
4. Findings built using one or more derived historical unit prices include `derived_historical_unit_price=True` and `derived_historical_unit_price_count=<count>` in `details`.
5. Input `InvoiceExtraction` and `history` remain strictly immutable.
6. `VerificationService.verify()` routes derived-history unit-price outliers to `review_required`.
7. All local CI-parity checks and remote CI workflow runs pass 100%.

### Exclusions

- Changing `FindingType` literals or adding schema migrations.
- Modifying `derive_unit_price` rounding semantics from ADR 0046.

## Phase 59: normalized historical payment-terms consistency

Phase 59 eliminates casing and whitespace false positives and false negatives in `check_payment_terms()` (`src/veridoc/verification/field_history.py`, ADR 0065).

### Objective

`check_payment_terms()` compares raw `payment_terms` strings (`invoice.payment_terms == expected_terms` and `len(set(historical_terms)) != 1`), causing:
- **False positives:** `"net  30"` or `" Net 30 "` against uniform `"Net 30"` history emits a spurious `medium`-severity `payment_terms_changed` finding.
- **False negatives:** Mixed formatting history like `["Net 30", "net 30", "Net  30"]` appears inconsistent (`len(set(...)) == 3`), skipping the check and missing real changes to `"Due on receipt"` or `"Net 7"`.
- **Blank-value misclassification:** Whitespace-only strings (`"   "`) are treated as valid observations instead of absent values.

Phase 59 adds pure helper `_normalize_payment_terms(raw_value)` (collapse internal whitespace, strip ends, casefold; return `None` for `None` or blank strings) and applies it across historical collection, consistency checks, missing-value detection, and `_insufficient_history()`.

### Scope

- Architecture Decision Record 0065 (`docs/decisions/0065-normalized-historical-payment-terms.md`).
- `_normalize_payment_terms()` and normalized comparisons in `check_payment_terms()` / `_insufficient_history()` (`src/veridoc/verification/field_history.py`).
- Focused unit, whitespace/casing, mixed-format history, and blank-value tests in `tests/test_verification_field_history.py`.
- Documentation, roadmap status, release evidence, and progress record updates.

### Acceptance criteria

1. Casing and whitespace variants (`"net  30"`, `" Net 30 "`) match uniform `"Net 30"` history and emit `[]`.
2. History with semantically identical formatting variants (`["Net 30", "net 30", "Net  30"]`) is recognized as consistent, flagging a genuine change (e.g., `"Due on receipt"`) as `payment_terms_changed`.
3. Whitespace-only `payment_terms` on historical invoices are ignored as absent, and whitespace-only `payment_terms` on the current invoice emit `missing_historical_field` (or `[]` when history is insufficient).
4. Existing explicit findings preserve `finding_type`, `severity`, `expected_value`, and `details` unchanged.
5. Input `InvoiceExtraction` and `history` remain strictly immutable.
6. All local CI-parity checks pass (and any upstream unpatched `pip-audit` advisory is documented honestly).

### Exclusions

- Natural-language synonym mapping (e.g., `"Net 30"` vs `"30 days"`).
- Changing `FindingType` literals or database schemas.

## Approval rule

Phases 0 through 13 and Phases 15 through 58 are complete. Phase 14 is
planned but environment-blocked.
Before any later phase, inspect the repository, run the existing suite,
present the implementation and commit plan, identify documentation changes,
and wait for explicit approval. The same rule applies to any future phase's approval.
