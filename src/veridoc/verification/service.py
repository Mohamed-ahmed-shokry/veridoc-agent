"""API-neutral composition of Phase 3 verification checks."""

from __future__ import annotations

from datetime import date
from typing import cast

from veridoc.extraction.models import InvoiceExtraction
from veridoc.persistence.protocol import InvoiceRepository
from veridoc.vendors.protocol import VendorRepository
from veridoc.verification.arithmetic import check_arithmetic
from veridoc.verification.bank_account import check_bank_account_checksum
from veridoc.verification.completeness import check_required_fields
from veridoc.verification.confidence import check_confidence_thresholds
from veridoc.verification.country_consistency import (
    check_tax_id_bank_country_consistency,
)
from veridoc.verification.currency import check_currency_code
from veridoc.verification.document_type import check_document_type
from veridoc.verification.due_date_bounds import check_excessive_due_date_window
from veridoc.verification.duplicate_line_items import check_duplicate_line_items
from veridoc.verification.evidence_grounding import check_evidence_grounding
from veridoc.verification.field_history import (
    check_historical_credit_window,
    check_historical_currency,
    check_historical_discount_rate,
    check_historical_purchase_order_presence,
    check_historical_tax_rate,
    check_payment_terms,
)
from veridoc.verification.future_dates import check_future_invoice_date
from veridoc.verification.header_amounts import check_header_amounts
from veridoc.verification.history import check_historical_total
from veridoc.verification.invoice_number import check_invoice_number_format
from veridoc.verification.invoice_totals import check_non_positive_invoice_total
from veridoc.verification.line_item_amounts import check_non_positive_line_items
from veridoc.verification.line_item_completeness import check_line_item_completeness
from veridoc.verification.line_items import (
    check_line_item_occurrence,
    check_line_item_statistics,
)
from veridoc.verification.models import VerificationFinding, VerificationResult
from veridoc.verification.payment_terms import check_payment_terms_due_date
from veridoc.verification.purchase_order_number import (
    check_purchase_order_number_format,
)
from veridoc.verification.purchase_orders import (
    check_purchase_order,
    check_purchase_order_ceiling,
)
from veridoc.verification.repository_checks import (
    check_duplicate_invoice_number,
    check_potential_duplicate_invoice,
)
from veridoc.verification.staleness import check_invoice_staleness
from veridoc.verification.tax_bounds import check_excessive_tax
from veridoc.verification.tax_id import check_tax_id_format
from veridoc.verification.uncertainties import check_extraction_uncertainties
from veridoc.verification.vendor_rules import check_vendor_registry
from veridoc.verification.vendors import vendor_key_for


class VerificationService:
    """Run deterministic verification without coupling to a delivery boundary."""

    def __init__(
        self,
        repository: InvoiceRepository,
        vendor_repository: VendorRepository | None = None,
    ) -> None:
        self._repository = repository
        self._vendor_repository: VendorRepository | None = (
            vendor_repository
            if vendor_repository is not None
            else (
                cast(VendorRepository, repository)
                if hasattr(repository, "get_vendor_by_id")
                else None
            )
        )

    def verify(
        self,
        invoice: InvoiceExtraction,
        reference_date: date | None = None,
    ) -> VerificationResult:
        """Return all applicable deterministic findings for one invoice."""
        findings = check_required_fields(invoice)
        findings.extend(check_invoice_number_format(invoice))
        findings.extend(check_purchase_order_number_format(invoice))
        findings.extend(check_line_item_completeness(invoice))
        findings.extend(check_bank_account_checksum(invoice))
        findings.extend(check_tax_id_format(invoice))
        findings.extend(check_tax_id_bank_country_consistency(invoice))
        findings.extend(check_currency_code(invoice))
        findings.extend(check_arithmetic(invoice))
        findings.extend(check_non_positive_invoice_total(invoice))
        findings.extend(check_non_positive_line_items(invoice))
        findings.extend(check_header_amounts(invoice))
        findings.extend(check_excessive_tax(invoice))
        findings.extend(check_duplicate_line_items(invoice))
        findings.extend(check_invoice_staleness(invoice, reference_date=reference_date))
        findings.extend(
            check_future_invoice_date(invoice, reference_date=reference_date)
        )
        findings.extend(check_payment_terms_due_date(invoice))
        findings.extend(check_excessive_due_date_window(invoice))
        findings.extend(check_document_type(invoice))
        findings.extend(check_extraction_uncertainties(invoice))
        findings.extend(check_confidence_thresholds(invoice))
        findings.extend(check_evidence_grounding(invoice))
        vendor_key = vendor_key_for(invoice)
        history = (
            self._repository.list_vendor_invoices(vendor_key)
            if vendor_key is not None
            else []
        )
        findings.extend(check_duplicate_invoice_number(invoice, history))
        findings.extend(check_potential_duplicate_invoice(invoice, history))
        findings.extend(check_purchase_order(invoice, self._repository))

        vendor_findings, resolution = check_vendor_registry(
            invoice, self._vendor_repository
        )
        findings.extend(vendor_findings)

        if vendor_key is None:
            findings.extend(_missing_vendor_history_finding(invoice))
            return VerificationResult(findings=findings, vendor_resolution=resolution)

        findings.extend(check_historical_currency(invoice, history))
        findings.extend(check_historical_tax_rate(invoice, history))
        findings.extend(check_historical_discount_rate(invoice, history))
        findings.extend(check_historical_total(invoice, history))
        findings.extend(check_line_item_occurrence(invoice, history))
        findings.extend(check_line_item_statistics(invoice, history))
        findings.extend(check_payment_terms(invoice, history))
        findings.extend(check_historical_credit_window(invoice, history))
        findings.extend(check_historical_purchase_order_presence(invoice, history))
        findings.extend(
            check_purchase_order_ceiling(invoice, self._repository, history)
        )
        return VerificationResult(findings=findings, vendor_resolution=resolution)


def _missing_vendor_history_finding(
    invoice: InvoiceExtraction,
) -> list[VerificationFinding]:
    if (
        invoice.total is None
        and not invoice.line_items
        and invoice.payment_terms is None
    ):
        return []
    return [
        VerificationFinding(
            finding_type="insufficient_history",
            severity="info",
            explanation="Vendor identity is absent, so vendor-history comparisons cannot run.",
            comparison_source="vendor_history",
            deterministic_rule="vendor_identifier or vendor_name is required",
            details={"metric": "vendor_history"},
        )
    ]
