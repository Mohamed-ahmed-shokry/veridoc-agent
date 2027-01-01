# Architecture Decision Records

This directory contains records for meaningful Veridoc architecture decisions.
Use sequential four-digit names such as `0001-use-tesseract-for-v1.md`.

Each record must include:

- title
- status
- context
- decision
- alternatives considered
- consequences

Create an ADR only when a decision materially constrains later implementation.
Do not use ADRs for routine code-level choices.

Accepted decisions:

- [0001: Use Tesseract for the version 1 OCR baseline](0001-use-tesseract-for-v1.md)
- [0002: Use the OpenAI Responses API for Phase 2 extraction](0002-use-openai-responses-for-phase-2.md)
- [0003: Use SQLite for Phase 3 reference data](0003-use-sqlite-for-phase-3-reference-data.md)
- [0004: Use validated LLM proposals for explanations](0004-use-validated-llm-proposals-for-explanations.md)
- [0005: Use review-required processing verdicts](0005-use-review-required-processing-verdicts.md)
- [0006: Use a bearer token for local administration](0006-use-bearer-token-for-local-administration.md)
- [0007: Use forward-only SQLite migrations](0007-use-forward-only-sqlite-migrations.md)
- [0008: Use a local actor file and HttpOnly sessions for Phase 9 review](0008-use-local-actor-file-and-http-only-sessions-for-review.md)
- [0009: Use immutable versioned review records in a dedicated store](0009-use-immutable-versioned-review-records.md)
- [0010: Defer automated review retention and purge](0010-defer-automated-review-retention-and-purge.md)
- [0011: Use a local container for the Phase 10 deployment profile](0011-use-local-container-for-phase-10-deployment.md)
- [0012: Adopt a threat model and data classification for Phase 10](0012-threat-model-and-data-classification.md)
- [0013: Keep local actor identity with proxy-terminated TLS for Phase 10](0013-local-identity-with-proxy-tls.md)
- [0014: Inject deployment secrets at runtime with operator rotation](0014-runtime-secret-injection-and-rotation.md)
- [0015: Keep SQLite on encrypted single-writer storage with drilled recovery](0015-encrypted-single-writer-storage.md)
- [0016: Scan uploads before decoding with operator-held quarantine](0016-scan-uploads-before-decoding.md)
- [0017: Export operational-only telemetry with redaction tests](0017-operational-only-telemetry.md)
- [0018: Use a preregistered evaluation protocol with explicit acceptance thresholds and slice governance](0018-preregistered-evaluation-protocol-and-thresholds.md)
- [0019: Capture frozen provider and artifact identity with drift detection triggers](0019-provider-identity-capture-and-drift-triggers.md)
- [0020: Enforce corpus governance with SHA-256 manifests and synthetic evaluation data](0020-corpus-governance-and-synthetic-manifest-schema.md)
- [0021: Vendor master registry and schema](0021-vendor-master-registry-and-schema.md)
- [0022: Multi-attribute vendor entity resolution](0022-multi-attribute-vendor-entity-resolution.md)
- [0023: Deterministic vendor and bank reconciliation rules](0023-deterministic-vendor-and-bank-reconciliation-rules.md)
- [0024: Expand the synthetic corpus to slice minimums with committed construction](0024-expand-synthetic-corpus-to-slice-minimums.md)
- [0025: Export digest-bound auditor evidence bundles for review cases](0025-auditor-evidence-export-for-review-cases.md)
- [0026: Use one-sided PO ceilings and normalized invoice-number identity](0026-one-sided-po-ceilings-and-normalized-duplicates.md)
- [0027: Record administration mutations in an append-only audit log](0027-append-only-admin-audit-log.md)
- [0028: Detect stale invoices by issue date](0028-stale-invoice-detection.md)
- [0029: Detect future-dated invoices by issue date](0029-future-invoice-date-detection.md)
- [0030: Detect duplicate line items within an invoice](0030-duplicate-line-item-detection.md)
- [0031: Detect non-positive invoice totals](0031-non-positive-invoice-total-detection.md)
- [0032: Detect non-positive line item amounts and quantities](0032-non-positive-line-item-detection.md)
- [0033: Enforce invoice header monetary bounds for subtotal, tax, and discount](0033-invoice-header-monetary-bounds.md)
- [0034: Invoice arithmetic tolerances and fractional rounding bounds](0034-invoice-arithmetic-tolerances-and-fractional-rounding-bounds.md)
- [0035: Payment terms and due date consistency verification](0035-payment-terms-due-date-consistency.md)
- [0036: Excessive credit window and due date bound verification](0036-excessive-due-date-window.md)
- [0037: Document type verification](0037-document-type-verification.md)
- [0038: Extraction uncertainty verification](0038-extraction-uncertainty-verification.md)
- [0039: Required invoice field completeness verification](0039-required-invoice-field-completeness.md)
- [0040: Line item completeness and derived subtotal verification](0040-line-item-completeness-and-derived-subtotals.md)
- [0041: Vendor bank account checksum verification](0041-vendor-bank-account-checksum-verification.md)
- [0042: Vendor VAT identifier format verification](0042-vendor-vat-identifier-format-verification.md)
- [0043: ISO 4217 currency code verification](0043-iso-4217-currency-code-verification.md)
- [0044: Excessive tax amount verification](0044-excessive-tax-amount-verification.md)
- [0045: Invoice number format and placeholder verification](0045-invoice-number-format-verification.md)
- [0046: Line-item derived unit price arithmetic verification](0046-line-item-derived-unit-price-verification.md)
- [0047: Cross-field vendor country and bank account consistency verification](0047-cross-field-tax-id-bank-country-consistency.md)
- [0048: Purchase order number format and placeholder verification](0048-purchase-order-number-format-verification.md)
- [0049: OCR and extraction confidence threshold verification](0049-ocr-and-extraction-confidence-verification.md)
- [0050: Extraction evidence grounding verification](0050-extraction-evidence-grounding-verification.md)
- [0051: Vendor name and registry consistency verification](0051-vendor-name-consistency-verification.md)
- [0052: Historical currency consistency verification](0052-historical-currency-consistency-verification.md)
- [0053: Historical effective tax rate consistency verification](0053-historical-tax-rate-consistency-verification.md)
- [0054: Potential duplicate invoice detection](0054-potential-duplicate-invoice-detection.md)
- [0055: Cumulative purchase-order line-item quantity ceiling verification](0055-cumulative-po-line-item-quantity-ceiling.md)
- [0056: Normalized purchase-order number matching](0056-normalized-purchase-order-number-matching.md)
- [0057: Derived unit-price purchase-order reconciliation](0057-derived-unit-price-po-reconciliation.md)
- [0058: Historical effective discount rate consistency verification](0058-historical-discount-rate-consistency-verification.md)
- [0059: Historical purchase-order presence consistency verification](0059-historical-po-presence-consistency.md)
- [0060: Historical credit window consistency verification](0060-historical-credit-window-consistency.md)
- [0061: Purchase-order line-item total-price ceiling verification](0061-po-line-item-total-price-ceiling.md)
- [0062: Cross-vendor shared bank account collision detection](0062-shared-vendor-bank-account-detection.md)
- [0063: Cross-vendor shared tax ID collision detection](0063-shared-vendor-tax-id-detection.md)
- [0064: Derived historical unit-price line-item statistics](0064-derived-historical-unit-price-statistics.md)
- [0065: Normalized historical payment-terms consistency](0065-normalized-historical-payment-terms.md)
