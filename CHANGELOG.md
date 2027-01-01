# Changelog

All notable project changes are recorded here. The project follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) categories and will use
semantic versions for tagged releases.

## [Unreleased]

### Added

- Phase 59 normalized historical payment-terms consistency (ADR 0065):
  - Architecture Decision Record 0065 documenting casefolded, whitespace-collapsed normalization for `check_payment_terms()` in `veridoc.verification.field_history`.
  - Added `_normalize_payment_terms()` and applied it to historical collection, baseline consistency, missing-value detection, current-value comparison, and `_insufficient_history()` — eliminating OCR casing/whitespace false positives, catching real term changes across mixed-format histories, and treating blank strings as absent.
  - Added unit tests for normalized variants, mixed-format histories, blank values, and input immutability in `tests/test_verification_field_history.py`.

- Phase 58 derived historical unit-price line-item statistics (ADR 0064):
  - Architecture Decision Record 0064 documenting symmetric `total_price / quantity` unit-price derivation for historical line items inside `check_line_item_statistics()`.
  - Added `_historical_unit_prices()` in `veridoc.verification.line_items` reusing `derive_unit_price()`, preserving explicit-only findings unchanged while emitting `derived_historical_unit_price=True` and `derived_historical_unit_price_count` in `details` when derived historical observations contribute.
  - Added unit, mixed-history, invalid-row, explicit-only parity, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_line_items.py`.

- Phase 57 cross-vendor shared tax ID collision detection (`shared_vendor_tax_id`, ADR 0063):
  - Architecture Decision Record 0063 documenting deterministic detection of declared tax or VAT identifiers registered to multiple distinct vendors in the vendor master registry (or belonging to a different registered vendor than the resolved supplier).
  - `shared_vendor_tax_id` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_shared_vendor_tax_id()` in `veridoc.verification.vendor_rules` and integrated it into `check_vendor_registry()`. Emits one `high`-severity finding with `comparison_source="vendor_registry"` and structured collision metadata (`colliding_vendor_ids`, `colliding_vendor_count`, `matched_vendor_count`, `normalized_tax_id`) for both unresolved ambiguous-tax-ID collisions and resolved-vendor collisions/spoofing, while skipping absent/blank tax IDs and uniquely owned tax IDs.
  - Added model contract, unit, formatting-variant, unresolved-ambiguity, resolved-collision, cross-vendor spoofing, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_models.py` and `tests/test_verification_vendor_rules.py`.

- Phase 56 cross-vendor shared bank account collision detection (`shared_vendor_bank_account`, ADR 0062):
  - Architecture Decision Record 0062 documenting deterministic detection of remit-to bank accounts or IBANs registered to multiple distinct vendors in the vendor master registry (or belonging to a different registered vendor than the resolved supplier).
  - `shared_vendor_bank_account` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `_unique_sorted_vendors()` and `check_shared_vendor_bank_account()` in `veridoc.verification.vendor_rules` and integrated them into `check_vendor_registry()`. Emits one `high`-severity finding with `comparison_source="vendor_registry"` and structured collision metadata (`colliding_vendor_ids`, `colliding_vendor_count`, `matched_vendor_count`, `normalized_bank_account`) for both resolved-vendor collisions/redirections and unresolved ambiguous-bank collisions, while skipping absent/blank accounts and uniquely owned bank accounts.
  - Added model contract, unit, formatting-variant, unresolved-ambiguity, cross-vendor redirection, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_models.py` and `tests/test_verification_vendor_rules.py`.

- Phase 55 purchase-order line-item total-price ceiling verification (ADR 0061) and dependency security remediation:
  - Remediated 4 newly disclosed `orjson 3.12.0` CVEs (`PYSEC-2026-4403` through `PYSEC-2026-4406`) in `uv.lock` by upgrading `langgraph-sdk` (`0.4.10 -> 0.4.16`) and `langsmith` (`0.11.2 -> 0.16.12`), replacing `orjson` with `meteorjson 3.13.0` and restoring 0-vulnerability `pip-audit` CI.
  - Architecture Decision Record 0061 documenting one-sided `total_price` ceilings on matched purchase-order line items for both single invoices and cumulative split milestone invoices.
  - Extended `_check_line_items()` in `veridoc.verification.purchase_orders` to emit a `high`-severity `purchase_order_mismatch` (`details={"field": "line_item_total_price", "line_item_index": index}`) when `invoice.line_item.total_price > purchase_order.line_item.total_price` under comparable currencies without duplicating `line_item_quantity` or `line_item_unit_price` findings.
  - Added `_authorized_po_line_totals()`, `_prior_po_line_totals()`, and `_check_line_item_total_ceilings()` in `veridoc.verification.purchase_orders` and wired them into `check_purchase_order_ceiling()`, emitting `high`-severity `purchase_order_mismatch` (`details={"field": "purchase_order_billed_line_item_total", "line_item_key": key, "prior_invoice_count": prior_count}`) across normalized PO variants while deduplicating keys already flagged by cumulative quantity ceilings.
  - Added single-invoice, cumulative split-invoice, exclusion/deduplication, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_purchase_orders.py`.

- Phase 54 historical credit window consistency verification (`historical_credit_window_mismatch`, ADR 0060):
  - Architecture Decision Record 0060 documenting deterministic verification that an invoice's credit window (`due_date - invoice_date`) aligns with the vendor's consistent same-currency historical credit window within `CREDIT_WINDOW_TOLERANCE_DAYS = 3`.
  - `historical_credit_window_mismatch` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `_derive_credit_window_days()` and `check_historical_credit_window()` in `veridoc.verification.field_history` and integrated it into `VerificationService.verify()`. Emits one `high`-severity finding for accelerated credit windows (`observed_days < expected_days - tolerance_days`) and one `medium`-severity finding for extended credit windows (`observed_days > expected_days + tolerance_days`) with `comparison_source="vendor_history"`, `historical_sample_size`, and structured `details`, while skipping absent/inverted dates, sparse history (< 3), and variable-window vendors.
  - Added model contract, unit, tolerance boundary, directional severity, immutability, custom-tolerance, and SQLite `VerificationService` integration tests in `tests/test_verification_models.py` and `tests/test_verification_field_history.py`.

- Phase 53 historical purchase-order presence consistency verification (ADR 0059):
  - Architecture Decision Record 0059 documenting deterministic detection of omitted `purchase_order_number` on invoices from vendors whose comparable same-currency history (`>= 3` prior invoices) unanimously references a purchase order.
  - Implemented `check_historical_purchase_order_presence()` in `veridoc.verification.field_history` and integrated it into `VerificationService.verify()`. Emits one `medium`-severity `missing_historical_field` finding (`details={"field": "purchase_order_number", "currency": invoice.currency}`, `historical_sample_size`) while skipping absent currency, present PO numbers, sparse history (< 3), and mixed PO/non-PO vendors.
  - Added unit, boundary, mixed-history, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_field_history.py`.

- Phase 52 historical effective discount rate consistency verification (`historical_discount_rate_mismatch`):
  - Architecture Decision Record 0058 documenting deterministic verification that an invoice's effective discount rate (`discount / subtotal`) aligns with the vendor's consistent same-currency historical discount rate within `DISCOUNT_RATE_TOLERANCE = Decimal("0.005")`.
  - `historical_discount_rate_mismatch` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_historical_discount_rate()` in `veridoc.verification.field_history` and integrated it into `VerificationService.verify()`. Emits one `medium`-severity finding with `comparison_source="vendor_history"` and `historical_sample_size` when a consistent-discount vendor's invoice diverges beyond tolerance, while skipping absent/out-of-bounds inputs, sparse history (< 3), and variable-discount vendors.
  - Added unit, boundary, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_field_history.py` and `tests/test_verification_models.py`.

