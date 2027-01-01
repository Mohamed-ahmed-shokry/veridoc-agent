"""Historically consistent field checks using synthetic vendor facts."""

from veridoc.extraction.models import InvoiceExtraction
from veridoc.verification.field_history import (
    check_historical_credit_window,
    check_historical_currency,
    check_historical_discount_rate,
    check_historical_purchase_order_presence,
    check_historical_tax_rate,
    check_payment_terms,
)
from veridoc.verification.references import HistoricalInvoice


def _history(*payment_terms: str) -> list[HistoricalInvoice]:
    return [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-{index}",
            currency="USD",
            payment_terms=payment_term,
        )
        for index, payment_term in enumerate(payment_terms, start=1)
    ]


def test_payment_terms_check_accepts_the_consistent_historical_value() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice", currency="USD", payment_terms="Net 30"
    )

    assert check_payment_terms(invoice, _history("Net 30", "Net 30", "Net 30")) == []


def test_payment_terms_check_reports_changed_and_missing_values() -> None:
    history = _history("Net 30", "Net 30", "Net 30")
    changed_invoice = InvoiceExtraction(
        document_type="invoice", currency="USD", payment_terms="Due on receipt"
    )
    missing_invoice = InvoiceExtraction(document_type="invoice", currency="USD")

    changed = check_payment_terms(changed_invoice, history)
    missing = check_payment_terms(missing_invoice, history)

    assert changed[0].finding_type == "payment_terms_changed"
    assert changed[0].expected_value == "Net 30"
    assert missing[0].finding_type == "missing_historical_field"
    assert missing[0].details == {"field": "payment_terms"}


def test_payment_terms_check_declares_insufficient_history() -> None:
    invoice = InvoiceExtraction(
        document_type="invoice", currency="USD", payment_terms="Net 30"
    )

    findings = check_payment_terms(invoice, _history("Net 30"))

    assert [finding.finding_type for finding in findings] == ["insufficient_history"]
    assert findings[0].historical_sample_size == 1


def test_payment_terms_check_normalizes_case_and_whitespace() -> None:
    variant_invoice = InvoiceExtraction(
        document_type="invoice", currency="USD", payment_terms="  net   30 "
    )
    snapshot = variant_invoice.model_copy(deep=True)
    mixed_history = _history("Net 30", "net 30", "  Net   30  ")

    assert check_payment_terms(variant_invoice, mixed_history) == []
    assert variant_invoice == snapshot

    changed_invoice = InvoiceExtraction(
        document_type="invoice", currency="USD", payment_terms="Due on receipt"
    )
    changed = check_payment_terms(changed_invoice, mixed_history)
    assert len(changed) == 1
    assert changed[0].finding_type == "payment_terms_changed"
    assert changed[0].severity == "medium"
    assert changed[0].observed_value == "Due on receipt"
    assert changed[0].expected_value == "Net 30"
    assert changed[0].historical_sample_size == 3


def test_payment_terms_check_treats_blank_strings_as_absent() -> None:
    blank_history = _history("Net 30", "Net 30", "   ")
    valid_invoice = InvoiceExtraction(
        document_type="invoice", currency="USD", payment_terms="Net 30"
    )
    insufficient = check_payment_terms(valid_invoice, blank_history)
    assert [finding.finding_type for finding in insufficient] == [
        "insufficient_history"
    ]
    assert insufficient[0].historical_sample_size == 2

    blank_invoice = InvoiceExtraction(
        document_type="invoice", currency="USD", payment_terms="   "
    )
    assert check_payment_terms(blank_invoice, blank_history) == []

    missing = check_payment_terms(blank_invoice, _history("Net 30", "Net 30", "Net 30"))
    assert len(missing) == 1
    assert missing[0].finding_type == "missing_historical_field"
    assert missing[0].expected_value == "Net 30"
    assert missing[0].details == {"field": "payment_terms"}


def _currency_history(*currencies: str | None) -> list[HistoricalInvoice]:
    return [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-{index}",
            currency=currency,
        )
        for index, currency in enumerate(currencies, start=1)
    ]


