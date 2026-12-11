"""Purchase-order reconciliation tests using synthetic reference data."""

from veridoc.extraction.models import InvoiceExtraction, InvoiceLineItem
from veridoc.verification.purchase_orders import (
    check_purchase_order,
    check_purchase_order_ceiling,
)
from veridoc.verification.references import (
    HistoricalInvoice,
    PurchaseOrder,
    ReferenceLineItem,
)


class PurchaseOrderRepository:
    """Minimal synthetic purchase-order lookup for reconciliation tests."""

    def get_purchase_order(
        self, vendor_key: str, purchase_order_number: str
    ) -> PurchaseOrder | None:
        if (vendor_key, purchase_order_number) == ("fictional-supplies", "PO-001"):
            return PurchaseOrder(
                vendor_key=vendor_key,
                purchase_order_number=purchase_order_number,
                currency="USD",
                total="7200.00",
            )
        if (vendor_key, purchase_order_number) == ("fictional-supplies", "PO-002"):
            return PurchaseOrder(
                vendor_key=vendor_key,
                purchase_order_number=purchase_order_number,
                line_items=[
                    ReferenceLineItem(
                        product_identifier="CONSULTING",
                        quantity="2",
                        unit_price="3000.00",
                        total_price="6000.00",
                    )
                ],
            )
        if (vendor_key, purchase_order_number) == ("fictional-supplies", "PO-003"):
            return PurchaseOrder(
                vendor_key=vendor_key,
                purchase_order_number=purchase_order_number,
                line_items=[
                    ReferenceLineItem(
                        product_identifier="CONSULTING",
                        quantity="2",
                        unit_price="3000.00",
                        total_price="6000.00",
                    ),
                    ReferenceLineItem(
                        product_identifier="CONSULTING",
                        quantity="1",
                        unit_price="1000.00",
                        total_price="1000.00",
                    ),
                ],
            )
        if (vendor_key, purchase_order_number) == ("fictional-supplies", "PO-004"):
            return PurchaseOrder(
                vendor_key=vendor_key,
                purchase_order_number=purchase_order_number,
                currency="USD",
                total="1500.00",
                line_items=[
                    ReferenceLineItem(
                        product_identifier="WIDGET-A",
                        quantity="10",
                        unit_price="50.00",
                        total_price="500.00",
                    ),
                    ReferenceLineItem(
                        product_identifier="WIDGET-B",
                        quantity="10",
                        unit_price="100.00",
                        total_price="1000.00",
                    ),
                ],
            )
        return None


def test_purchase_order_check_accepts_matching_invoice_facts() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-001",
        currency="USD",
        total="7200.00",
    )

    assert check_purchase_order(invoice, PurchaseOrderRepository()) == []


def test_purchase_order_check_reports_missing_and_mismatched_references() -> None:
    repository = PurchaseOrderRepository()
    unknown_purchase_order = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-404",
    )
    mismatched_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-001",
        currency="EUR",
        total="8200.00",
    )

    missing_findings = check_purchase_order(unknown_purchase_order, repository)
    mismatch_findings = check_purchase_order(mismatched_invoice, repository)

    assert missing_findings[0].finding_type == "purchase_order_mismatch"
    assert [finding.details["field"] for finding in mismatch_findings] == [
        "currency",
    ]


def test_purchase_order_check_accepts_partial_invoices_under_the_total() -> None:
    """An invoice below the authorized PO total is routine, not a mismatch."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-001",
        currency="USD",
        total="2000.00",
    )

    assert check_purchase_order(invoice, PurchaseOrderRepository()) == []


def test_purchase_order_check_flags_invoices_above_the_total() -> None:
    """An invoice above the authorized PO total flags with the ceiling rule."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-001",
        currency="USD",
        total="8200.00",
    )

    findings = check_purchase_order(invoice, PurchaseOrderRepository())

    assert [finding.details["field"] for finding in findings] == ["total"]
    assert (
        findings[0].deterministic_rule
        == "invoice.total must not exceed purchase_order.total"
    )