- Phase 51 derived unit-price purchase-order reconciliation (ADR 0057):
  - Architecture Decision Record 0057 documenting fallback to `derive_unit_price(quantity, total_price)` (Phase 40) when invoice or purchase-order line items omit an explicit `unit_price`.
  - Added pure helper `_effective_unit_price()` and wired it symmetrically into `_check_line_items()` in `veridoc.verification.purchase_orders`, recording `derived_unit_price=True` and/or `derived_purchase_order_unit_price=True` in finding `details` when derived while preserving explicit-price findings unchanged.
  - Added unit, derived-PO, non-derivable passthrough, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_purchase_orders.py`.

- Phase 50 normalized purchase-order number matching (ADR 0056):
  - Architecture Decision Record 0056 documenting canonical NFKC, dash-folding, whitespace-removal, and casefold matching for purchase-order numbers across repository lookups and cumulative PO ceilings while preserving stored PO strings verbatim.
  - Added `normalize_purchase_order_number()` in `veridoc.verification.vendors` sharing the canonicalizer with `normalize_invoice_number()`.
  - Added zero-migration normalized fallback lookup in `SQLiteInvoiceRepository.get_purchase_order()` when exact indexed lookup misses, and updated `check_purchase_order_ceiling()` and `_prior_po_line_quantities()` in `veridoc.verification.purchase_orders` to aggregate prior invoices by canonical PO number.
  - Added unit, SQLite repository, and `VerificationService` integration tests in `tests/test_verification_vendors.py`, `tests/test_sqlite_repository.py`, and `tests/test_verification_purchase_orders.py`.

- Phase 49 cumulative purchase-order line-item quantity ceiling verification (ADR 0055):
  - Architecture Decision Record 0055 documenting deterministic per-line-item cumulative quantity ceiling enforcement across split invoices referencing the same purchase order.
  - Extended `check_purchase_order_ceiling()` in `veridoc.verification.purchase_orders` with pure helpers `_authorized_po_line_quantities()`, `_prior_po_line_quantities()`, and `_check_line_item_quantity_ceilings()`. Emits one `high`-severity `purchase_order_mismatch` finding per exceeded `line_item_key` (`details.field="purchase_order_billed_line_item_quantity"`, `line_item_key`, `prior_invoice_count`) even when cumulative header totals remain within `purchase_order.total` or header totals are omitted, while keeping single-invoice over-billing owned exclusively by `check_purchase_order`.
  - Added unit, repeated-PO-key, omitted-quantity, currency-filtering, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_purchase_orders.py`.

- Phase 48 potential duplicate invoice detection (`potential_duplicate_invoice`):
  - Architecture Decision Record 0054 documenting deterministic detection of same-vendor invoices sharing an exact `invoice_date`, normalized `currency`, and positive `total` under a different (or absent) `invoice_number`.
  - `potential_duplicate_invoice` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_potential_duplicate_invoice()` in `veridoc.verification.repository_checks` and integrated it into `VerificationService.verify()`. Emits one `medium`-severity finding with `comparison_source="invoice_register"` while skipping absent/non-positive fields and exact/normalized invoice-number duplicates already owned by `duplicate_invoice_number`.
  - Added unit, deduplication, passthrough, immutability, and SQLite `VerificationService` integration tests in `tests/test_verification_repository_checks.py` and `tests/test_verification_models.py`.

- Phase 47 historical effective tax rate consistency verification (`historical_tax_rate_mismatch`):
  - Architecture Decision Record 0053 documenting deterministic verification that an invoice's effective tax rate (`tax / subtotal`) aligns with the vendor's consistent same-currency historical tax rate within `TAX_RATE_TOLERANCE = Decimal("0.005")`.
  - `historical_tax_rate_mismatch` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_historical_tax_rate()` in `veridoc.verification.field_history` and integrated it into `VerificationService.verify()`. Emits one `medium`-severity finding with `comparison_source="vendor_history"` and `historical_sample_size` when a consistent-rate vendor's invoice diverges beyond tolerance, while skipping absent/non-positive inputs, sparse history (< 3), and multi-rate vendors.
  - Added unit, boundary, immutability, and `VerificationService` integration tests in `tests/test_verification_field_history.py` and `tests/test_verification_models.py`.

- Phase 46 historical currency consistency verification (`historical_currency_mismatch`):
  - Architecture Decision Record 0052 documenting deterministic verification that an invoice's extracted `currency` matches the vendor's consistent historical invoicing currency when at least 3 prior invoices share a single currency.
  - `historical_currency_mismatch` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_historical_currency()` in `veridoc.verification.field_history` and integrated it into `VerificationService.verify()`. Emits one `medium`-severity finding with `comparison_source="vendor_history"` and `historical_sample_size` when an established single-currency vendor's invoice arrives in a different currency, while skipping absent currency, sparse history (< 3), and multi-currency vendors.
  - Added unit, immutability, and `VerificationService` integration tests in `tests/test_verification_field_history.py` and `tests/test_verification_models.py`.

- Phase 45 vendor name and registry consistency verification (`vendor_name_mismatch`):
  - Architecture Decision Record 0051 documenting deterministic verification that extracted `vendor_name` matches the resolved `VendorEntity`'s registered `legal_name` or `aliases` when entity resolution succeeds via tax ID, bank account, or canonical identifier.
  - `vendor_name_mismatch` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_vendor_name()` in `veridoc.verification.vendor_rules` reusing `derive_canonical_vendor_key()` and `calculate_token_similarity()`, and wired it into `check_vendor_registry()`. Emits one `medium`-severity finding when a resolved vendor's `legal_name` and `aliases` fall below `fuzzy_threshold=0.85` against `invoice.vendor_name`.
  - Added unit, alias/fuzzy-match, immutability, and `VerificationService` integration tests in `tests/test_verification_vendor_rules.py` and `tests/test_verification_models.py`.

- Phase 44 extraction evidence grounding verification (`ungrounded_extracted_field`):
  - Architecture Decision Record 0050 documenting deterministic verification of field-level and line-item-level `EvidenceReference` provenance when upstream extraction operates in evidence-grounded mode.
  - `ungrounded_extracted_field` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_evidence_grounding()` in `veridoc.verification.evidence_grounding` with `REQUIRED_GROUNDED_HEADER_FIELDS = ("invoice_number", "invoice_date", "currency", "total")`. Emits `medium`-severity findings when evidence is present on the extraction but populated critical header fields or line items lack a valid `EvidenceReference` (`page_number >= 1` and non-blank `text_span` when provided), while passing evidence-free extractions unchanged.
  - Integrated `check_evidence_grounding(invoice)` into `VerificationService.verify()`.
  - 16 focused unit, boundary, immutability, and service integration tests in `tests/test_verification_evidence_grounding.py`.

- Phase 43 OCR and extraction confidence threshold verification (`low_ocr_confidence`, `low_extraction_confidence`):
  - Architecture Decision Record 0049 documenting deterministic verification of upstream `ocr_confidence` and `extraction_confidence` scores against configurable minimum confidence thresholds (default `70.0%`).
  - `low_ocr_confidence` and `low_extraction_confidence` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_confidence_thresholds()` in `veridoc.verification.confidence` with `DEFAULT_MIN_OCR_CONFIDENCE = 70.0` and `DEFAULT_MIN_EXTRACTION_CONFIDENCE = 70.0`. Emits `medium`-severity findings when populated confidence values fall strictly below threshold, with structured `details` (`field`, `confidence`, `threshold`), while passing absent (`None`) or threshold-meeting scores.
  - Integrated `check_confidence_thresholds(invoice)` into `VerificationService.verify()` following `check_extraction_uncertainties`.
  - 22 focused unit, boundary, immutability, and service integration tests in `tests/test_verification_confidence.py`.

