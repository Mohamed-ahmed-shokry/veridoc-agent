"""Typed outputs produced by deterministic invoice verification."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from veridoc.vendors.models import VendorResolutionResult

ComparisonSource = Literal[
    "invoice_fields",
    "invoice_line_items",
    "purchase_order",
    "vendor_history",
    "invoice_register",
    "vendor_registry",
]
FindingSeverity = Literal["info", "low", "medium", "high"]
FindingType = Literal[
    "invoice_total_mismatch",
    "line_item_amount_mismatch",
    "line_items_subtotal_mismatch",
    "invoice_date_after_due_date",
    "purchase_order_mismatch",
    "duplicate_invoice_number",
    "historical_total_outlier",
    "historical_line_item_price_outlier",
    "historical_line_item_quantity_outlier",
    "new_line_item",
    "rare_line_item",
    "payment_terms_changed",
    "missing_historical_field",
    "insufficient_history",
    "unregistered_vendor",
    "suspended_vendor",
    "vendor_bank_account_mismatch",
    "vendor_tax_id_mismatch",
    "stale_invoice",
    "future_invoice_date",
    "duplicate_line_item",
    "non_positive_invoice_total",
    "non_positive_line_item",
    "non_positive_subtotal",
    "negative_tax",
    "invalid_discount",
    "rounding_discrepancy",
    "payment_terms_due_date_mismatch",
    "excessive_due_date_window",
    "unsupported_document_type",
    "extraction_uncertainty",
    "missing_required_field",
    "incomplete_line_item",
    "invalid_bank_account",
    "invalid_tax_id",
    "invalid_currency",
    "excessive_tax",
    "invalid_invoice_number",
    "tax_id_bank_country_mismatch",
    "invalid_purchase_order_number",
    "low_ocr_confidence",
    "low_extraction_confidence",
    "ungrounded_extracted_field",
    "vendor_name_mismatch",
    "historical_currency_mismatch",
    "historical_tax_rate_mismatch",
    "potential_duplicate_invoice",
    "historical_discount_rate_mismatch",
    "historical_credit_window_mismatch",
    "shared_vendor_bank_account",
    "shared_vendor_tax_id",
]


class VerificationFinding(BaseModel):
    """One deterministic finding and the data used to derive it."""

    model_config = ConfigDict(extra="forbid")

    finding_type: FindingType
    severity: FindingSeverity
    explanation: str = Field(min_length=1)
    comparison_source: ComparisonSource
    deterministic_rule: str = Field(min_length=1)
    observed_value: str | None = None
    expected_value: str | None = None
    expected_range: tuple[str, str] | None = None
    historical_sample_size: int | None = Field(default=None, ge=0)
    historical_mean: Decimal | None = None
    historical_standard_deviation: Decimal | None = None
    z_score: Decimal | None = None
    details: dict[str, str | int | float | bool | None] = Field(default_factory=dict)


class VerificationResult(BaseModel):
    """All deterministic findings for one extracted invoice."""

    model_config = ConfigDict(extra="forbid")

    findings: list[VerificationFinding] = Field(default_factory=list)
    vendor_resolution: VendorResolutionResult | None = None