def test_historical_currency_accepts_consistent_and_ignores_sparse_or_mixed() -> None:
    usd_invoice = InvoiceExtraction(document_type="invoice", currency="USD")
    no_currency_invoice = InvoiceExtraction(document_type="invoice", currency=None)

    assert (
        check_historical_currency(
            no_currency_invoice, _currency_history("USD", "USD", "USD")
        )
        == []
    )
    assert check_historical_currency(usd_invoice, _currency_history("USD", "USD")) == []
    assert (
        check_historical_currency(usd_invoice, _currency_history("USD", "USD", "EUR"))
        == []
    )
    assert (
        check_historical_currency(usd_invoice, _currency_history("USD", "USD", "USD"))
        == []
    )
    unvalidated_history = [
        HistoricalInvoice.model_construct(
            vendor_key="fictional-supplies",
            invoice_number="INV-1",
            currency=" usd ",
        ),
        *_currency_history("USD", "USD"),
    ]
    assert check_historical_currency(usd_invoice, unvalidated_history) == []


def test_historical_currency_flags_mismatch_against_consistent_history() -> None:
    invoice = InvoiceExtraction(document_type="invoice", currency="EUR")
    history = _currency_history("USD", "USD", "USD", None)
    snapshot = invoice.model_copy(deep=True)

    findings = check_historical_currency(invoice, history)

    assert invoice == snapshot
    assert len(findings) == 1
    finding = findings[0]
    assert finding.finding_type == "historical_currency_mismatch"
    assert finding.severity == "medium"
    assert finding.comparison_source == "vendor_history"
    assert finding.observed_value == "EUR"
    assert finding.expected_value == "USD"
    assert finding.historical_sample_size == 3
    assert finding.details == {
        "field": "currency",
        "observed_currency": "EUR",
        "expected_currency": "USD",
    }


def test_verification_service_routes_historical_currency_mismatch_to_review() -> None:
    from datetime import date
    from decimal import Decimal

    from veridoc.processing.verdict import derive_verdict
    from veridoc.verification.service import VerificationService

    class _CurrencyHistoryRepo:
        def list_vendor_invoices(self, vendor_key: str) -> list[HistoricalInvoice]:
            return _currency_history("USD", "USD", "USD")

        def get_purchase_order(self, vendor_key: str, po_number: str) -> object | None:
            return None

    service = VerificationService(repository=_CurrencyHistoryRepo())  # type: ignore[arg-type]
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        invoice_number="INV-900",
        invoice_date=date(2026, 11, 20),
        currency="EUR",
        total=Decimal("100.00"),
    )
    result = service.verify(invoice, reference_date=date(2026, 11, 22))
    assert any(
        f.finding_type == "historical_currency_mismatch" for f in result.findings
    )
    assert derive_verdict(result).status == "review_required"


def _tax_history(*pairs: tuple[str, str]) -> list[HistoricalInvoice]:
    from decimal import Decimal

    return [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-{index}",
            currency="GBP",
            subtotal=Decimal(subtotal),
            tax=Decimal(tax),
        )
        for index, (subtotal, tax) in enumerate(pairs, start=1)
    ]


def test_historical_tax_rate_exclusions_and_tolerance() -> None:
    from decimal import Decimal

    import pytest

    history = _tax_history(
        ("100.00", "20.00"), ("200.00", "40.00"), ("150.00", "30.00")
    )

    # Missing currency, subtotal, or tax, or non-positive subtotal
    assert (
        check_historical_tax_rate(
            InvoiceExtraction(
                document_type="invoice",
                currency=None,
                subtotal=Decimal("100.00"),
                tax=Decimal("20.00"),
            ),
            history,
        )
        == []
    )
    assert (
        check_historical_tax_rate(
            InvoiceExtraction(
                document_type="invoice",
                currency="GBP",
                subtotal=Decimal("0.00"),
                tax=Decimal("0.00"),
            ),
            history,
        )
        == []
    )
    # Sparse history (< 3)
    assert (
        check_historical_tax_rate(
            InvoiceExtraction(
                document_type="invoice",
                currency="GBP",
                subtotal=Decimal("100.00"),
                tax=Decimal("0.00"),
            ),
            history[:2],
        )
        == []
    )
    # Mixed-rate history
    mixed_history = _tax_history(
        ("100.00", "10.00"), ("100.00", "20.00"), ("100.00", "20.00")
    )
    assert (
        check_historical_tax_rate(
            InvoiceExtraction(
                document_type="invoice",
                currency="GBP",
                subtotal=Decimal("100.00"),
                tax=Decimal("15.00"),
            ),
            mixed_history,
        )
        == []
    )
    # Within default tolerance (0.2040 vs 0.2000 <= 0.005)
    assert (
        check_historical_tax_rate(
            InvoiceExtraction(
                document_type="invoice",
                currency="GBP",
                subtotal=Decimal("100.00"),
                tax=Decimal("20.40"),
            ),
            history,
        )
        == []
    )
    with pytest.raises(ValueError, match="tolerance"):
        check_historical_tax_rate(
            InvoiceExtraction(document_type="invoice", currency="GBP"),
            history,
            tolerance=Decimal("-0.01"),
        )