def test_purchase_order_check_reports_line_item_mismatches() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-002",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="3",
                unit_price="3100.00",
                total_price="9300.00",
            ),
            InvoiceLineItem(product_identifier="SOFTWARE"),
        ],
    )

    findings = check_purchase_order(invoice, PurchaseOrderRepository())

    assert [finding.details["field"] for finding in findings] == [
        "line_item_quantity",
        "line_item_unit_price",
        "line_item",
    ]


def test_purchase_order_check_accepts_partial_line_quantities() -> None:
    """Fewer invoiced units than ordered pass when the price matches."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-002",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="1",
                unit_price="3000.00",
                total_price="3000.00",
            ),
        ],
    )

    assert check_purchase_order(invoice, PurchaseOrderRepository()) == []


def test_purchase_order_check_matches_duplicate_line_items_once() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-003",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="2",
                unit_price="3000.00",
                total_price="6000.00",
            ),
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="1",
                unit_price="1000.00",
                total_price="1000.00",
            ),
        ],
    )

    assert check_purchase_order(invoice, PurchaseOrderRepository()) == []


def _prior_invoice(number: str, total: str) -> HistoricalInvoice:
    return HistoricalInvoice(
        vendor_key="fictional-supplies",
        invoice_number=number,
        purchase_order_number="PO-001",
        currency="USD",
        total=total,
    )


def test_purchase_order_ceiling_flags_split_over_billing() -> None:
    """Prior PO invoices plus this one must not exceed the PO total."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-001",
        currency="USD",
        total="2000.00",
    )
    history = [
        _prior_invoice("INV-101", "3000.00"),
        _prior_invoice("INV-102", "2500.00"),
    ]

    findings = check_purchase_order_ceiling(invoice, PurchaseOrderRepository(), history)

    assert len(findings) == 1
    assert findings[0].finding_type == "purchase_order_mismatch"
    assert findings[0].observed_value == "7500.00"
    assert findings[0].expected_value == "7200.00"
    assert findings[0].details["field"] == "purchase_order_billed_total"
    assert findings[0].details["prior_invoice_count"] == 2


def test_purchase_order_ceiling_accepts_billing_within_the_total() -> None:
    """Prior PO invoices plus this one fit inside the authorized total."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-001",
        currency="USD",
        total="2000.00",
    )
    history = [_prior_invoice("INV-101", "3000.00")]

    assert (
        check_purchase_order_ceiling(invoice, PurchaseOrderRepository(), history) == []
    )


def test_purchase_order_ceiling_skips_without_prior_invoices() -> None:
    """The single-invoice rule owns the no-prior-invoices case alone."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-001",
        currency="USD",
        total="8200.00",
    )

    assert check_purchase_order_ceiling(invoice, PurchaseOrderRepository(), []) == []


def test_check_purchase_order_skips_on_invalid_po_number() -> None:
    """Placeholder PO numbers are not queried against the repository."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="N/A",
        currency="USD",
        total="100.00",
    )
    assert check_purchase_order(invoice, PurchaseOrderRepository()) == []


def test_check_purchase_order_ceiling_skips_on_invalid_po_number() -> None:
    """Placeholder PO numbers do not evaluate against PO ceilings."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="N/A",
        currency="USD",
        total="8200.00",
    )
    history = [_prior_invoice("INV-101", "3000.00")]
    assert (
        check_purchase_order_ceiling(invoice, PurchaseOrderRepository(), history) == []
    )