- Phase 42 purchase order number format and placeholder verification (`invalid_purchase_order_number`):
  - Architecture Decision Record 0048 documenting deterministic verification of purchase order number syntax, length bounds, placeholder/label detection, and integration with downstream purchase order matching.
  - `invalid_purchase_order_number` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_purchase_order_number_format()` and pure validation helper `is_valid_purchase_order_number()` in `veridoc.verification.purchase_order_number`. Emits one `medium`-severity finding when `purchase_order_number` matches a placeholder token (e.g. `N/A`, `NONE`, `NULL`, `TBD`, `PENDING`, `NO PO`), generic field label (e.g. `PO`, `PO #`, `PURCHASE ORDER`, `P.O.`), blank or punctuation-only string, control characters/newlines, or exceeds 64 characters. Structured details carry `field="purchase_order_number"`, `purchase_order_number`, and `reason`. Absent (`None`) purchase order numbers produce zero findings.
  - Integrated `check_purchase_order_number_format(invoice)` into `VerificationService.verify()` following invoice number format checks.
  - Updated `check_purchase_order` and `check_purchase_order_ceiling` in `veridoc.verification.purchase_orders` to bypass repository queries when the extracted PO number format is invalid, preventing misleading `purchase_order_mismatch` findings on placeholder tokens.
  - 80 focused unit, categorization, boundary, immutability, and service integration tests in `tests/test_verification_purchase_order_number.py`, plus PO bypass tests in `tests/test_verification_purchase_orders.py`.

- Phase 41 cross-field vendor tax ID and bank account country consistency verification (`tax_id_bank_country_mismatch`):
  - Architecture Decision Record 0047 documenting deterministic cross-field geographic consistency verification between the extracted vendor VAT tax identifier prefix and the remit-to bank IBAN country code, including geographic equivalence mappings (`EL` <-> `GR`, `XI` <-> `GB`).
  - `tax_id_bank_country_mismatch` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_tax_id_bank_country_consistency()` in `veridoc.verification.country_consistency`. Emits one `high`-severity finding when both a vendor tax ID prefix (2 uppercase ASCII letters) and an IBAN-shaped remit-to bank account country (first 2 uppercase letters followed by 2 digits) are present, but their canonical country codes disagree. Structured details carry `field="vendor_tax_id"`, `tax_id_country`, `bank_account_country`, `tax_id`, and `bank_account`. Safely handles absent, empty, or non-IBAN fields without emitting findings.
  - Integrated `check_tax_id_bank_country_consistency(invoice)` into `VerificationService.verify()` following `check_tax_id_format`.
  - 22 focused unit, normalization, geographic equivalence, immutability, and service integration tests in `tests/test_verification_country_consistency.py`.

- Phase 40 line-item derived unit price arithmetic verification:
  - Architecture Decision Record 0046 documenting deterministic line-item derived unit price calculation and its application to historical unit price outlier analysis.
  - Implemented pure helper `derive_unit_price(quantity, total_price)` in `veridoc.verification.arithmetic`. Evaluates `total_price / quantity` rounded to 4 decimal places (`0.0001`) when `quantity > 0`; returns `None` safely when either argument is absent or `quantity <= 0` without raising division exceptions.
  - Integrated `derive_unit_price()` into `check_line_item_statistics()` in `veridoc.verification.line_items` to evaluate derived unit prices for items omitting `unit_price`, emitting `historical_line_item_price_outlier` with `derived_unit_price: True` in finding details when z-score deviates significantly from vendor history.
  - Unit tests covering exact division, 4-decimal precision, None/zero/negative quantity handling, and historical outlier detection with derived unit prices.

- Phase 39 invoice number format and placeholder verification (`invalid_invoice_number`):
  - Architecture Decision Record 0045 documenting deterministic verification of invoice number syntax, length bounds, and placeholder/label detection.
  - `invalid_invoice_number` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_invoice_number_format()` in `veridoc.verification.invoice_number`. Emits one `high`-severity finding when `invoice_number` matches a placeholder token (e.g. `N/A`, `NONE`, `NULL`), generic field label (e.g. `INVOICE`, `INV #`, `BILL NO`), blank or punctuation-only string, control characters/newlines, or exceeds 64 characters. Structured details carry `field`, `invoice_number`, and `reason`. Absent (`None`) invoice numbers produce no finding (deferred to required-field completeness).
  - Integrated `check_invoice_number_format(invoice)` into `VerificationService.verify()` following required field completeness.
  - 66 focused unit, categorization, immutability, and service integration tests in `tests/test_verification_invoice_number.py`.

- Phase 38 excessive tax amount verification (`excessive_tax`):
  - Architecture Decision Record 0044 documenting deterministic verification of invoice tax amounts against pre-tax subtotals and payable invoice totals.
  - `excessive_tax` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_excessive_tax()` in `veridoc.verification.tax_bounds`. Emits one `high`-severity finding when `tax > subtotal` (effective tax rate > 100% when `subtotal > 0`), or when `tax > total` (when `subtotal` is absent and `total > 0`). Structured details carry `field`, `tax`, `subtotal`, `effective_tax_rate`, and `max_tax_rate` (or `total`). Parametrized with `max_tax_rate` (defaulting to `Decimal("1.00")`). Absent (`None`), zero, or negative taxes, and non-positive subtotals/totals produce no finding.
  - Integrated `check_excessive_tax(invoice)` into `VerificationService.verify()` after header amount checks.
  - 11 focused unit, parameter, immutability, and service integration tests in `tests/test_verification_tax_bounds.py`.

- Phase 37 ISO 4217 currency code verification (`invalid_currency`):
  - Architecture Decision Record 0043 documenting deterministic ISO 4217 three-letter currency code verification for extracted invoice currencies and why FX conversion and cryptocurrency tokens are excluded.
  - `invalid_currency` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_currency_code()` in `veridoc.verification.currency` with the `ISO_4217_CURRENCY_CODES` authoritative set covering standard active alphabetic currency codes. Emits one `medium`-severity finding when a present currency code does not match a recognized ISO 4217 code, with structured details (`field`, `currency`). Absent (`None`) or empty currencies produce no finding.
  - Integrated `check_currency_code(invoice)` into `VerificationService.verify()` after VAT format verification.
  - 40 focused unit, normalization, immutability, and integration tests in `tests/test_verification_currency.py`.

- Phase 36 vendor VAT identifier format verification (`invalid_tax_id`):
  - Architecture Decision Record 0042 documenting deterministic per-country VAT structure verification for extracted vendor tax identifiers and why checksums, online validation, and unrecognized schemes are excluded.
  - `invalid_tax_id` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_tax_id_format()` in `veridoc.verification.tax_id` with the `VAT_STRUCTURES` table covering EU member state prefixes (`EL` for Greece), `GB`, and `XI`. Emits one `medium`-severity finding when a recognized prefix is followed by a structurally invalid remainder, with structured details (`field`, `tax_id`, `country`). Identifiers are normalized with `normalize_tax_id`; absent, blank, and unrecognized-prefix identifiers produce no finding.
  - Integrated `check_tax_id_format(invoice)` into `VerificationService.verify()` after bank account verification.
  - 59 focused unit and integration tests in `tests/test_verification_tax_id.py`.

- Phase 35 vendor bank account checksum verification (`invalid_bank_account`):
  - Architecture Decision Record 0041 documenting deterministic ISO 13616 IBAN structure and ISO 7064 mod-97-10 checksum verification for extracted vendor bank accounts.
  - `invalid_bank_account` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_bank_account_checksum()` and `iban_checksum_is_valid()` in `veridoc.verification.bank_account` with an authoritative country-length table (`IBAN_COUNTRY_LENGTHS`). Emits a `high`-severity finding when an IBAN-shaped account has an invalid country length (`reason="length"`) or fails the mod-97 remainder check (`reason="checksum"`).
  - Integrated `check_bank_account_checksum(invoice)` into `VerificationService.verify()` after line-item completeness.
  - 33 focused unit, helper, fixture, and integration tests in `tests/test_verification_bank_account.py` covering published IBAN examples, digit corruption, length mismatches, domestic account passthrough, input immutability, `VerificationService` integration, and verdict derivation.