def test_historical_tax_rate_flags_shift_and_preserves_immutability() -> None:
    from decimal import Decimal

    history = _tax_history(
        ("100.00", "20.00"), ("200.00", "40.00"), ("150.00", "30.00")
    )
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="GBP",
        subtotal=Decimal("100.00"),
        tax=Decimal("0.00"),
    )
    snapshot = invoice.model_copy(deep=True)
    findings = check_historical_tax_rate(invoice, history)

    assert invoice == snapshot
    assert len(findings) == 1
    finding = findings[0]
    assert finding.finding_type == "historical_tax_rate_mismatch"
    assert finding.severity == "medium"
    assert finding.comparison_source == "vendor_history"
    assert finding.observed_value == "0.00%"
    assert finding.expected_value == "20.00%"
    assert finding.historical_sample_size == 3
    assert finding.details == {
        "field": "tax",
        "currency": "GBP",
        "observed_tax_rate": "0.0000",
        "expected_tax_rate": "0.2000",
        "tolerance": "0.005",
    }


def test_verification_service_routes_historical_tax_rate_mismatch_to_review() -> None:
    from datetime import date
    from decimal import Decimal

    from veridoc.processing.verdict import derive_verdict
    from veridoc.verification.service import VerificationService

    class _TaxHistoryRepo:
        def list_vendor_invoices(self, vendor_key: str) -> list[HistoricalInvoice]:
            return _tax_history(
                ("100.00", "20.00"), ("200.00", "40.00"), ("150.00", "30.00")
            )

        def get_purchase_order(self, vendor_key: str, po_number: str) -> object | None:
            return None

    service = VerificationService(repository=_TaxHistoryRepo())  # type: ignore[arg-type]
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        invoice_number="INV-901",
        invoice_date=date(2026, 11, 20),
        currency="GBP",
        subtotal=Decimal("100.00"),
        tax=Decimal("5.00"),
        total=Decimal("105.00"),
    )
    result = service.verify(invoice, reference_date=date(2026, 11, 23))
    assert any(
        f.finding_type == "historical_tax_rate_mismatch" for f in result.findings
    )
    assert derive_verdict(result).status == "review_required"


def _discount_history(
    *pairs: tuple[str, str], currency: str = "USD"
) -> list[HistoricalInvoice]:
    from decimal import Decimal

    return [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-D{index}",
            currency=currency,
            subtotal=Decimal(subtotal),
            discount=Decimal(discount),
        )
        for index, (subtotal, discount) in enumerate(pairs, start=1)
    ]


def test_historical_discount_rate_skips_absent_invalid_sparse_mixed_and_within_tolerance() -> (
    None
):
    from decimal import Decimal

    import pytest

    history = _discount_history(
        ("100.00", "10.00"), ("200.00", "20.00"), ("150.00", "15.00")
    )

    with pytest.raises(ValueError, match="non-negative"):
        check_historical_discount_rate(
            InvoiceExtraction(document_type="invoice"),
            history,
            tolerance=Decimal("-0.01"),
        )

    for candidate in (
        InvoiceExtraction(
            document_type="invoice",
            subtotal=Decimal("100.00"),
            discount=Decimal("0.00"),
        ),
        InvoiceExtraction(
            document_type="invoice",
            currency="USD",
            subtotal=Decimal("100.00"),
        ),
        InvoiceExtraction(
            document_type="invoice",
            currency="USD",
            subtotal=Decimal("0.00"),
            discount=Decimal("0.00"),
        ),
        InvoiceExtraction(
            document_type="invoice",
            currency="USD",
            subtotal=Decimal("100.00"),
            discount=Decimal("-5.00"),
        ),
        InvoiceExtraction(
            document_type="invoice",
            currency="USD",
            subtotal=Decimal("100.00"),
            discount=Decimal("120.00"),
        ),
    ):
        assert check_historical_discount_rate(candidate, history) == []

    # Sparse history (< 3) and mixed-rate history emit []
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        subtotal=Decimal("100.00"),
        discount=Decimal("0.00"),
    )
    assert check_historical_discount_rate(invoice, history[:2]) == []
    mixed = _discount_history(
        ("100.00", "10.00"), ("100.00", "0.00"), ("100.00", "10.00")
    )
    assert check_historical_discount_rate(invoice, mixed) == []

    # Different-currency history ignored; within tolerance passes
    eur_history = _discount_history(
        ("100.00", "10.00"), ("200.00", "20.00"), ("150.00", "15.00"), currency="EUR"
    )
    assert check_historical_discount_rate(invoice, eur_history) == []
    within = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        subtotal=Decimal("100.00"),
        discount=Decimal("10.40"),
    )
    assert check_historical_discount_rate(within, history) == []