def test_purchase_order_ceiling_flags_split_line_item_over_billing_under_po_total() -> (
    None
):
    """Split invoices exceeding one line item's quantity flag even under PO total."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-004",
        currency="USD",
        total="300.00",
        line_items=[
            InvoiceLineItem(
                product_identifier="WIDGET-A",
                quantity="6",
                unit_price="50.00",
                total_price="300.00",
            )
        ],
    )
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-201",
            purchase_order_number="PO-004",
            currency="USD",
            total="400.00",
            line_items=[
                ReferenceLineItem(
                    product_identifier="WIDGET-A",
                    quantity="8",
                    unit_price="50.00",
                    total_price="400.00",
                )
            ],
        )
    ]

    findings = check_purchase_order_ceiling(invoice, PurchaseOrderRepository(), history)

    assert len(findings) == 1
    finding = findings[0]
    assert finding.finding_type == "purchase_order_mismatch"
    assert finding.severity == "high"
    assert finding.comparison_source == "purchase_order"
    assert finding.observed_value == "14"
    assert finding.expected_value == "10"
    assert finding.details == {
        "field": "purchase_order_billed_line_item_quantity",
        "line_item_key": "product:widget-a",
        "prior_invoice_count": 1,
    }


def test_purchase_order_ceiling_accepts_split_line_item_at_or_below_authorized_qty() -> (
    None
):
    """Split invoices totaling exactly the authorized line-item quantity pass."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-004",
        currency="USD",
        total="100.00",
        line_items=[
            InvoiceLineItem(
                product_identifier="WIDGET-A",
                quantity="2",
                unit_price="50.00",
                total_price="100.00",
            )
        ],
    )
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-201",
            purchase_order_number="PO-004",
            currency="USD",
            total="400.00",
            line_items=[
                ReferenceLineItem(
                    product_identifier="WIDGET-A",
                    quantity="8",
                    unit_price="50.00",
                    total_price="400.00",
                )
            ],
        )
    ]

    assert (
        check_purchase_order_ceiling(invoice, PurchaseOrderRepository(), history) == []
    )


def test_purchase_order_ceiling_skips_line_item_over_billing_without_prior_history() -> (
    None
):
    """Single-invoice line-item over-billing is owned exclusively by check_purchase_order."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-004",
        currency="USD",
        total="600.00",
        line_items=[
            InvoiceLineItem(
                product_identifier="WIDGET-A",
                quantity="12",
                unit_price="50.00",
                total_price="600.00",
            )
        ],
    )

    assert check_purchase_order_ceiling(invoice, PurchaseOrderRepository(), []) == []


def test_purchase_order_ceiling_sums_repeated_po_keys_without_header_total() -> None:
    """Line-item ceilings work on POs without header totals and sum repeated keys."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-003",
        line_items=[
            InvoiceLineItem(product_identifier="CONSULTING", quantity="2"),
            InvoiceLineItem(description="   "),
        ],
    )
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-301",
            purchase_order_number="PO-003",
            line_items=[
                ReferenceLineItem(product_identifier="CONSULTING", quantity="2"),
                ReferenceLineItem(product_identifier="OTHER-ITEM", quantity="5"),
            ],
        )
    ]

    findings = check_purchase_order_ceiling(invoice, PurchaseOrderRepository(), history)

    assert len(findings) == 1
    assert findings[0].observed_value == "4"
    assert findings[0].expected_value == "3"
    assert findings[0].details["line_item_key"] == "product:consulting"
    assert findings[0].details["prior_invoice_count"] == 1


def test_purchase_order_ceiling_ignores_other_pos_incompatible_currencies_and_none_po_qty() -> (
    None
):
    """Unrelated POs, mismatched currencies, and PO lines with None qty do not flag."""

    class _PartialQtyRepo:
        def get_purchase_order(
            self, vendor_key: str, purchase_order_number: str
        ) -> PurchaseOrder | None:
            return PurchaseOrder(
                vendor_key=vendor_key,
                purchase_order_number=purchase_order_number,
                currency="USD",
                line_items=[
                    ReferenceLineItem(description="  "),
                    ReferenceLineItem(product_identifier="PARTIAL", quantity="5"),
                    ReferenceLineItem(product_identifier="PARTIAL", quantity=None),
                    ReferenceLineItem(product_identifier="PARTIAL", quantity="2"),
                    ReferenceLineItem(product_identifier="STRICT", quantity="5"),
                ],
            )

    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-900",
        currency="USD",
        line_items=[
            InvoiceLineItem(product_identifier="PARTIAL", quantity="4"),
            InvoiceLineItem(product_identifier="STRICT", quantity="4"),
        ],
    )
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-901",
            purchase_order_number="PO-OTHER",
            currency="USD",
            line_items=[ReferenceLineItem(product_identifier="STRICT", quantity="4")],
        ),
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-902",
            purchase_order_number="PO-900",
            currency="EUR",
            line_items=[ReferenceLineItem(product_identifier="STRICT", quantity="4")],
        ),
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-903",
            purchase_order_number="PO-900",
            currency="USD",
            line_items=[ReferenceLineItem(product_identifier="PARTIAL", quantity="4")],
        ),
    ]

    assert check_purchase_order_ceiling(invoice, _PartialQtyRepo(), history) == []