- Phase 34 line item completeness and derived subtotal verification (`incomplete_line_item`):
  - Architecture Decision Record 0040 documenting why unidentifiable or unpriceable line items are unreconcilable and why omitted line totals must not disable subtotal verification.
  - `incomplete_line_item` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `check_line_item_completeness()` in `veridoc.verification.line_item_completeness`. Requires a non-blank `product_identifier` or `description` and either `total_price` or both `quantity` and `unit_price`; emits one `medium`-severity finding per gap in line-item order with identity before amount, and structured details (`line_item_index`, `field`).
  - Updated `check_line_items_subtotal()` to derive `quantity * unit_price` when `total_price` is absent instead of skipping the entire check, preserving rounding tolerance and mismatch severities.
  - Integrated `check_line_item_completeness(invoice)` into `VerificationService.verify()` after header completeness.
  - 13 focused unit and integration tests in `tests/test_verification_line_item_completeness.py` plus derived-subtotal coverage in `tests/test_verification_arithmetic.py`.

- Phase 33 required invoice field completeness verification (`missing_required_field`):
  - Architecture Decision Record 0039 documenting why `invoice_number`, `invoice_date`, `currency`, and `total` are required for a verifiable invoice and why vendor identity and optional commercial fields are excluded.
  - `missing_required_field` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Established `REQUIRED_INVOICE_FIELDS` as an immutable ordered table and implemented `check_required_fields()` in `veridoc.verification.completeness`. Emits one finding per absent required field in fixed order, with `high` severity for `invoice_number` and `total`, `medium` severity for `invoice_date` and `currency`, and structured details (`field`).
  - Integrated `check_required_fields(invoice)` first in `VerificationService.verify()`, preventing sparse and empty extractions from clearing vacuously.
  - 12 focused unit and integration tests in `tests/test_verification_completeness.py` covering the declared field table, complete invoices, each missing field, multiple missing fields, empty extractions, input immutability, `VerificationService` integration, and verdict derivation.

- Phase 32 extraction uncertainty verification (`extraction_uncertainty`):
  - Architecture Decision Record 0038 documenting extraction uncertainty semantics, model perceptual ambiguity reporting, straight-through processing risks with obscured fields, and human-in-the-loop review routing.
  - `extraction_uncertainty` added to the `FindingType` literal union in `veridoc.verification.models` with `severity="medium"`.
  - Implemented `check_extraction_uncertainties()` pure function in `veridoc.verification.uncertainties` evaluating `invoice.uncertainties`. Emits one `medium`-severity finding per declared uncertainty with structured details (`field`, `reason`, `uncertainty_index`), tailored explanations distinguishing field-level versus general document ambiguities, and safe `[]` exclusion for invoices without uncertainties.
  - Integrated `check_extraction_uncertainties(invoice)` into `VerificationService.verify()`, routing violating invoices with declared perceptual ambiguities to `review_required`.
  - 8 focused unit and integration tests in `tests/test_verification_uncertainties.py` covering empty uncertainties, default invoices, single field-specific uncertainty, single general document uncertainty, multiple uncertainties preserving order and index, input invoice immutability, `VerificationService` integration, and verdict derivation.

- Phase 31 document type verification (`unsupported_document_type`):
  - Architecture Decision Record 0037 documenting document classification invariants, purchase order inversion risks, duplicate disbursement prevention, and non-invoice instrument isolation.
  - `unsupported_document_type` added to the `FindingType` literal union in `veridoc.verification.models` with `severity="high"`.
  - Implemented `check_document_type()` pure function in `veridoc.verification.document_type` evaluating `invoice.document_type == "invoice"`. Emits a `high`-severity finding with tailored explanations and structured details (`document_type`) for `"purchase_order"` and `"unknown"` classifications, while safely returning `[]` for genuine `"invoice"` documents.
  - Integrated `check_document_type(invoice)` into `VerificationService.verify()`, routing violating non-invoice documents to `review_required` with `highest_severity="high"`.
  - 8 focused unit and integration tests in `tests/test_verification_document_type.py` covering valid invoices, fully populated invoices, purchase orders, unknown documents, purchase orders with balanced amounts, input invoice immutability, `VerificationService` integration, and verdict derivation.

- Phase 30 excessive credit window and due date bound verification (`excessive_due_date_window`):
  - Architecture Decision Record 0036 documenting commercial credit window boundaries, vision/OCR year hallucination risks, warranty misextractions, and multi-year zombie liability detection.
  - `excessive_due_date_window` added to the `FindingType` literal union in `veridoc.verification.models` with `severity="medium"`.
  - Established `MAXIMUM_CREDIT_WINDOW_DAYS: Final[int] = 365` in `veridoc.verification.due_date_bounds`.
  - Implemented `check_excessive_due_date_window()` in `veridoc.verification.due_date_bounds` evaluating `(due_date - invoice_date).days > 365`. Emits a `medium`-severity finding with structured details (`credit_window_days`, `max_allowed_days`, `invoice_date`, `due_date`) while safely returning `[]` on absent dates, inverted dates, and standard trade credit terms.
  - Integrated `check_excessive_due_date_window(invoice)` into `VerificationService.verify()`, routing violating invoices to `review_required`.
  - 10 focused unit and integration tests in `tests/test_verification_due_date_bounds.py` covering absent dates, inverted dates, immediate terms (Net 0), standard credit windows (Net 15 through Net 360), boundary conditions (365 and 366 days), multi-year OCR hallucinations, invoice immutability, `VerificationService` integration, and verdict derivation.

- Phase 29 CI quality gate restoration & tracked whitespace hygiene:
  - Remediated trailing blank line whitespace violations in tracked Markdown documentation (`docs/PROGRESS.md`) to resolve failures in the `git diff --check` CI workflow step.
  - Added `test_tracked_files_have_no_whitespace_errors` to `tests/test_documentation.py` executing `git diff --check` on the empty-tree boundary, preventing whitespace regressions from passing local test runs.
  - Verified 100% green CI parity locally across all formatting, linting, type-checking, test coverage, package builds, twine validation, and isolated wheel/sdist smoke installations.

- Phase 28 payment terms and due date consistency verification (`payment_terms_due_date_mismatch`):
  - Architecture Decision Record 0035 documenting payment term acceleration risks, unauthorized cash flow demands, due date calculation errors, extraction artifacts, weekend business-day roll normalization, and deterministic cross-field verification invariants.
  - `payment_terms_due_date_mismatch` added to the `FindingType` literal union in `veridoc.verification.models`.
  - Implemented `parse_payment_terms_days()` in `veridoc.verification.payment_terms` supporting standard net terms (`Net 30`, `30 days net`, `N/30`), cash discount net maturity terms (`2/10 Net 30`, `1/10, net 30`), and immediate terms (`Due on receipt`, `COD`, `Net 0`), returning integer credit days or `None` for unrecognized text.
  - Implemented `check_payment_terms_due_date()` in `veridoc.verification.payment_terms` evaluating `due_date` against `invoice_date + timedelta(days=terms_days)`. Normalizes Saturday and Sunday maturity dates that roll to Monday (+2 and +1 day respectively). Accelerated due dates (`due_date < expected_due_date`) emit `high`-severity findings to intercept premature payment demands; extended due dates (`due_date > expected_due_date`) emit `medium`-severity findings for calendar or extraction discrepancies. Structured details capture `payment_terms`, `terms_days`, `expected_due_date`, `observed_due_date`, `discrepancy_days`, and `is_accelerated`.
  - `VerificationService.verify()` calls `check_payment_terms_due_date(invoice)`, automatically incorporating payment terms consistency findings into verification results and routing violating invoices to `review_required`.
  - 18 focused tests in `tests/test_verification_payment_terms.py` covering absent and unparseable fields, standard net terms, cash discount terms, immediate terms, Saturday and Sunday business-day rolls, 1-day and multi-day accelerated terms, 1-day and multi-day extended terms, immediate term violations, input invoice immutability, `VerificationService` integration, and verdict derivation.