def test_historical_discount_rate_flags_shift_and_preserves_immutability() -> None:
    from decimal import Decimal

    history = _discount_history(
        ("100.00", "10.00"), ("200.00", "20.00"), ("150.00", "15.00")
    )
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        subtotal=Decimal("100.00"),
        discount=Decimal("0.00"),
    )
    snapshot = invoice.model_copy(deep=True)

    findings = check_historical_discount_rate(invoice, history)

    assert invoice == snapshot
    assert len(findings) == 1
    finding = findings[0]
    assert finding.finding_type == "historical_discount_rate_mismatch"
    assert finding.severity == "medium"
    assert finding.comparison_source == "vendor_history"
    assert finding.observed_value == "0.00%"
    assert finding.expected_value == "10.00%"
    assert finding.historical_sample_size == 3
    assert finding.details == {
        "field": "discount",
        "currency": "USD",
        "observed_discount_rate": "0.0000",
        "expected_discount_rate": "0.1000",
        "tolerance": "0.005",
    }


def test_verification_service_routes_historical_discount_rate_mismatch_to_review(
    tmp_path,
) -> None:
    from datetime import date
    from decimal import Decimal

    from veridoc.persistence.sqlite import SQLiteInvoiceRepository
    from veridoc.processing.verdict import derive_verdict
    from veridoc.verification.service import VerificationService

    repository = SQLiteInvoiceRepository(tmp_path / "reference.db")
    repository.initialize()
    for index, (subtotal, discount) in enumerate(
        (("100.00", "10.00"), ("200.00", "20.00"), ("150.00", "15.00")), start=1
    ):
        repository.add_invoice(
            HistoricalInvoice(
                vendor_key="fictional-supplies",
                invoice_number=f"INV-D{index}",
                invoice_date=date(2026, 11, index),
                currency="USD",
                subtotal=Decimal(subtotal),
                discount=Decimal(discount),
                total=Decimal(subtotal) - Decimal(discount),
            )
        )

    service = VerificationService(repository=repository)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        invoice_number="INV-D99",
        invoice_date=date(2026, 11, 20),
        currency="USD",
        subtotal=Decimal("100.00"),
        discount=Decimal("0.00"),
        total=Decimal("100.00"),
    )
    result = service.verify(invoice, reference_date=date(2026, 11, 25))
    assert any(
        finding.finding_type == "historical_discount_rate_mismatch"
        for finding in result.findings
    )
    assert derive_verdict(result).status == "review_required"


def _po_history(
    *po_numbers: str | None, currency: str = "USD"
) -> list[HistoricalInvoice]:
    return [
        HistoricalInvoice(
            vendor_key="fictional-supplies",
            invoice_number=f"INV-PO{index}",
            purchase_order_number=po_number,
            currency=currency,
        )
        for index, po_number in enumerate(po_numbers, start=1)
    ]


def test_historical_po_presence_skips_present_po_absent_currency_sparse_and_mixed() -> (
    None
):
    consistent = _po_history("PO-1", "PO-2", "PO-3")

    assert (
        check_historical_purchase_order_presence(
            InvoiceExtraction(document_type="invoice"),
            consistent,
        )
        == []
    )
    assert (
        check_historical_purchase_order_presence(
            InvoiceExtraction(
                document_type="invoice",
                currency="USD",
                purchase_order_number="PO-4",
            ),
            consistent,
        )
        == []
    )

    missing_po = InvoiceExtraction(document_type="invoice", currency="USD")
    assert check_historical_purchase_order_presence(missing_po, consistent[:2]) == []
    assert (
        check_historical_purchase_order_presence(
            missing_po, _po_history("PO-1", None, "PO-3")
        )
        == []
    )
    assert (
        check_historical_purchase_order_presence(
            missing_po, _po_history("PO-1", "PO-2", "PO-3", currency="EUR")
        )
        == []
    )