def test_purchase_order_ceiling_preserves_immutability_and_routes_to_review(
    tmp_path,
) -> None:
    """SQLite VerificationService routes split line-item over-billing to review_required."""
    from datetime import date
    from decimal import Decimal

    from veridoc.persistence.sqlite import SQLiteInvoiceRepository
    from veridoc.processing.verdict import derive_verdict
    from veridoc.verification.service import VerificationService

    repository = SQLiteInvoiceRepository(tmp_path / "reference.db")
    repository.initialize()
    repository.add_purchase_order(
        PurchaseOrder(
            vendor_key="fictional-supplies",
            purchase_order_number="PO-004",
            currency="USD",
            total=Decimal("1500.00"),
            line_items=[
                ReferenceLineItem(
                    product_identifier="WIDGET-A",
                    quantity=Decimal(10),
                    unit_price=Decimal("50.00"),
                    total_price=Decimal("500.00"),
                ),
                ReferenceLineItem(
                    product_identifier="WIDGET-B",
                    quantity=Decimal(10),
                    unit_price=Decimal("100.00"),
                    total_price=Decimal("1000.00"),
                ),
            ],
        )
    )
    repository.add_invoice(
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-401",
            purchase_order_number="PO-004",
            invoice_date=date(2026, 7, 1),
            currency="USD",
            total=Decimal("400.00"),
            line_items=[
                ReferenceLineItem(
                    product_identifier="WIDGET-A",
                    quantity=Decimal(8),
                    unit_price=Decimal("50.00"),
                    total_price=Decimal("400.00"),
                )
            ],
        )
    )

    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        invoice_number="INV-402",
        purchase_order_number="PO-004",
        invoice_date=date(2026, 7, 3),
        currency="USD",
        subtotal=Decimal("300.00"),
        total=Decimal("300.00"),
        line_items=[
            InvoiceLineItem(
                product_identifier="WIDGET-A",
                quantity=Decimal(6),
                unit_price=Decimal("50.00"),
                total_price=Decimal("300.00"),
            )
        ],
    )
    snapshot = invoice.model_dump()

    service = VerificationService(repository=repository)
    result = service.verify(invoice, reference_date=date(2026, 7, 5))

    assert invoice.model_dump() == snapshot
    ceiling_findings = [
        finding
        for finding in result.findings
        if finding.finding_type == "purchase_order_mismatch"
        and finding.details.get("field") == "purchase_order_billed_line_item_quantity"
    ]
    assert len(ceiling_findings) == 1
    assert ceiling_findings[0].observed_value == "14"
    assert ceiling_findings[0].expected_value == "10"
    assert derive_verdict(result).status == "review_required"