- Phase 27 invoice arithmetic tolerances and fractional rounding bounds (`rounding_discrepancy`):
  - Architecture Decision Record 0034 documenting commercial rounding variance risks, line-item half-up rounding accumulation, fractional unit prices, fractional sales taxes, and omitted discount/tax handling.
  - `rounding_discrepancy` added to the `FindingType` literal union in `veridoc.verification.models` with `severity="low"`.
  - Established `DEFAULT_ROUNDING_TOLERANCE = Decimal("0.02")` in `veridoc.verification.arithmetic`.
  - Updated `check_invoice_total()` to support `rounding_tolerance`, classifying variances `<= 0.02` as `rounding_discrepancy` with structured details (`discrepancy`, `tolerance`, `component`, `currency`) while retaining `high`-severity `invoice_total_mismatch` for material errors `> 0.02`. Normalized omitted `discount` to `Decimal(0)` when `tax` is present and omitted `tax` to `Decimal(0)` when `discount` is present, avoiding false passes on undiscounted invoices.
  - Updated `check_line_item_amounts()` to evaluate `abs(quantity * unit_price - total_price) <= rounding_tolerance`, emitting `low`-severity `rounding_discrepancy` for penny rounding differences and `high`-severity `line_item_amount_mismatch` for material calculation errors.
  - Updated `check_line_items_subtotal()` to evaluate `abs(sum(line_item.total_price) - subtotal) <= rounding_tolerance`, emitting `low`-severity `rounding_discrepancy` for rounding variances and `high`-severity `line_items_subtotal_mismatch` for material calculation errors.
  - Exported `DEFAULT_ROUNDING_TOLERANCE`, `check_arithmetic`, `check_invoice_dates`, `check_invoice_total`, `check_line_item_amounts`, and `check_line_items_subtotal` as public deterministic functions with full backward-compatible private aliases.
  - 19 new tests in `tests/test_verification_arithmetic.py` (22 total) covering exact equality, fractional rounding discrepancies at tolerance boundaries, material calculation errors, custom tolerance parameters, omitted field defaults, multiple simultaneous rounding discrepancies, input immutability, `VerificationService` integration, and verdict derivation.

- Phase 26 invoice header monetary bounds (`non_positive_subtotal`, `negative_tax`, and `invalid_discount`):
  - Architecture Decision Record 0033 documenting invoice header monetary risks, subtotal extraction anomalies and credit offsets, negative tax deductions, negative discount surcharges, and discounts exceeding the pre-tax subtotal.
  - `non_positive_subtotal`, `negative_tax`, and `invalid_discount` added to the `FindingType` literal union in `veridoc.verification.models`.
  - `check_non_positive_subtotal()`, `check_negative_tax()`, `check_invalid_discount()`, and composite `check_header_amounts()` pure functions in `veridoc.verification.header_amounts`. Negative subtotals produce `high`-severity findings (`subtotal < 0`), zero subtotals produce `medium`-severity findings (`subtotal == 0`), negative taxes produce `high`-severity findings (`tax < 0`), negative discounts produce `high`-severity findings (`discount < 0`), and discounts exceeding positive subtotals produce `high`-severity findings (`discount > subtotal`).
  - `VerificationService.verify()` calls `check_header_amounts`, adding header amount findings to verification results and routing violating invoices to `review_required`.
  - 41 focused tests in `tests/test_verification_header_amounts.py` covering absent fields, positive subtotals, zero subtotals, negative subtotals across scales and zero representations, zero taxes, positive taxes, negative taxes, zero discounts, positive discounts, negative discounts, discounts exceeding subtotals, multiple simultaneous header violations, input immutability, `VerificationService` integration, verdict derivation, and deterministic explanation rendering.

- Phase 25 non-positive line item detection:
  - Architecture Decision Record 0032 documenting non-positive line item risks, unauthorized credit lines and rebates embedded in invoices, tax calculation distortions, zero-dollar promotional vouchers, and OCR minus-sign extraction artifacts.
  - `non_positive_line_item` added to the `FindingType` literal union in `veridoc.verification.models`.
  - `check_non_positive_line_items()` pure function in `veridoc.verification.line_item_amounts` identifying zero and negative line item quantities, unit prices, and total amounts, producing `high`-severity findings if any observed field is negative (`< 0`) and `medium`-severity findings if all observed fields are zero (`== 0`), with structured details including line item index, product identifier, description, and offending field values.
  - `VerificationService.verify()` calls `check_non_positive_line_items`, adding non-positive line item findings to verification results and driving the processing verdict to `review_required`.
  - 27 focused tests in `tests/test_verification_line_item_amounts.py` covering empty line item lists, strictly positive line items, missing optional fields (None), negative total prices, zero total prices, negative quantities, zero quantities, negative unit prices, zero unit prices, multiple non-positive fields, mixed negative and zero values, label construction fallbacks, multiple line items with mixed signs, decimal zero representations, input invoice immutability, service integration, and verdict derivation.

- Phase 24 non-positive invoice total detection:
  - Architecture Decision Record 0031 documenting non-positive invoice total risks, credit notes misclassified as invoices, zero-dollar voucher anomalies, debit manipulation, and OCR extraction failures.
  - `non_positive_invoice_total` added to the `FindingType` literal union in `veridoc.verification.models`.
  - `check_non_positive_invoice_total()` pure function in `veridoc.verification.invoice_totals` identifying zero and negative totals, producing `high`-severity findings for negative totals (`total < 0`) and `medium`-severity findings for zero totals (`total == 0`), with structured details and currency preservation.
  - `VerificationService.verify()` calls `check_non_positive_invoice_total`, adding non-positive total findings to verification results and driving the processing verdict to `review_required`.
  - 28 focused tests in `tests/test_verification_invoice_totals.py` covering absent totals, positive totals, minimal positive, zero totals across representations (standard, integer, multi-decimal, Decimal), negative totals across scales (standard, minimal, large), currency preservation, negative zero, PO/date/line-item independence, immutability, service integration, and processing verdict derivation.
- Phase 23 duplicate line item detection:
  - Architecture Decision Record 0030 documenting intra-invoice duplicate line item risks, double-billing fraud, data entry repetition, and OCR table extraction artifacts.
  - `duplicate_line_item` added to the `FindingType` literal union in `veridoc.verification.models`.
  - `check_duplicate_line_items()` pure function in `veridoc.verification.duplicate_line_items` identifying repeated product identifiers and descriptions via `line_item_key`, producing `high`-severity findings for exact duplicates (identical quantity and unit price) and `medium`-severity findings for partial duplicates (differing quantity or unit price).
  - `VerificationService.verify()` calls `check_duplicate_line_items`, adding duplicate line item findings to verification results and routing affected invoices to human review.
  - 21 focused tests in `tests/test_verification_duplicate_line_items.py` covering empty/single lines, distinct lines, missing identifiers, exact matches (product ID, description), casing/whitespace normalization, partial matches (differing quantity, differing unit price, missing values), triple duplicates, multiple groups, interleaved lines, immutability, service integration, and verdict derivation.