def test_historical_po_presence_flags_missing_or_blank_po_and_preserves_immutability() -> (
    None
):
    consistent = _po_history("PO-1", "PO-2", "PO-3")
    for raw_po in (None, "   "):
        invoice = InvoiceExtraction(
            document_type="invoice",
            currency="USD",
            purchase_order_number=raw_po,
        )
        snapshot = invoice.model_copy(deep=True)
        findings = check_historical_purchase_order_presence(invoice, consistent)

        assert invoice == snapshot
        assert len(findings) == 1
        finding = findings[0]
        assert finding.finding_type == "missing_historical_field"
        assert finding.severity == "medium"
        assert finding.comparison_source == "vendor_history"
        assert finding.observed_value is None
        assert finding.expected_value == "purchase_order_number"
        assert finding.historical_sample_size == 3
        assert finding.details == {
            "field": "purchase_order_number",
            "currency": "USD",
        }


def test_verification_service_routes_missing_historical_po_to_review(tmp_path) -> None:
    from datetime import date
    from decimal import Decimal

    from veridoc.persistence.sqlite import SQLiteInvoiceRepository
    from veridoc.processing.verdict import derive_verdict
    from veridoc.verification.service import VerificationService

    repository = SQLiteInvoiceRepository(tmp_path / "reference.db")
    repository.initialize()
    for index in range(1, 4):
        repository.add_invoice(
            HistoricalInvoice(
                vendor_key="fictional-supplies",
                invoice_number=f"INV-PO{index}",
                purchase_order_number=f"PO-10{index}",
                invoice_date=date(2026, 11, index),
                currency="USD",
                total=Decimal("100.00"),
            )
        )

    service = VerificationService(repository=repository)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        invoice_number="INV-PO99",
        purchase_order_number=None,
        invoice_date=date(2026, 11, 20),
        currency="USD",
        total=Decimal("100.00"),
    )
    result = service.verify(invoice, reference_date=date(2026, 11, 25))
    assert any(
        finding.finding_type == "missing_historical_field"
        and finding.details.get("field") == "purchase_order_number"
        for finding in result.findings
    )
    assert derive_verdict(result).status == "review_required"


def _credit_window_history(
    *windows_days: int | None,
    currency: str | None = "USD",
) -> list[HistoricalInvoice]:
    from datetime import date, timedelta

    base_date = date(2026, 1, 1)
    records: list[HistoricalInvoice] = []
    for index, window in enumerate(windows_days, start=1):
        issue = base_date + timedelta(days=index * 5)
        records.append(
            HistoricalInvoice(
                vendor_key="fictional-supplies",
                invoice_number=f"INV-CW{index}",
                invoice_date=issue if window is not None else None,
                due_date=(
                    issue + timedelta(days=window) if window is not None else None
                ),
                currency=currency,
            )
        )
    return records


def test_historical_credit_window_skips_absent_inverted_sparse_variable_and_within_tolerance() -> (
    None
):
    from datetime import date

    consistent = _credit_window_history(30, 31, 29)

    assert (
        check_historical_credit_window(
            InvoiceExtraction(
                document_type="invoice",
                currency=None,
                invoice_date=date(2026, 11, 1),
                due_date=date(2026, 11, 6),
            ),
            consistent,
        )
        == []
    )
    assert (
        check_historical_credit_window(
            InvoiceExtraction(
                document_type="invoice",
                currency="USD",
                invoice_date=date(2026, 11, 1),
                due_date=None,
            ),
            consistent,
        )
        == []
    )
    assert (
        check_historical_credit_window(
            InvoiceExtraction(
                document_type="invoice",
                currency="USD",
                invoice_date=date(2026, 11, 10),
                due_date=date(2026, 11, 5),
            ),
            consistent,
        )
        == []
    )
    accelerated = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        invoice_date=date(2026, 11, 1),
        due_date=date(2026, 11, 6),
    )
    assert check_historical_credit_window(accelerated, consistent[:2]) == []
    assert (
        check_historical_credit_window(
            accelerated, _credit_window_history(30, 30, 30, currency="EUR")
        )
        == []
    )
    assert (
        check_historical_credit_window(
            accelerated, _credit_window_history(30, 30, None, -5)
        )
        == []
    )
    assert (
        check_historical_credit_window(accelerated, _credit_window_history(15, 30, 45))
        == []
    )
    # Exact boundary within default 3-day tolerance (30 +/- 3 => 27 and 33)
    assert (
        check_historical_credit_window(
            InvoiceExtraction(
                document_type="invoice",
                currency="USD",
                invoice_date=date(2026, 11, 1),
                due_date=date(2026, 11, 28),
            ),
            consistent,
        )
        == []
    )
    assert (
        check_historical_credit_window(
            InvoiceExtraction(
                document_type="invoice",
                currency="USD",
                invoice_date=date(2026, 11, 1),
                due_date=date(2026, 12, 4),
            ),
            consistent,
        )
        == []
    )