def test_verification_service_matches_normalized_po_variants_and_ceilings(
    tmp_path,
) -> None:
    """SQLite VerificationService resolves PO variants and enforces ceilings across them."""
    from datetime import date
    from decimal import Decimal

    from veridoc.persistence.sqlite import SQLiteInvoiceRepository
    from veridoc.processing.verdict import derive_verdict
    from veridoc.verification.service import VerificationService

    repository = SQLiteInvoiceRepository(tmp_path / "reference.db")
    repository.initialize()
    repository.add_purchase_order(
        PurchaseOrder(
            vendor_key="fictional-supplies",
            purchase_order_number="PO-004",
            currency="USD",
            total=Decimal("1000.00"),
            line_items=[
                ReferenceLineItem(
                    product_identifier="WIDGET-A",
                    quantity=Decimal(10),
                    unit_price=Decimal("50.00"),
                    total_price=Decimal("500.00"),
                ),
            ],
        )
    )
    repository.add_invoice(
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-501",
            purchase_order_number="PO-004",
            invoice_date=date(2026, 7, 1),
            currency="USD",
            total=Decimal("600.00"),
            line_items=[
                ReferenceLineItem(
                    product_identifier="WIDGET-A",
                    quantity=Decimal(7),
                    unit_price=Decimal("50.00"),
                    total_price=Decimal("350.00"),
                )
            ],
        )
    )
    service = VerificationService(repository=repository)

    # Variant formatting resolves PO-004 and catches both total and line-item split over-billing
    variant_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        invoice_number="INV-502",
        purchase_order_number="po – 004",
        invoice_date=date(2026, 7, 3),
        currency="USD",
        subtotal=Decimal("500.00"),
        total=Decimal("500.00"),
        line_items=[
            InvoiceLineItem(
                product_identifier="WIDGET-A",
                quantity=Decimal(5),
                unit_price=Decimal("50.00"),
                total_price=Decimal("250.00"),
            )
        ],
    )
    result = service.verify(variant_invoice, reference_date=date(2026, 7, 5))
    po_fields = [
        finding.details.get("field")
        for finding in result.findings
        if finding.finding_type == "purchase_order_mismatch"
    ]
    assert "purchase_order_billed_total" in po_fields
    assert "purchase_order_billed_line_item_quantity" in po_fields
    assert None not in po_fields
    assert derive_verdict(result).status == "review_required"

    # Structurally distinct PO004 remains distinct from PO-004
    distinct_invoice = variant_invoice.model_copy(
        update={"purchase_order_number": "PO004"}
    )
    distinct_result = service.verify(distinct_invoice, reference_date=date(2026, 7, 5))
    assert any(
        finding.finding_type == "purchase_order_mismatch"
        and finding.expected_value == "matching purchase order"
        for finding in distinct_result.findings
    )