- Phase 22 future invoice date detection:
  - Architecture Decision Record 0029 documenting the post-dated fraud model,
    accounting cutoff evasion, tax input invalidity, and date extraction error patterns.
  - `future_invoice_date` added to the `FindingType` literal union in
    `veridoc.verification.models`.
  - `check_future_invoice_date()` pure function in `veridoc.verification.future_dates`
    returning a `medium`-severity `future_invoice_date` finding for invoices whose
    `invoice_date` is strictly after the reference date (`invoice_date > today`),
    with singular/plural day formatting and injectable reference date.
  - `VerificationService.verify()` calls `check_future_invoice_date` alongside
    `check_invoice_staleness`, adding future date findings to verification results
    and driving the processing verdict to `review_required`.
  - 19 focused tests in `tests/test_verification_future_dates.py` covering all
    non-triggering paths (absent date, today, past dates), triggering paths
    (tomorrow, far future, singular/plural day formatting, total independence,
    PO independence), immutability, default and explicit reference dates, service
    integration, and processing verdict derivation.
- Phase 21 stale invoice detection:
  - Architecture Decision Record 0028 documenting the fraud model, exclusion
    rationale for PO-anchored and zero-total invoices, and the 90-day threshold.
  - `stale_invoice` added to the `FindingType` literal union in
    `veridoc.verification.models`.
  - `check_invoice_staleness()` pure function in `veridoc.verification.staleness`
    returning a `medium`-severity `stale_invoice` finding for invoices whose
    `invoice_date` is more than 90 days before the reference date, with no
    purchase-order reference and a positive total.  The reference date is
    injectable for deterministic testing.
  - `VerificationService.verify()` calls `check_invoice_staleness` after
    `check_arithmetic`, adding staleness findings to every verification result.
  - 21 focused tests in `tests/test_verification_staleness.py` covering all
    exclusion paths, triggering paths, boundary conditions, PO suppression
    variants, Decimal accuracy, immutability, and default reference-date behavior.
- Phase 20 review operator inspection, console filtering, and session lifecycle:
  - Bounded review session summary and page schemas (`ReviewSessionSummary`, `SessionPage`) and session management protocol operations (`list_sessions`, `revoke_actor_sessions`, `prune_sessions`) on `ReviewSessionStore`.
  - SQLite review repository implementation for session querying, actor bulk revocation, and timestamp-based session pruning.
  - Review CLI commands `veridoc-review cases list` (with `--status`, `--assignee-id`, `--offset`, `--limit`) and `veridoc-review cases get` (`--case-id`) for operator-side case inspection.
  - Review CLI commands `veridoc-review sessions list` (with `--actor-id`, `--active-only`, `--offset`, `--limit`), `veridoc-review sessions revoke` (supporting `--digest` or `--actor-id`), and `veridoc-review sessions prune` (`--older-than-days`).
  - Automated session pruning in `veridoc-backup` deployment maintenance via `--session-retention-days` (default 7 days).
  - Review console (`/review/console`) status dropdown and assignee filter inputs with query parameter binding, offset reset, and strict DOM text-node rendering (preserving `innerHTML` prohibition).
- Phase 19 reference CLI record completion:
  - `veridoc-reference invoices add/update/delete` and `purchase-orders
    add/update/delete` commands creating, replacing, and removing records
    from bounded JSON files with safe errors and conflict reporting.
  - Audit-trail entries for every CLI mutation carrying generated request
    identifiers, including the previously unaudited vendor delete path.
- Phase 18 operator surface completion:
  - `veridoc-reference vendors add --input` and `vendors update
    --record-id --input` commands creating and replacing vendor master
    records from bounded JSON files with safe errors, conflict
    reporting, and audit-trail entries.
  - Audit entries for the existing `vendors delete` command, which now
    carries a generated request identifier like every other mutation.
  - Previous/next pagination for the review console case list over the
    existing bounded offset/limit listing.
- Phase 17 reference-data audit trail for administration mutations:
  - Architecture Decision Record 0027 documenting the append-only entry
    schema, shared-token attribution limits, and in-transaction atomicity.
  - Forward-only migration 6 creating the `admin_audit_log` table with
    record and timestamp lookup indexes, plus schema and maintenance
    validation for its rows.
  - Bounded audit entry/page models and repository record/list operations
    on the administration protocol, implemented by the SQLite adapter.
  - Request-scoped audit contexts on every invoice, purchase-order, and
    vendor create, update, delete, and applied import, writing one entry
    per record with the calling request's correlation ID and canonical
    before/after images inside the mutation transaction.
  - `veridoc-reference audit-log` read command with bounded filters and
    pagination.
- Phase 16 reconciliation precision (one-sided PO ceilings and normalized
  duplicates):
  - Architecture Decision Record 0026 documenting the fraud-model reasoning
    for authorization ceilings and invoice-number normalization bounds.
  - Canonical invoice-number normalization (NFKC, dash-folding, whitespace
    removal, casefold) with duplicate detection over the normalized vendor
    history, keeping the `duplicate_invoice_number` finding type.
  - One-sided purchase-order total and line-quantity rules flagging only
    invoiced amounts above the authorized values; unit prices stay exact.
  - Cumulative purchase-order ceiling over the loaded vendor history
    catching split over-billing, without new repository methods.
  - Single history load shared by duplicate, history, and ceiling checks in
    the verification service.
- Phase 15 auditor evidence export for review cases:
  - Architecture Decision Record 0025 documenting the digest-bound bundle
    format, offline verification semantics, and auditor handling bounds.
  - `veridoc.review.evidence` domain module building canonical bundles from
    case detail and verifying them offline (snapshot digest, event-chain
    continuity, transition legality, bundle digest) with typed safe errors.
  - Authenticated `GET /review/cases/{case_id}/evidence` route mirroring the
    case-detail authorization and not-found contract.
  - `veridoc-review export` and `veridoc-review verify-bundle` maintenance
    subcommands with safe exit codes.
  - Console evidence-bundle download control rendered with DOM text nodes
    only.
  - Tamper-evident, route, CLI, console-markup, distribution, and smoke
    coverage for the new module and route.
- Phase 13 evaluation remediation through corpus expansion:
  - Architecture Decision Record 0024 documenting the deterministic corpus
    construction method and exact slice-balance rationale.
  - Page-count (`single`/`multi`) slice bucketing in the deterministic
    evaluation runner, matching the fourth dimension the preregistered
    protocol already requires.
  - Seventeen new synthetic benchmark documents with complete ground truth:
    eight `eng`/`clean`/`standard` invoices and nine `ara`/`noisy`/`dense`
    invoices, each with varied fictional vendors, numbers, dates, amounts,
    and line items, including intentional total mismatches expecting
    `invoice_total_mismatch` with `review_required` verdicts.
  - `veridoc-synthetic-benchmark-v2` manifest with SHA-256 digests,
    synthetic license and provenance records, and exactly 10 samples per
    language, quality, layout, and page-count slice value.
  - Corpus validity tests proving slice minimums, ground-truth arithmetic
    self-consistency, transcript coverage, manifest integrity, and ingestion
    processability of every document.
  - Committed deterministic construction script
    (`tests/fixtures/corpus/make_corpus_v2.py`) and fixture-guide corpus
    rules; re-running it yields byte-identical files.
  - Runbook procedure for the Tesseract-measured re-run that converts the
    remediation corpus into an updated readiness decision.