def test_historical_credit_window_flags_accelerated_and_extended_windows() -> None:
    from datetime import date

    consistent = _credit_window_history(30, 30, 30)

    accelerated_invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        invoice_date=date(2026, 11, 1),
        due_date=date(2026, 11, 2),
    )
    accelerated = check_historical_credit_window(accelerated_invoice, consistent)
    assert len(accelerated) == 1
    assert accelerated[0].finding_type == "historical_credit_window_mismatch"
    assert accelerated[0].severity == "high"
    assert accelerated[0].comparison_source == "vendor_history"
    assert accelerated[0].observed_value == "1 day"
    assert accelerated[0].expected_value == "30 days"
    assert accelerated[0].historical_sample_size == 3
    assert "shorter" in accelerated[0].explanation
    assert accelerated[0].details == {
        "field": "due_date",
        "currency": "USD",
        "observed_credit_window_days": 1,
        "expected_credit_window_days": 30,
        "discrepancy_days": -29,
        "tolerance_days": 3,
        "is_accelerated": True,
    }

    extended_invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        invoice_date=date(2026, 11, 1),
        due_date=date(2027, 1, 30),
    )
    extended = check_historical_credit_window(extended_invoice, consistent)
    assert len(extended) == 1
    assert extended[0].finding_type == "historical_credit_window_mismatch"
    assert extended[0].severity == "medium"
    assert extended[0].observed_value == "90 days"
    assert extended[0].expected_value == "30 days"
    assert "longer" in extended[0].explanation
    assert extended[0].details["discrepancy_days"] == 60
    assert extended[0].details["is_accelerated"] is False


def test_historical_credit_window_preserves_immutability_and_validates_tolerance() -> (
    None
):
    from datetime import date

    import pytest

    consistent = _credit_window_history(30, 30, 30)
    invoice = InvoiceExtraction(
        document_type="invoice",
        currency="USD",
        invoice_date=date(2026, 11, 1),
        due_date=date(2026, 12, 2),
    )
    invoice_snapshot = invoice.model_copy(deep=True)
    history_snapshot = [item.model_copy(deep=True) for item in consistent]

    # Within default 3-day tolerance, but flagged under strict tolerance_days=0
    assert check_historical_credit_window(invoice, consistent) == []
    strict = check_historical_credit_window(invoice, consistent, tolerance_days=0)
    assert len(strict) == 1
    assert strict[0].details["tolerance_days"] == 0
    assert strict[0].details["discrepancy_days"] == 1
    assert invoice == invoice_snapshot
    assert consistent == history_snapshot

    with pytest.raises(ValueError, match="non-negative"):
        check_historical_credit_window(invoice, consistent, tolerance_days=-1)


def test_verification_service_routes_historical_credit_window_mismatch_to_review(
    tmp_path,
) -> None:
    from datetime import date, timedelta
    from decimal import Decimal

    from veridoc.persistence.sqlite import SQLiteInvoiceRepository
    from veridoc.processing.verdict import derive_verdict
    from veridoc.verification.service import VerificationService

    repository = SQLiteInvoiceRepository(tmp_path / "reference.db")
    repository.initialize()
    for index in range(1, 4):
        issue = date(2026, 9, index * 5)
        repository.add_invoice(
            HistoricalInvoice(
                vendor_key="fictional-supplies",
                invoice_number=f"INV-CW{index}",
                invoice_date=issue,
                due_date=issue + timedelta(days=30),
                currency="USD",
                total=Decimal("100.00"),
            )
        )

    service = VerificationService(repository=repository)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Fictional Supplies",
        invoice_number="INV-CW99",
        invoice_date=date(2026, 11, 20),
        due_date=date(2026, 11, 25),
        currency="USD",
        total=Decimal("100.00"),
    )
    result = service.verify(invoice, reference_date=date(2026, 11, 22))
    assert any(
        finding.finding_type == "historical_credit_window_mismatch"
        and finding.severity == "high"
        and finding.details.get("is_accelerated") is True
        for finding in result.findings
    )
    assert derive_verdict(result).status == "review_required"
