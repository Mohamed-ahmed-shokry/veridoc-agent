"""Checks for historically consistent invoice fields."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Final

from veridoc.extraction.models import InvoiceExtraction
from veridoc.verification.history import MINIMUM_HISTORY_SAMPLE_SIZE
from veridoc.verification.models import FindingSeverity, VerificationFinding
from veridoc.verification.references import HistoricalInvoice


def _normalize_payment_terms(raw_value: str | None) -> str | None:
    if raw_value is None:
        return None
    collapsed = " ".join(raw_value.split())
    return collapsed.casefold() if collapsed else None


def check_payment_terms(
    invoice: InvoiceExtraction, history: list[HistoricalInvoice]
) -> list[VerificationFinding]:
    """Report changed or missing payment terms when history is consistent."""
    historical_terms: list[tuple[str, str]] = []
    for historical_invoice in history:
        if historical_invoice.currency != invoice.currency:
            continue
        raw_terms = historical_invoice.payment_terms
        normalized = _normalize_payment_terms(raw_terms)
        if raw_terms is not None and normalized is not None:
            historical_terms.append((" ".join(raw_terms.split()), normalized))
    if len(historical_terms) < MINIMUM_HISTORY_SAMPLE_SIZE:
        return _insufficient_history(invoice, len(historical_terms))
    if len({normalized for _, normalized in historical_terms}) != 1:
        return []

    expected_terms, expected_normalized = historical_terms[0]
    observed_normalized = _normalize_payment_terms(invoice.payment_terms)
    if observed_normalized is None:
        return [
            VerificationFinding(
                finding_type="missing_historical_field",
                severity="low",
                explanation="Payment terms are absent despite a consistent vendor history.",
                comparison_source="vendor_history",
                deterministic_rule="historically_consistent_payment_terms must be present",
                expected_value=expected_terms,
                historical_sample_size=len(historical_terms),
                details={"field": "payment_terms"},
            )
        ]
    if observed_normalized == expected_normalized:
        return []
    return [
        VerificationFinding(
            finding_type="payment_terms_changed",
            severity="medium",
            explanation="Payment terms differ from the vendor's consistent history.",
            comparison_source="vendor_history",
            deterministic_rule="payment_terms == historical_consistent_value",
            observed_value=invoice.payment_terms,
            expected_value=expected_terms,
            historical_sample_size=len(historical_terms),
            details={"field": "payment_terms"},
        )
    ]


def _insufficient_history(
    invoice: InvoiceExtraction, sample_size: int
) -> list[VerificationFinding]:
    if _normalize_payment_terms(invoice.payment_terms) is None:
        return []
    return [
        VerificationFinding(
            finding_type="insufficient_history",
            severity="info",
            explanation="There are not enough payment-term observations for a reliable comparison.",
            comparison_source="vendor_history",
            deterministic_rule=f"sample_size >= {MINIMUM_HISTORY_SAMPLE_SIZE}",
            observed_value=invoice.payment_terms,
            historical_sample_size=sample_size,
            details={
                "metric": "payment_terms",
                "required_sample_size": MINIMUM_HISTORY_SAMPLE_SIZE,
            },
        )
    ]


def check_historical_currency(
    invoice: InvoiceExtraction, history: Sequence[HistoricalInvoice]
) -> list[VerificationFinding]:
    """Flag invoices whose currency diverges from a vendor's consistent history."""
    if invoice.currency is None or not invoice.currency.strip():
        return []

    historical_currencies = [
        historical_invoice.currency.strip().upper()
        for historical_invoice in history
        if historical_invoice.currency is not None
        and historical_invoice.currency.strip()
    ]
    if len(historical_currencies) < MINIMUM_HISTORY_SAMPLE_SIZE:
        return []
    if len(set(historical_currencies)) != 1:
        return []

    expected_currency = historical_currencies[0]
    observed_currency = invoice.currency.strip().upper()
    if observed_currency == expected_currency:
        return []

    return [
        VerificationFinding(
            finding_type="historical_currency_mismatch",
            severity="medium",
            explanation=(
                f"Invoice currency '{observed_currency}' differs from the vendor's "
                f"consistent historical invoicing currency '{expected_currency}'."
            ),
            comparison_source="vendor_history",
            deterministic_rule="currency == historical_consistent_currency",
            observed_value=observed_currency,
            expected_value=expected_currency,
            historical_sample_size=len(historical_currencies),
            details={
                "field": "currency",
                "observed_currency": observed_currency,
                "expected_currency": expected_currency,
            },
        )
    ]


TAX_RATE_TOLERANCE: Final[Decimal] = Decimal("0.005")
TAX_RATE_PRECISION: Final[Decimal] = Decimal("0.0001")
_PERCENT_PRECISION: Final[Decimal] = Decimal("0.01")