- Phase 12 authoritative vendor registry, entity resolution, and bank reconciliation:
  - Architecture Decision Records 0021-0023 documenting vendor master schema, cascading multi-attribute entity resolution, and deterministic remit-to bank account/tax ID reconciliation rules.
  - Strict vendor master domain schemas (`veridoc.vendors.models`) for `VendorEntity`, `VendorBankAccount`, `VendorTaxId`, `VendorResolutionResult`, and `VendorMatchConfidence`.
  - SQLite Migration 5 establishing `vendors`, `vendor_aliases`, `vendor_bank_accounts`, and `vendor_tax_ids` tables with unique indexes, foreign key constraints, and schema validation.
  - Vendor repository protocol `VendorRepository` and SQLite persistence implementation in `veridoc.persistence.sqlite`.
  - Deterministic cascading entity resolution engine (`veridoc.vendors.resolution.resolve_vendor`) matching across tax IDs, bank accounts, canonical keys, aliases, and bounded token similarity (>= 0.85).
  - Deterministic verification rules in `veridoc.verification.vendor_rules` for `unregistered_vendor`, `suspended_vendor`, `vendor_bank_account_mismatch`, and `vendor_tax_id_mismatch`.
  - Integration of `vendor_resolution` into `ProcessingResult`, processing graph, and service.
  - Authenticated reference-data administration API (`POST/GET/PUT/DELETE /admin/reference-data/vendors`) and batch JSON import support.
  - `veridoc-reference vendors` CLI subcommands (`list`, `get`, `delete`).
  - Authenticated review console integration displaying vendor resolution badges and bank account mismatch warnings safely without `innerHTML`.
- Phase 11 evaluation, performance, and production-readiness decision:
  - Architecture Decision Records 0018-0020 documenting the preregistered evaluation protocol, observable provider identity capture with drift triggers, and corpus manifest governance.
  - Strict evaluation domain schemas (`veridoc.evaluation.models`) for corpus manifests, test slice definitions, evaluation runs, slice summaries, and decision reports.
  - Versioned corpus manifest validator (`veridoc.evaluation.manifest`) enforcing SHA-256 integrity, path safety, and license/provenance policies without committing sensitive documents.
  - Slice-level metrics for OCR character and word error rates (CER/WER) in `veridoc.evaluation.metrics.ocr`.
  - Field-level extraction exact-match, normalized token F1, and evidence grounding metrics in `veridoc.evaluation.metrics.extraction`.
  - Verification rule confusion matrices (TPR/TNR/FPR/FNR) and verdict concordance metrics in `veridoc.evaluation.metrics.verification`.
  - Explanation guardrail violation, fallback necessity, and factual fidelity metrics in `veridoc.evaluation.metrics.explanation`.
  - Runtime artifact and provider identity capture (`veridoc.evaluation.identity`) tracking git commit, dependencies, OCR assets, and LLM parameters with hard/soft drift classification.
  - Deterministic evaluation runner (`veridoc.evaluation.runner`) calculating slice performance and Wilson score confidence intervals (95% confidence) for sample uncertainty.
  - Decision evaluator (`veridoc.evaluation.decision`) mapping observed slice metrics against preregistered thresholds to yield `go`, `conditional_go`, or `no_go` decision reports.
  - Maintenance and benchmark CLI `veridoc-evaluate` supporting `run`, `benchmark`, and `check-drift` operations.
  - Preregistered evaluation protocol in `docs/evaluation-protocol.md` and baseline synthetic benchmark decision report in `docs/evaluation-report.md`.
  - Synthetic evaluation corpus benchmark fixtures in `tests/fixtures/corpus/`.
- Phase 10 deployment and operational security hardening:
  - Reproducible container packaging (`Dockerfile`, non-root user `veridoc` UID 10001, pinned Debian base `python:3.12.12-slim-bookworm`, multi-language `tesseract-ocr-eng` and `tesseract-ocr-ara` trained data).
  - Runtime secret injection via `scripts/entrypoint.sh` avoiding credential persistence in images or diagnostics (ADR 0014).
  - Environment-specific operations, deployment, and incident runbook in `docs/runbook.md`.
  - Deployment readiness probe `GET /ready` verifying OCR executable, configured language assets in `TESSDATA_PREFIX` (`eng` and `ara`), and database schemas for both reference and review stores (ADR 0017).
  - Operational-only telemetry registry and structured, redacted JSON export at `GET /metrics` (ADR 0016, ADR 0017).
  - Deployment rate limiting (`RateLimiter`) and request concurrency limiting (`ConcurrencyLimiter`) middleware with safe 429 and 503 error responses.
  - Pre-decode upload scanning and encrypted quarantine storage abstraction (`QuarantineStore`, `ClamAVScannerStub`, `ScanStatus`) isolating suspicious files before parsing (ADR 0012, ADR 0016).
  - Automated deployment maintenance and backup CLI `veridoc-backup` with retention policy preserving the 2 most recent verified backups per store and automatic disposal of expired quarantine records (ADR 0015).
  - Architecture Decision Records 0011-0017 documenting containerization, threat modeling, local identity with proxy TLS, secret injection, encrypted storage, upload scanning, and operational telemetry.
  - Container build step in `.github/workflows/ci.yml`.
- A per-actor authenticated, persistent review workflow (Phase 9): session
  cookies (`HttpOnly`/`Secure`/`SameSite=Strict`), double-submit CSRF and
  exact-origin protection, and two roles (`reviewer`, `review_admin`).
- Immutable, schema-versioned, digest-verified per-case processing snapshots
  with an append-only, ordered event history, in a dedicated review SQLite
  store independent of reference-data persistence.
- `POST /review/cases`, running the same processing pipeline as `/process`
  and atomically persisting its result as a new case's initial snapshot and
  event.
- Bounded, filtered case listing and detail routes
  (`GET /review/cases`, `GET /review/cases/{case_id}`).
- Claim/assign/reassign, escalate, and terminal-decision mutation routes,
  each guarded by an `expected_version` optimistic-concurrency check and an
  `Idempotency-Key`; a reassignment requires a non-empty reason.
- A build-free authenticated review console at `GET /review/console`
  rendering login, the case list, per-case evidence, the event timeline, and
  every action entirely through DOM text nodes, never `innerHTML`.
- Numbered forward-only review-store migrations, structural schema
  validation, and a `veridoc-review` online-backup/stopped-service-restore
  maintenance entry point, mirroring the reference-data tooling
  independently.
- ADRs 0008-0010 recording the actor/session/CSRF design, the immutable
  versioned review-record design, and the deferred automated
  retention/purge decision.
- Detailed, approval-gated implementation plans for candidate Phases 10 and
  11, including entry criteria, atomic delivery order, verification, and exit
  criteria.
- Phase 7 roadmap and explicit approval boundaries for later candidate phases.
- Strict mypy checks for the production package.
- A 90% branch-aware coverage floor, established from a 93.35% baseline.
- GitHub Actions checks for locked sync, audit, lint, format, types, coverage,
  builds, package validation, and separate isolated wheel/source-distribution
  smokes.
- Locked dependency-vulnerability and distribution-metadata tooling.
- Safe wheel and source-distribution content validation.
- Bearer-authenticated invoice and purchase-order reference-data administration.
- Strict provenance/retention schemas and bounded paginated CRUD endpoints.
- Atomic JSON imports with reject, skip, replace, and dry-run conflict policies.
- Numbered forward-only SQLite migrations with legacy metadata backfill.
- Online SQLite backup and stopped-service validated atomic restore commands.
- A `veridoc-reference` maintenance entry point and Phase 8 focused tests.
- A configurable, validated per-page Tesseract timeout.
- Central SQLite schema-invariant validation shared by repository startup,
  backup, and restore.
- Pytest-enforced local Markdown link and documented test-module inventory
  consistency checks.
- The project now requires the validated uv 0.9.13 toolchain locally and in CI.
- Focused coverage for request-body limits, upload/dependency ordering,
  concurrent migrations, artifact safety, and uniform-history comparisons.

### Changed

- Reference-data administration routes (`/admin/reference-data/*`) now strictly
  enforce local loopback caller origin, returning HTTP 503 `admin_authentication_unavailable`
  to remote clients before inspecting credentials or resolving storage (ADR 0013).
- Distribution validation and smoke testing now require `deployment/maintenance.py`,
  `evaluation/cli.py`, and the `veridoc-backup` and `veridoc-evaluate` console script entry points.