def test_purchase_order_check_flags_derived_invoice_unit_price_mismatch() -> None:
    """Omitting invoice unit_price still flags unit-price inflation via total/qty."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-004",
        currency="USD",
        total="150.00",
        line_items=[
            InvoiceLineItem(
                product_identifier="WIDGET-A",
                quantity="2",
                unit_price=None,
                total_price="150.00",
            )
        ],
    )

    findings = check_purchase_order(invoice, PurchaseOrderRepository())

    assert len(findings) == 1
    finding = findings[0]
    assert finding.finding_type == "purchase_order_mismatch"
    assert finding.severity == "high"
    assert finding.observed_value == "75.0000"
    assert finding.expected_value == "50.00"
    assert finding.details == {
        "field": "line_item_unit_price",
        "line_item_index": 0,
        "derived_unit_price": True,
    }


def test_purchase_order_check_accepts_matching_derived_invoice_unit_price() -> None:
    """A derived invoice unit price matching the PO unit price emits no findings."""
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-004",
        currency="USD",
        total="100.00",
        line_items=[
            InvoiceLineItem(
                product_identifier="WIDGET-A",
                quantity="2",
                unit_price=None,
                total_price="100.00",
            )
        ],
    )

    assert check_purchase_order(invoice, PurchaseOrderRepository()) == []


def test_purchase_order_check_derives_po_unit_price_and_skips_non_derivable() -> None:
    """PO lines omitting unit_price derive total/qty; non-derivable lines pass safely."""

    class _DerivedPORepo:
        def get_purchase_order(
            self, vendor_key: str, purchase_order_number: str
        ) -> PurchaseOrder | None:
            return PurchaseOrder(
                vendor_key=vendor_key,
                purchase_order_number=purchase_order_number,
                currency="USD",
                line_items=[
                    ReferenceLineItem(
                        product_identifier="WIDGET-A",
                        quantity="10",
                        unit_price=None,
                        total_price="500.00",
                    ),
                ],
            )

    mismatched = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-DERIVED",
        currency="USD",
        line_items=[
            InvoiceLineItem(
                product_identifier="WIDGET-A",
                quantity="2",
                unit_price=None,
                total_price="120.00",
            )
        ],
    )
    findings = check_purchase_order(mismatched, _DerivedPORepo())
    assert len(findings) == 1
    assert findings[0].observed_value == "60.0000"
    assert findings[0].expected_value == "50.0000"
    assert findings[0].details == {
        "field": "line_item_unit_price",
        "line_item_index": 0,
        "derived_unit_price": True,
        "derived_purchase_order_unit_price": True,
    }

    for qty, total in [
        (None, "100.00"),
        ("0", "100.00"),
        ("-2", "100.00"),
        ("2", None),
    ]:
        non_derivable = InvoiceExtraction(
            document_type="invoice",
            vendor_name="Fictional Supplies",
            purchase_order_number="PO-DERIVED",
            currency="USD",
            line_items=[
                InvoiceLineItem(
                    product_identifier="WIDGET-A",
                    quantity=qty,
                    unit_price=None,
                    total_price=total,
                )
            ],
        )
        assert check_purchase_order(non_derivable, _DerivedPORepo()) == []


def test_verification_service_routes_derived_po_unit_price_mismatch_to_review(
    tmp_path,
) -> None:
    """SQLite VerificationService routes derived unit-price PO inflation to review_required."""
    from datetime import date
    from decimal import Decimal

    from veridoc.persistence.sqlite import SQLiteInvoiceRepository
    from veridoc.processing.verdict import derive_verdict
    from veridoc.verification.service import VerificationService

    repository = SQLiteInvoiceRepository(tmp_path / "reference.db")
    repository.initialize()
    repository.add_purchase_order(
        PurchaseOrder(
            vendor_key="fictional-supplies",
            purchase_order_number="PO-004",
            currency="USD",
            total=Decimal("500.00"),
            line_items=[
                ReferenceLineItem(
                    product_identifier="WIDGET-A",
                    quantity=Decimal(10),
                    unit_price=Decimal("50.00"),
                    total_price=Decimal("500.00"),
                ),
            ],
        )
    )
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        invoice_number="INV-601",
        purchase_order_number="PO-004",
        invoice_date=date(2026, 7, 3),
        currency="USD",
        subtotal=Decimal("150.00"),
        total=Decimal("150.00"),
        line_items=[
            InvoiceLineItem(
                product_identifier="WIDGET-A",
                quantity=Decimal(2),
                unit_price=None,
                total_price=Decimal("150.00"),
            )
        ],
    )
    snapshot = invoice.model_dump()

    service = VerificationService(repository=repository)
    result = service.verify(invoice, reference_date=date(2026, 7, 5))

    assert invoice.model_dump() == snapshot
    price_findings = [
        finding
        for finding in result.findings
        if finding.finding_type == "purchase_order_mismatch"
        and finding.details.get("field") == "line_item_unit_price"
    ]
    assert len(price_findings) == 1
    assert price_findings[0].details.get("derived_unit_price") is True
    assert derive_verdict(result).status == "review_required"


def test_purchase_order_check_enforces_single_invoice_line_item_total_ceiling() -> None:
    """Lump-sum/service PO line items flag when total_price exceeds the PO ceiling."""

    class _ServicePORepo:
        def get_purchase_order(
            self, vendor_key: str, purchase_order_number: str
        ) -> PurchaseOrder | None:
            return PurchaseOrder(
                vendor_key=vendor_key,
                purchase_order_number=purchase_order_number,
                currency="USD",
                total="10000.00",
                line_items=[
                    ReferenceLineItem(
                        product_identifier="AUDIT",
                        description="Annual security audit",
                        total_price="5000.00",
                    ),
                    ReferenceLineItem(
                        product_identifier="NO-CAP",
                        description="Open retainer",
                        total_price=None,
                    ),
                ],
            )

    repo = _ServicePORepo()

    partial_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-SVC-1",
        currency="USD",
        total="5000.00",
        line_items=[
            InvoiceLineItem(product_identifier="AUDIT", total_price="5000.00"),
            InvoiceLineItem(product_identifier="NO-CAP", total_price="999.00"),
        ],
    )
    assert check_purchase_order(partial_invoice, repo) == []

    missing_total_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-SVC-1",
        currency="USD",
        line_items=[InvoiceLineItem(product_identifier="AUDIT", total_price=None)],
    )
    assert check_purchase_order(missing_total_invoice, repo) == []

    wrong_currency_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-SVC-1",
        currency="EUR",
        total="6200.00",
        line_items=[
            InvoiceLineItem(product_identifier="AUDIT", total_price="6200.00"),
        ],
    )
    currency_findings = check_purchase_order(wrong_currency_invoice, repo)
    assert [finding.details["field"] for finding in currency_findings] == ["currency"]

    overbilled_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-SVC-1",
        currency="USD",
        total="6200.00",
        line_items=[
            InvoiceLineItem(product_identifier="AUDIT", total_price="6200.00"),
        ],
    )
    findings = check_purchase_order(overbilled_invoice, repo)
    assert len(findings) == 1
    assert findings[0].finding_type == "purchase_order_mismatch"
    assert findings[0].severity == "high"
    assert findings[0].observed_value == "6200.00"
    assert findings[0].expected_value == "5000.00"
    assert findings[0].details == {
        "field": "line_item_total_price",
        "line_item_index": 0,
    }


def test_purchase_order_ceiling_flags_cumulative_line_item_total_overbilling() -> None:
    """Split milestone invoices exceeding a PO line-item total_price cap are flagged."""

    class _MilestonePORepo:
        def get_purchase_order(
            self, vendor_key: str, purchase_order_number: str
        ) -> PurchaseOrder | None:
            return PurchaseOrder(
                vendor_key=vendor_key,
                purchase_order_number="PO-900",
                currency="USD",
                total="10000.00",
                line_items=[
                    ReferenceLineItem(
                        product_identifier="AUDIT",
                        total_price="5000.00",
                    ),
                    ReferenceLineItem(
                        product_identifier="PENTEST",
                        total_price="5000.00",
                    ),
                ],
            )

    repo = _MilestonePORepo()
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-901",
            purchase_order_number="PO-900",
            currency="USD",
            total="3000.00",
            line_items=[
                ReferenceLineItem(product_identifier="AUDIT", total_price="3000.00"),
            ],
        )
    ]

    exact_boundary = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-900",
        currency="USD",
        total="2000.00",
        line_items=[
            InvoiceLineItem(product_identifier="AUDIT", total_price="2000.00"),
        ],
    )
    assert check_purchase_order_ceiling(exact_boundary, repo, history) == []

    overbilled_variant = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="po - 900",
        currency="USD",
        total="2500.00",
        line_items=[
            InvoiceLineItem(product_identifier="AUDIT", total_price="2500.00"),
        ],
    )
    findings = check_purchase_order_ceiling(overbilled_variant, repo, history)
    assert len(findings) == 1
    assert findings[0].finding_type == "purchase_order_mismatch"
    assert findings[0].severity == "high"
    assert findings[0].observed_value == "5500.00"
    assert findings[0].expected_value == "5000.00"
    assert findings[0].details == {
        "field": "purchase_order_billed_line_item_total",
        "line_item_key": "product:audit",
        "prior_invoice_count": 1,
    }


def test_purchase_order_ceiling_skips_partial_total_metadata_and_deduplicates_qty() -> (
    None
):
    """Unrelated POs, None total_price, no priors, and qty-flagged keys do not duplicate."""

    class _MixedPORepo:
        def get_purchase_order(
            self, vendor_key: str, purchase_order_number: str
        ) -> PurchaseOrder | None:
            return PurchaseOrder(
                vendor_key=vendor_key,
                purchase_order_number=purchase_order_number,
                currency="USD",
                line_items=[
                    ReferenceLineItem(description="   ", total_price="100.00"),
                    ReferenceLineItem(
                        product_identifier="PARTIAL", total_price="500.00"
                    ),
                    ReferenceLineItem(product_identifier="PARTIAL", total_price=None),
                    ReferenceLineItem(
                        product_identifier="STRICT", total_price="500.00"
                    ),
                    ReferenceLineItem(
                        product_identifier="QTY-AND-TOT",
                        quantity="10",
                        total_price="500.00",
                    ),
                ],
            )

    repo = _MixedPORepo()
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        purchase_order_number="PO-910",
        currency="USD",
        line_items=[
            InvoiceLineItem(product_identifier="PARTIAL", total_price="400.00"),
            InvoiceLineItem(product_identifier="STRICT", total_price="400.00"),
            InvoiceLineItem(product_identifier="STRICT", total_price=None),
            InvoiceLineItem(
                product_identifier="QTY-AND-TOT",
                quantity="6",
                total_price="300.00",
            ),
        ],
    )
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-911",
            purchase_order_number="PO-OTHER",
            currency="USD",
            line_items=[
                ReferenceLineItem(product_identifier="STRICT", total_price="400.00"),
            ],
        ),
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-912",
            purchase_order_number="PO-910",
            currency="EUR",
            line_items=[
                ReferenceLineItem(product_identifier="STRICT", total_price="400.00"),
            ],
        ),
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-913",
            purchase_order_number="PO-910",
            currency="USD",
            line_items=[
                ReferenceLineItem(product_identifier="PARTIAL", total_price="400.00"),
                ReferenceLineItem(
                    product_identifier="QTY-AND-TOT",
                    quantity="8",
                    total_price="400.00",
                ),
            ],
        ),
    ]

    findings = check_purchase_order_ceiling(invoice, repo, history)
    assert [finding.details["field"] for finding in findings] == [
        "purchase_order_billed_line_item_quantity",
    ]
    assert check_purchase_order_ceiling(invoice, repo, []) == []


def test_verification_service_routes_po_line_item_total_overbilling_to_review(
    tmp_path,
) -> None:
    """SQLite VerificationService routes single and split line-item total overbilling."""
    from datetime import date
    from decimal import Decimal

    from veridoc.persistence.sqlite import SQLiteInvoiceRepository
    from veridoc.processing.verdict import derive_verdict
    from veridoc.verification.service import VerificationService

    repository = SQLiteInvoiceRepository(tmp_path / "reference.db")
    repository.initialize()
    repository.add_purchase_order(
        PurchaseOrder(
            vendor_key="fictional-supplies",
            purchase_order_number="PO-SVC-9",
            currency="USD",
            total=Decimal("10000.00"),
            line_items=[
                ReferenceLineItem(
                    product_identifier="AUDIT",
                    total_price=Decimal("5000.00"),
                ),
                ReferenceLineItem(
                    product_identifier="PENTEST",
                    total_price=Decimal("5000.00"),
                ),
            ],
        )
    )
    repository.add_invoice(
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-SVC-1",
            purchase_order_number="PO-SVC-9",
            invoice_date=date(2026, 7, 1),
            currency="USD",
            total=Decimal("3000.00"),
            line_items=[
                ReferenceLineItem(
                    product_identifier="AUDIT",
                    total_price=Decimal("3000.00"),
                ),
            ],
        )
    )

    service = VerificationService(repository=repository)

    split_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        invoice_number="INV-SVC-2",
        purchase_order_number="PO-SVC-9",
        invoice_date=date(2026, 7, 3),
        currency="USD",
        subtotal=Decimal("2500.00"),
        total=Decimal("2500.00"),
        line_items=[
            InvoiceLineItem(
                product_identifier="AUDIT",
                total_price=Decimal("2500.00"),
            ),
        ],
    )
    split_snapshot = split_invoice.model_dump()
    split_result = service.verify(split_invoice, reference_date=date(2026, 7, 5))
    assert split_invoice.model_dump() == split_snapshot
    split_findings = [
        finding
        for finding in split_result.findings
        if finding.finding_type == "purchase_order_mismatch"
        and finding.details.get("field") == "purchase_order_billed_line_item_total"
    ]
    assert len(split_findings) == 1
    assert split_findings[0].observed_value == "5500.00"
    assert split_findings[0].expected_value == "5000.00"
    assert derive_verdict(split_result).status == "review_required"

    single_overbill = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        invoice_number="INV-SVC-3",
        purchase_order_number="PO-SVC-9",
        invoice_date=date(2026, 7, 4),
        currency="USD",
        subtotal=Decimal("5500.00"),
        total=Decimal("5500.00"),
        line_items=[
            InvoiceLineItem(
                product_identifier="PENTEST",
                total_price=Decimal("5500.00"),
            ),
        ],
    )
    single_snapshot = single_overbill.model_dump()
    single_result = service.verify(single_overbill, reference_date=date(2026, 7, 5))
    assert single_overbill.model_dump() == single_snapshot
    single_findings = [
        finding
        for finding in single_result.findings
        if finding.finding_type == "purchase_order_mismatch"
        and finding.details.get("field") == "line_item_total_price"
    ]
    assert len(single_findings) == 1
    assert single_findings[0].observed_value == "5500.00"
    assert single_findings[0].expected_value == "5000.00"
    assert derive_verdict(single_result).status == "review_required"