def _derive_tax_rate(
    subtotal: Decimal | None,
    tax: Decimal | None,
) -> Decimal | None:
    if subtotal is None or tax is None or subtotal <= Decimal(0) or tax < Decimal(0):
        return None
    try:
        return (tax / subtotal).quantize(TAX_RATE_PRECISION)
    except (InvalidOperation, ZeroDivisionError):
        return None


def _format_rate_percent(rate: Decimal) -> str:
    return f"{(rate * Decimal(100)).quantize(_PERCENT_PRECISION)}%"


def check_historical_tax_rate(
    invoice: InvoiceExtraction,
    history: Sequence[HistoricalInvoice],
    *,
    tolerance: Decimal = TAX_RATE_TOLERANCE,
) -> list[VerificationFinding]:
    """Flag invoices whose effective tax rate shifts from consistent history."""
    if tolerance < Decimal(0):
        raise ValueError("tolerance must be non-negative.")
    if invoice.currency is None:
        return []

    observed_rate = _derive_tax_rate(invoice.subtotal, invoice.tax)
    if observed_rate is None:
        return []

    historical_rates: list[Decimal] = []
    for historical_invoice in history:
        if historical_invoice.currency != invoice.currency:
            continue
        rate = _derive_tax_rate(historical_invoice.subtotal, historical_invoice.tax)
        if rate is not None:
            historical_rates.append(rate)

    if len(historical_rates) < MINIMUM_HISTORY_SAMPLE_SIZE:
        return []

    if max(historical_rates) - min(historical_rates) > tolerance:
        return []

    expected_rate = (
        sum(historical_rates, start=Decimal(0)) / len(historical_rates)
    ).quantize(TAX_RATE_PRECISION)
    if abs(observed_rate - expected_rate) <= tolerance:
        return []

    observed_pct = _format_rate_percent(observed_rate)
    expected_pct = _format_rate_percent(expected_rate)
    return [
        VerificationFinding(
            finding_type="historical_tax_rate_mismatch",
            severity="medium",
            explanation=(
                f"Effective tax rate {observed_pct} differs from the vendor's "
                f"consistent historical tax rate {expected_pct}."
            ),
            comparison_source="vendor_history",
            deterministic_rule=f"abs(tax / subtotal - historical_tax_rate) <= {tolerance}",
            observed_value=observed_pct,
            expected_value=expected_pct,
            historical_sample_size=len(historical_rates),
            details={
                "field": "tax",
                "currency": invoice.currency,
                "observed_tax_rate": str(observed_rate),
                "expected_tax_rate": str(expected_rate),
                "tolerance": str(tolerance),
            },
        )
    ]


DISCOUNT_RATE_TOLERANCE: Final[Decimal] = Decimal("0.005")
DISCOUNT_RATE_PRECISION: Final[Decimal] = Decimal("0.0001")


def _derive_discount_rate(
    subtotal: Decimal | None,
    discount: Decimal | None,
) -> Decimal | None:
    if (
        subtotal is None
        or discount is None
        or subtotal <= Decimal(0)
        or discount < Decimal(0)
        or discount > subtotal
    ):
        return None
    try:
        return (discount / subtotal).quantize(DISCOUNT_RATE_PRECISION)
    except (InvalidOperation, ZeroDivisionError):
        return None


def check_historical_discount_rate(
    invoice: InvoiceExtraction,
    history: Sequence[HistoricalInvoice],
    *,
    tolerance: Decimal = DISCOUNT_RATE_TOLERANCE,
) -> list[VerificationFinding]:
    """Flag invoices whose effective discount rate shifts from consistent history."""
    if tolerance < Decimal(0):
        raise ValueError("tolerance must be non-negative.")
    if invoice.currency is None:
        return []

    observed_rate = _derive_discount_rate(invoice.subtotal, invoice.discount)
    if observed_rate is None:
        return []

    historical_rates: list[Decimal] = []
    for historical_invoice in history:
        if historical_invoice.currency != invoice.currency:
            continue
        rate = _derive_discount_rate(
            historical_invoice.subtotal, historical_invoice.discount
        )
        if rate is not None:
            historical_rates.append(rate)

    if len(historical_rates) < MINIMUM_HISTORY_SAMPLE_SIZE:
        return []

    if max(historical_rates) - min(historical_rates) > tolerance:
        return []

    expected_rate = (
        sum(historical_rates, start=Decimal(0)) / len(historical_rates)
    ).quantize(DISCOUNT_RATE_PRECISION)
    if abs(observed_rate - expected_rate) <= tolerance:
        return []

    observed_pct = _format_rate_percent(observed_rate)
    expected_pct = _format_rate_percent(expected_rate)
    return [
        VerificationFinding(
            finding_type="historical_discount_rate_mismatch",
            severity="medium",
            explanation=(
                f"Effective discount rate {observed_pct} differs from the vendor's "
                f"consistent historical discount rate {expected_pct}."
            ),
            comparison_source="vendor_history",
            deterministic_rule=(
                f"abs(discount / subtotal - historical_discount_rate) <= {tolerance}"
            ),
            observed_value=observed_pct,
            expected_value=expected_pct,
            historical_sample_size=len(historical_rates),
            details={
                "field": "discount",
                "currency": invoice.currency,
                "observed_discount_rate": str(observed_rate),
                "expected_discount_rate": str(expected_rate),
                "tolerance": str(tolerance),
            },
        )
    ]


