"""Vendor-history line-item occurrence tests with synthetic data."""

from decimal import Decimal
from pathlib import Path

from veridoc.extraction.models import InvoiceExtraction, InvoiceLineItem
from veridoc.verification.line_items import (
    check_line_item_occurrence,
    check_line_item_statistics,
    line_item_key,
)
from veridoc.verification.references import HistoricalInvoice, ReferenceLineItem


def _history(*product_identifiers: str) -> list[HistoricalInvoice]:
    return [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-{index}",
            currency="USD",
            line_items=[ReferenceLineItem(product_identifier=product_identifier)],
        )
        for index, product_identifier in enumerate(product_identifiers, start=1)
    ]


def test_line_item_occurrence_accepts_common_items_and_normalizes_keys() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[InvoiceLineItem(product_identifier=" consulting ")],
    )

    assert (
        check_line_item_occurrence(
            invoice, _history("CONSULTING", "CONSULTING", "CONSULTING")
        )
        == []
    )
    assert (
        line_item_key(None, "  On-site   consulting ")
        == "description:on-site consulting"
    )


def test_line_item_history_ignores_items_without_a_comparison_key() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[InvoiceLineItem(quantity="2", unit_price="10.00")],
    )

    assert line_item_key(None, None) is None
    assert check_line_item_occurrence(invoice, _history("CONSULTING")) == []
    assert check_line_item_statistics(invoice, _history("CONSULTING")) == []


def test_line_item_occurrence_reports_new_and_rare_items() -> None:
    history = _history(
        "CONSULTING", "CONSULTING", "CONSULTING", "CONSULTING", "SUPPORT"
    )
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[
            InvoiceLineItem(product_identifier="SOFTWARE"),
            InvoiceLineItem(product_identifier="SUPPORT"),
        ],
    )

    findings = check_line_item_occurrence(invoice, history)

    assert [finding.finding_type for finding in findings] == [
        "new_line_item",
        "rare_line_item",
    ]
    assert findings[1].details["frequency"] == "0.2"


def test_line_item_occurrence_declares_insufficient_history() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[InvoiceLineItem(product_identifier="CONSULTING")],
    )

    findings = check_line_item_occurrence(invoice, _history("CONSULTING"))

    assert [finding.finding_type for finding in findings] == ["insufficient_history"]
    assert findings[0].historical_sample_size == 1


def test_line_item_history_requires_a_known_invoice_currency() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="10",
                unit_price="9200.00",
            )
        ],
    )
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-{index}",
            line_items=[
                ReferenceLineItem(
                    product_identifier="CONSULTING",
                    quantity="1",
                    unit_price="100.00",
                )
            ],
        )
        for index in range(1, 4)
    ]

    occurrence_findings = check_line_item_occurrence(invoice, history)
    statistic_findings = check_line_item_statistics(invoice, history)

    assert [finding.finding_type for finding in occurrence_findings] == [
        "insufficient_history"
    ]
    assert [finding.finding_type for finding in statistic_findings] == [
        "insufficient_history",
        "insufficient_history",
    ]
    assert all(finding.historical_sample_size == 0 for finding in statistic_findings)


def test_line_item_statistics_accepts_established_price_and_quantity() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING", quantity="2", unit_price="3000.00"
            )
        ],
    )
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-{index}",
            currency="USD",
            line_items=[
                ReferenceLineItem(
                    product_identifier="CONSULTING",
                    quantity=quantity,
                    unit_price=price,
                )
            ],
        )
        for index, (quantity, price) in enumerate(
            [("1", "2900.00"), ("2", "3000.00"), ("3", "3100.00")], start=1
        )
    ]

    assert check_line_item_statistics(invoice, history) == []


def test_line_item_statistics_reports_price_and_quantity_outliers() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING", quantity="10", unit_price="9200.00"
            )
        ],
    )
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-{index}",
            currency="USD",
            line_items=[
                ReferenceLineItem(
                    product_identifier="CONSULTING",
                    quantity=quantity,
                    unit_price=price,
                )
            ],
        )
        for index, (quantity, price) in enumerate(
            [("1", "2900.00"), ("2", "3000.00"), ("3", "3100.00")], start=1
        )
    ]

    findings = check_line_item_statistics(invoice, history)

    assert [finding.finding_type for finding in findings] == [
        "historical_line_item_price_outlier",
        "historical_line_item_quantity_outlier",
    ]
    assert all(
        finding.z_score is not None and finding.z_score > 3 for finding in findings
    )


def test_line_item_statistics_handles_uniform_history_deterministically() -> None:
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-{index}",
            currency="USD",
            line_items=[
                ReferenceLineItem(
                    product_identifier="CONSULTING",
                    quantity="2",
                    unit_price="3000.00",
                )
            ],
        )
        for index in range(1, 4)
    ]
    established = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="2",
                unit_price="3000.00",
            )
        ],
    )
    changed = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="3",
                unit_price="3100.00",
            )
        ],
    )

    assert check_line_item_statistics(established, history) == []

    findings = check_line_item_statistics(changed, history)

    assert [finding.finding_type for finding in findings] == [
        "historical_line_item_price_outlier",
        "historical_line_item_quantity_outlier",
    ]
    assert [finding.expected_value for finding in findings] == ["3000.00", "2"]
    assert [finding.details["metric"] for finding in findings] == [
        "line_item_unit_price",
        "line_item_quantity",
    ]
    assert all(finding.severity == "high" for finding in findings)
    assert all(finding.historical_sample_size == 3 for finding in findings)
    assert [finding.historical_mean for finding in findings] == [
        Decimal("3000.00"),
        Decimal(2),
    ]
    assert all(
        finding.historical_standard_deviation == Decimal(0) for finding in findings
    )
    assert all(finding.z_score is None for finding in findings)
    assert all(
        finding.deterministic_rule
        == "standard_deviation == 0 and observed_value != mean"
        for finding in findings
    )
    assert all(
        finding.details["line_item_key"] == "product:consulting" for finding in findings
    )
    assert all(finding.details["line_item_index"] == 0 for finding in findings)