- Typed graph builders, provider inputs, numeric calculations, decoder values,
  SQLite insert identifiers, and request middleware now satisfy the strict gate.
- Package metadata now uses `README.md` as its Markdown long description.
- Reference persistence initializes through the migration ledger and closes all
  SQLite connections explicitly.
- Administration canonicalizes vendor keys consistently across stored records
  and invoice or purchase-order list filters.
- Verification falls back to a usable vendor name when an extracted vendor
  identifier cannot be normalized, preserving repository-backed checks.
- Every repository write path applies the same canonical vendor-key and bounded
  record schema before persisting reference facts.
- Repository reads revalidate stored facts and metadata, mapping malformed or
  noncanonical rows to the safe reference-data availability boundary.
- Fictional PDF fixtures suppress generated trailer IDs for reproducible bytes.
- Distribution validation now requires Phase 8 modules and both console scripts.
- Upload decoding/inspection, OCR, multimodal provider-payload encoding,
  reference-import parsing, and SQLite import work run outside async request
  loops, and validation completes before external service construction.
- Request-scoped extraction and explanation provider clients close
  deterministically after dependency teardown.
- Extraction and explanation provider calls have a bounded 120-second
  application deadline; extraction maps expiry to `extraction_unavailable` and
  explanation expiry or malformed drafts use deterministic fallback guidance.
- Invalid Tesseract language or timeout settings map to the typed, correlated
  `ocr_unavailable` response on every document endpoint.
- First-time migrations and record updates acquire SQLite write locks before
  reading state that governs their writes.
- Already-current repository initialization validates read-only, avoiding a
  needless write reservation during normal requests.
- Repository initialization validates the final schema before committing its
  migration transaction, so rejected upgrades leave the database unchanged.
- Migration 4 adds required unique parent/position indexes for invoice and
  purchase-order line items, enforcing order integrity and serving child reads.
- Compound SQLite reads use one snapshot for coherent pagination and line items
  during concurrent administration writes.
- Administrative pagination offsets are bounded to SQLite's signed 64-bit
  range before query binding.
- Purchase-order reconciliation consumes matching duplicate line references
  one-to-one.
- Historical-total checks require a known invoice currency before selecting
  same-currency reference data.
- Line-item occurrence and statistical checks require a known invoice currency
  before selecting comparable reference data.
- Online backup preserves the live source and the published snapshot at their
  original schema version while validating a disposable migrated copy.
- Backup and restore validation copies commit migrations only after the final
  structural schema validator succeeds in the same transaction.
- Ruff targets Python 3.12 explicitly; pytest rejects unknown configuration and
  markers; CI scans tracked whitespace and verifies critical installed routes,
  entry points, and version parity.
- CI pins the checkout action by full release SHA, disables persisted checkout
  credentials, and pins the validated uv CLI version.
- Extracted the shared OCR/extraction/processing dependency composition and
  the validated-upload dependency into `veridoc.processing.dependencies` and
  `veridoc.ingestion.dependencies`, so `/process` and the new review routes
  compose the identical dependency graph instead of each maintaining its own.
- Distribution validation now also requires the Phase 9 review router and
  console-page modules and the `veridoc-review` console script; the
  installed-distribution smoke check now recursively discovers routes
  registered through `include_router`, including through an opaque wrapper
  some Starlette versions use, rather than only reading top-level routes.

### Fixed

- Review idempotency digests are bound to the target case, creation retries are
  resolved before processing runs again, mutation events retain their key, and
  every replay returns the originally recorded case version rather than later
  case state.
- `app.py` retained dead-code duplicate copies of the OCR/extraction
  dependency functions after they were extracted into
  `veridoc.processing.dependencies`; the duplicates silently shadowed the
  imports of the same name, so `/process`, `/ocr`, and `/extract` were
  quietly resolving a second, divergent copy of the dependency graph instead
  of the shared one the review routes use. Removed the duplicates.

### Security

- Administration validates a 32-256 character local token and compares
  fixed-length credential digests in constant time before resolving the
  reference database.
- Administration create/update JSON bodies and raw imports are limited to 1 MiB
  before parsing; imports allow 500 records and 200 line items per record.
- Request-validation responses use the generic safe `invalid_request` envelope
  without echoing submitted fields or values.
- Backup and restore reject incomplete current schemas and replace destinations
  only after structural and persisted-row semantic checks succeed.
- Document/import multipart bodies are bounded before parsing, including under
  ASGI mounts or root paths; PDFs have a cumulative raster-pixel limit;
  normalized vision inputs enforce an aggregate byte limit during PNG encoding;
  Tesseract execution is time-bounded; malformed OCR engine results use the
  safe processing error; and invalid OCR confidence values are excluded from
  aggregates.
- PDF open, page-decoding, and geometry failures use the safe malformed-document
  response and still close the decoder document.
- Extracted decimals are bounded before arithmetic, while evidence pages and OCR
  spans must be grounded in the current request before verification.
- Unexpected server failures retain safe request correlation, provider keys are
  redacted from settings representations, and artifact checks reject Windows
  drive/backslash paths, colliding names, links, and special archive members.
- Backup and restore validate foreign-key integrity and schema constraints,
  including declared column types, reject triggers and semantically invalid
  facts or metadata, and refuse WAL, SHM, or rollback-journal destination
  sidecars; restore also refuses those sidecars beside its source backup; and
  neither operation may write to a source-sidecar path.
- Backup and restore open validated source databases in no-create mode, so a
  source removed concurrently cannot be recreated empty or replace good data.
- Review actor credentials are compared against stored digests with a
  constant-time scan over every configured actor that does not short-circuit
  on the first match, so response timing does not reveal which actor (if
  any) a presented credential belongs to.
- Every review mutation resolves session, CSRF, and origin dependencies
  before any repository or processing dependency, so a rejected request
  never causes an untrusted document to reach OCR, extraction, the
  reference database, or a review-store write.
- Review login credentials and mutation CSRF/origin checks now fail before
  review storage resolves; missing session cookies also short-circuit protected
  reads and logout. The console clears the credential field after every login
  attempt.
- Review assignment, escalation, and decision JSON bodies are bounded to 32 KiB
  before parsing or authentication, including streamed requests.
- Review configuration rejects non-origin URL variants and database hard-link
  aliases, while schema and maintenance validation now verify exact columns,
  query indexes, event transitions, current assignees, idempotency rows, and
  session rows.
- Reference schema validation requires exact managed columns and both invoice
  lookup indexes; both stores reject unexpected unique indexes that could
  change valid-write behavior.
- Review case creator/timestamps must agree with their event chain, event times
  cannot move backward, and maintenance binds every idempotency row to its
  exact result event before publishing a backup or restored database.
- Request completion logs use static route templates or an `<unmatched>` marker,
  so concrete case identifiers and raw unknown paths never enter the log.
- A losing writer in a review idempotency-key or optimistic-version race has
  its partial writes rolled back before the request is resolved as a safe
  replay or a genuine conflict, so no orphaned duplicate case or event row
  can survive a race.
- No review session token, CSRF token, or actor credential is ever returned
  in a response body, embedded in rendered HTML, or logged.

## [0.1.0] - 2026-08-02

### Added

- Bounded PDF, PNG, and JPEG ingestion with ephemeral temporary storage.
- Replaceable Tesseract OCR with typed page results.
- Typed OpenAI Responses extraction with page-level evidence and uncertainty.
- SQLite-backed reference data behind a repository protocol.
- Deterministic arithmetic, purchase-order, duplicate, historical, and
  line-item verification findings.
- Evidence-grounded explanation with guarded provider proposals and a
  deterministic fallback.
- Complete OCR-to-verdict processing graph, `POST /process`, and stateless local
  `GET /review` interface.
- Safe request correlation, metadata-only logging, synthetic fixtures, and the
  Phase 0 through Phase 6 documentation set.