def check_historical_purchase_order_presence(
    invoice: InvoiceExtraction,
    history: Sequence[HistoricalInvoice],
) -> list[VerificationFinding]:
    """Flag omitted PO numbers when all comparable vendor history carries a PO."""
    if invoice.currency is None:
        return []
    if (
        invoice.purchase_order_number is not None
        and invoice.purchase_order_number.strip()
    ):
        return []

    comparable_history = [
        historical_invoice
        for historical_invoice in history
        if historical_invoice.currency == invoice.currency
    ]
    if len(comparable_history) < MINIMUM_HISTORY_SAMPLE_SIZE:
        return []
    if not all(
        historical_invoice.purchase_order_number is not None
        and bool(historical_invoice.purchase_order_number.strip())
        for historical_invoice in comparable_history
    ):
        return []

    return [
        VerificationFinding(
            finding_type="missing_historical_field",
            severity="medium",
            explanation=(
                "Purchase order number is absent despite every comparable "
                "historical invoice for this vendor referencing a purchase order."
            ),
            comparison_source="vendor_history",
            deterministic_rule=(
                "historically_consistent_purchase_order_number must be present"
            ),
            observed_value=None,
            expected_value="purchase_order_number",
            historical_sample_size=len(comparable_history),
            details={
                "field": "purchase_order_number",
                "currency": invoice.currency,
            },
        )
    ]


CREDIT_WINDOW_TOLERANCE_DAYS: Final[int] = 3


def _derive_credit_window_days(
    invoice_date: date | None,
    due_date: date | None,
) -> int | None:
    if invoice_date is None or due_date is None:
        return None
    days = (due_date - invoice_date).days
    if days < 0:
        return None
    return days


def _format_days(days: int) -> str:
    return f"{days} day" if days == 1 else f"{days} days"


def check_historical_credit_window(
    invoice: InvoiceExtraction,
    history: Sequence[HistoricalInvoice],
    *,
    tolerance_days: int = CREDIT_WINDOW_TOLERANCE_DAYS,
) -> list[VerificationFinding]:
    """Flag invoices whose credit window diverges from consistent vendor history."""
    if tolerance_days < 0:
        raise ValueError("tolerance_days must be non-negative.")
    if invoice.currency is None:
        return []

    observed_days = _derive_credit_window_days(invoice.invoice_date, invoice.due_date)
    if observed_days is None:
        return []

    historical_windows: list[int] = []
    for historical_invoice in history:
        if historical_invoice.currency != invoice.currency:
            continue
        window = _derive_credit_window_days(
            historical_invoice.invoice_date, historical_invoice.due_date
        )
        if window is not None:
            historical_windows.append(window)

    if len(historical_windows) < MINIMUM_HISTORY_SAMPLE_SIZE:
        return []

    if max(historical_windows) - min(historical_windows) > tolerance_days:
        return []

    expected_days = int(
        (
            Decimal(sum(historical_windows)) / Decimal(len(historical_windows))
        ).to_integral_value(rounding=ROUND_HALF_UP)
    )
    discrepancy_days = observed_days - expected_days
    if abs(discrepancy_days) <= tolerance_days:
        return []

    is_accelerated = discrepancy_days < 0
    severity: FindingSeverity = "high" if is_accelerated else "medium"
    observed_label = _format_days(observed_days)
    expected_label = _format_days(expected_days)
    direction = "shorter" if is_accelerated else "longer"
    return [
        VerificationFinding(
            finding_type="historical_credit_window_mismatch",
            severity=severity,
            explanation=(
                f"Invoice credit window of {observed_label} is {direction} than the "
                f"vendor's consistent historical credit window of {expected_label}."
            ),
            comparison_source="vendor_history",
            deterministic_rule=(
                f"abs((due_date - invoice_date).days - historical_credit_window_days) "
                f"<= {tolerance_days}"
            ),
            observed_value=observed_label,
            expected_value=expected_label,
            historical_sample_size=len(historical_windows),
            details={
                "field": "due_date",
                "currency": invoice.currency,
                "observed_credit_window_days": observed_days,
                "expected_credit_window_days": expected_days,
                "discrepancy_days": discrepancy_days,
                "tolerance_days": tolerance_days,
                "is_accelerated": is_accelerated,
            },
        )
    ]