def test_line_item_statistics_derives_unit_price_when_omitted() -> None:
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-{index}",
            currency="USD",
            line_items=[
                ReferenceLineItem(
                    product_identifier="CONSULTING",
                    quantity="2",
                    unit_price="100.00",
                )
            ],
        )
        for index in range(1, 4)
    ]
    # Unit price omitted, total_price=200.00, quantity=2 => derived unit price = 100.00
    matching_derived = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="2",
                total_price="200.00",
            )
        ],
    )
    assert check_line_item_statistics(matching_derived, history) == []

    # Outlier: total_price=1000.00, quantity=2 => derived unit price = 500.00 != 100.00
    outlier_derived = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="2",
                total_price="1000.00",
            )
        ],
    )
    findings = check_line_item_statistics(outlier_derived, history)
    assert len(findings) == 1
    finding = findings[0]
    assert finding.finding_type == "historical_line_item_price_outlier"
    assert finding.severity == "high"
    assert finding.observed_value == "500.0000"
    assert finding.expected_value == "100.00"
    assert finding.details["derived_unit_price"] is True
    assert finding.details["line_item_key"] == "product:consulting"
    assert "derived_historical_unit_price" not in finding.details


def test_line_item_statistics_derives_historical_unit_prices_when_omitted() -> None:
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-{index}",
            currency="USD",
            line_items=[
                ReferenceLineItem(
                    product_identifier="CONSULTING",
                    quantity="2",
                    total_price="200.00",
                )
            ],
        )
        for index in range(1, 4)
    ]
    matching = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="2",
                unit_price="100.00",
            )
        ],
    )
    assert check_line_item_statistics(matching, history) == []

    outlier = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="2",
                unit_price="500.00",
            )
        ],
    )
    findings = check_line_item_statistics(outlier, history)
    assert len(findings) == 1
    finding = findings[0]
    assert finding.finding_type == "historical_line_item_price_outlier"
    assert finding.severity == "high"
    assert finding.observed_value == "500.00"
    assert finding.expected_value == "100.0000"
    assert finding.historical_sample_size == 3
    assert finding.details["derived_historical_unit_price"] is True
    assert finding.details["derived_historical_unit_price_count"] == 3
    assert "derived_unit_price" not in finding.details


def test_line_item_statistics_mixed_explicit_and_derived_history_skips_invalid() -> (
    None
):
    history = [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-1",
            currency="USD",
            line_items=[
                ReferenceLineItem(
                    product_identifier="CONSULTING",
                    quantity="2",
                    unit_price="100.00",
                )
            ],
        ),
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-2",
            currency="USD",
            line_items=[
                ReferenceLineItem(
                    product_identifier="CONSULTING",
                    quantity="4",
                    total_price="400.00",
                )
            ],
        ),
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-3",
            currency="USD",
            line_items=[
                ReferenceLineItem(
                    product_identifier="CONSULTING",
                    quantity="0",
                    total_price="100.00",
                )
            ],
        ),
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number="INV-4",
            currency="USD",
            line_items=[
                ReferenceLineItem(
                    product_identifier="CONSULTING",
                    quantity="2",
                    total_price=None,
                )
            ],
        ),
    ]
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="2",
                unit_price="150.00",
            )
        ],
    )
    findings = check_line_item_statistics(invoice, history)
    price_findings = [
        finding
        for finding in findings
        if finding.details.get("metric") == "line_item_unit_price"
    ]
    assert len(price_findings) == 1
    assert price_findings[0].finding_type == "insufficient_history"
    assert price_findings[0].historical_sample_size == 2
    assert price_findings[0].details["derived_historical_unit_price"] is True
    assert price_findings[0].details["derived_historical_unit_price_count"] == 1


def test_verification_service_routes_derived_historical_price_outlier_to_review(
    tmp_path: Path,
) -> None:
    from veridoc.persistence.sqlite import SQLiteInvoiceRepository
    from veridoc.processing.verdict import derive_verdict
    from veridoc.verification.service import VerificationService

    repo = SQLiteInvoiceRepository(tmp_path / "reference.sqlite3")
    repo.initialize()
    for index in range(1, 4):
        repo.add_invoice(
            HistoricalInvoice(
                vendor_key="fictional-supplies",
                invoice_number=f"INV-{index}",
                currency="USD",
                total=Decimal("200.00"),
                line_items=[
                    ReferenceLineItem(
                        product_identifier="CONSULTING",
                        quantity=Decimal("2"),
                        total_price=Decimal("200.00"),
                    )
                ],
            )
        )

    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_identifier="fictional-supplies",
        invoice_number="INV-4",
        currency="USD",
        total="1000.00",
        line_items=[
            InvoiceLineItem(
                product_identifier="CONSULTING",
                quantity="2",
                unit_price="500.00",
                total_price="1000.00",
            )
        ],
    )
    snapshot = invoice.model_copy(deep=True)
    result = VerificationService(repo).verify(invoice)

    assert invoice == snapshot
    outliers = [
        finding
        for finding in result.findings
        if finding.finding_type == "historical_line_item_price_outlier"
    ]
    assert len(outliers) == 1
    assert outliers[0].severity == "high"
    assert outliers[0].observed_value == "500.00"
    assert outliers[0].expected_value == "100.0000"
    assert outliers[0].details["derived_historical_unit_price"] is True
    assert outliers[0].details["derived_historical_unit_price_count"] == 3
    assert derive_verdict(result).status == "review_required"
