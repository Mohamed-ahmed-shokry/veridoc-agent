"""Tests for deterministic vendor registry and bank reconciliation rules."""

from pathlib import Path

from veridoc.extraction.models import InvoiceExtraction
from veridoc.persistence.sqlite import SQLiteInvoiceRepository
from veridoc.vendors.models import (
    VendorBankAccount,
    VendorEntity,
    VendorResolutionResult,
    VendorTaxId,
    derive_canonical_vendor_key,
)
from veridoc.verification.service import VerificationService
from veridoc.verification.vendor_rules import (
    check_shared_vendor_bank_account,
    check_shared_vendor_tax_id,
    check_vendor_name,
    check_vendor_registration,
    check_vendor_registry,
    check_vendor_tax_id,
)


def _setup_repository(tmp_path: Path) -> SQLiteInvoiceRepository:
    repo = SQLiteInvoiceRepository(tmp_path / "reference.sqlite")
    repo.initialize()

    active_vendor = VendorEntity(
        vendor_id="vnd_001",
        legal_name="Acme Corporation Ltd",
        canonical_key=derive_canonical_vendor_key("Acme Corporation Ltd"),
        status="active",
        aliases=["Acme Corp"],
        bank_accounts=[
            VendorBankAccount(
                account_number="12345678",
                bank_code="BARC",
                iban="GB74BARC20000012345678",
            )
        ],
        tax_ids=[
            VendorTaxId(tax_id="GB 123 4567 89", tax_type="VAT", country_code="GB")
        ],
    )
    suspended_vendor = VendorEntity(
        vendor_id="vnd_002",
        legal_name="Blocked Supplier Inc",
        canonical_key=derive_canonical_vendor_key("Blocked Supplier Inc"),
        status="suspended",
        aliases=[],
        bank_accounts=[
            VendorBankAccount(account_number="99999999", iban="GB82HSBC99999999")
        ],
        tax_ids=[VendorTaxId(tax_id="GB999999999", tax_type="VAT")],
    )
    repo.add_vendor(active_vendor)
    repo.add_vendor(suspended_vendor)
    return repo


def test_check_vendor_registration_flags_unknown_vendor(tmp_path: Path) -> None:
    repo = _setup_repository(tmp_path)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Unknown Unregistered Supplier Ltd",
    )
    findings, resolution = check_vendor_registry(invoice, repo)
    assert resolution is not None
    assert resolution.confidence == "unresolved"

    reg_findings = [f for f in findings if f.finding_type == "unregistered_vendor"]
    assert len(reg_findings) == 1
    assert reg_findings[0].severity == "medium"
    assert reg_findings[0].comparison_source == "vendor_registry"
    assert "Unknown Unregistered Supplier Ltd" in reg_findings[0].explanation


def test_check_vendor_registration_silent_on_no_vendor_data() -> None:
    invoice = InvoiceExtraction(document_type="invoice")
    findings = check_vendor_registration(
        resolution=None,
        invoice=invoice,
    )
    assert findings == []

    # With confidence unresolved and no vendor data
    from veridoc.vendors.models import VendorResolutionResult

    res = VendorResolutionResult(confidence="unresolved", score=0.0)
    assert check_vendor_registration(res, invoice) == []


def test_check_vendor_status_flags_suspended_vendor(tmp_path: Path) -> None:
    repo = _setup_repository(tmp_path)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Blocked Supplier Inc",
    )
    findings, resolution = check_vendor_registry(invoice, repo)
    assert resolution is not None
    assert resolution.resolved_vendor_id == "vnd_002"

    suspended_findings = [f for f in findings if f.finding_type == "suspended_vendor"]
    assert len(suspended_findings) == 1
    assert suspended_findings[0].severity == "high"
    assert "suspended" in suspended_findings[0].explanation


def test_check_vendor_bank_account_mismatch_flags_spoofed_account(
    tmp_path: Path,
) -> None:
    repo = _setup_repository(tmp_path)
    # Correct vendor name, but fraudulent remit-to account
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_bank_account="99887766",  # Attacker's redirected bank account
    )
    findings, resolution = check_vendor_registry(invoice, repo)
    assert resolution is not None
    assert resolution.resolved_vendor_id == "vnd_001"

    bank_findings = [
        f for f in findings if f.finding_type == "vendor_bank_account_mismatch"
    ]
    assert len(bank_findings) == 1
    assert bank_findings[0].severity == "high"
    assert "99887766" in bank_findings[0].explanation
    assert bank_findings[0].observed_value == "99887766"


def test_check_vendor_bank_account_matches_verified_iban(tmp_path: Path) -> None:
    repo = _setup_repository(tmp_path)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_bank_account="GB74 BARC 2000 0012 3456 78",
    )
    findings, resolution = check_vendor_registry(invoice, repo)
    assert resolution is not None
    assert resolution.resolved_vendor_id == "vnd_001"

    bank_findings = [
        f for f in findings if f.finding_type == "vendor_bank_account_mismatch"
    ]
    assert len(bank_findings) == 0


def test_check_vendor_tax_id_mismatch(tmp_path: Path) -> None:
    repo = _setup_repository(tmp_path)
    # Correct vendor name, but wrong tax ID declared on invoice
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_tax_id="GB 999 0000 11",
    )
    findings, resolution = check_vendor_registry(invoice, repo)
    assert resolution is not None
    assert resolution.resolved_vendor_id == "vnd_001"

    tax_findings = [f for f in findings if f.finding_type == "vendor_tax_id_mismatch"]
    assert len(tax_findings) == 1
    assert tax_findings[0].severity == "high"
    assert "GB 999 0000 11" in tax_findings[0].explanation


def test_verification_service_integrates_vendor_rules(tmp_path: Path) -> None:
    repo = _setup_repository(tmp_path)
    service = VerificationService(repo)

    # Legitimate invoice matching all master data
    valid_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_bank_account="12345678",
        vendor_tax_id="GB123456789",
    )
    result = service.verify(valid_invoice)
    assert result.vendor_resolution is not None
    assert result.vendor_resolution.resolved_vendor_id == "vnd_001"
    vendor_findings = [
        f for f in result.findings if f.comparison_source == "vendor_registry"
    ]
    assert len(vendor_findings) == 0

    # Invoice with redirected bank account (fraud scenario)
    fraud_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_bank_account="FRAUD_ACCOUNT_999",
        vendor_tax_id="GB123456789",
    )
    fraud_result = service.verify(fraud_invoice)
    assert any(
        f.finding_type == "vendor_bank_account_mismatch" for f in fraud_result.findings
    )


def test_check_vendor_name_mismatch_via_exact_tax_resolution(tmp_path: Path) -> None:
    repo = _setup_repository(tmp_path)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Shell Consulting LLC",
        vendor_tax_id="GB123456789",
    )
    findings, resolution = check_vendor_registry(invoice, repo)
    assert resolution is not None
    assert resolution.resolved_vendor_id == "vnd_001"
    assert resolution.confidence == "exact_tax"

    name_findings = [f for f in findings if f.finding_type == "vendor_name_mismatch"]
    assert len(name_findings) == 1
    finding = name_findings[0]
    assert finding.severity == "medium"
    assert finding.comparison_source == "vendor_registry"
    assert finding.observed_value == "Shell Consulting LLC"
    assert finding.expected_value == "Acme Corporation Ltd"
    assert finding.details["vendor_id"] == "vnd_001"


def test_check_vendor_name_mismatch_via_exact_bank_resolution(tmp_path: Path) -> None:
    repo = _setup_repository(tmp_path)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Unrelated Trading Co",
        vendor_bank_account="12345678",
    )
    findings, resolution = check_vendor_registry(invoice, repo)
    assert resolution is not None
    assert resolution.confidence == "exact_bank"
    assert [f.finding_type for f in findings] == ["vendor_name_mismatch"]


def test_check_vendor_name_accepts_registered_alias_and_reordered_tokens(
    tmp_path: Path,
) -> None:
    repo = _setup_repository(tmp_path)
    for matching_name in ("Acme Corp", "Corporation Acme Ltd"):
        invoice = InvoiceExtraction(
            document_type="invoice",
            vendor_name=matching_name,
            vendor_tax_id="GB123456789",
        )
        findings, _ = check_vendor_registry(invoice, repo)
        assert [f for f in findings if f.finding_type == "vendor_name_mismatch"] == []


def test_check_vendor_name_ignores_absent_or_unresolved(tmp_path: Path) -> None:
    repo = _setup_repository(tmp_path)
    for blank_name in (None, "   ", "---"):
        invoice = InvoiceExtraction(
            document_type="invoice",
            vendor_name=blank_name,
            vendor_tax_id="GB123456789",
        )
        findings, _ = check_vendor_registry(invoice, repo)
        assert [f for f in findings if f.finding_type == "vendor_name_mismatch"] == []

    assert (
        check_vendor_name(
            None,
            InvoiceExtraction(document_type="invoice", vendor_name="Any"),
            None,
        )
        == []
    )


def test_verification_service_routes_vendor_name_mismatch_to_review(
    tmp_path: Path,
) -> None:
    from veridoc.processing.verdict import derive_verdict

    repo = _setup_repository(tmp_path)
    service = VerificationService(repo)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Shell Consulting LLC",
        vendor_tax_id="GB123456789",
    )
    snapshot = invoice.model_copy(deep=True)
    result = service.verify(invoice)
    assert invoice == snapshot
    assert any(f.finding_type == "vendor_name_mismatch" for f in result.findings)
    verdict = derive_verdict(result)
    assert verdict.status == "review_required"


def test_check_shared_vendor_bank_account_skips_absent_and_unique_accounts(
    tmp_path: Path,
) -> None:
    repo = _setup_repository(tmp_path)
    assert (
        check_shared_vendor_bank_account(
            None,
            InvoiceExtraction(
                document_type="invoice",
                vendor_bank_account="GB74BARC20000012345678",
            ),
            None,
        )
        == []
    )
    for blank_account in (None, "   ", "---"):
        invoice = InvoiceExtraction(
            document_type="invoice",
            vendor_tax_id="GB123456789",
            vendor_bank_account=blank_account,
        )
        findings, _ = check_vendor_registry(invoice, repo)
        assert [
            f for f in findings if f.finding_type == "shared_vendor_bank_account"
        ] == []

    unique_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_tax_id="GB123456789",
        vendor_bank_account="GB74 BARC 2000 0012 3456 78",
    )
    findings, _ = check_vendor_registry(unique_invoice, repo)
    assert [f for f in findings if f.finding_type == "shared_vendor_bank_account"] == []


def test_check_shared_vendor_bank_account_flags_resolved_vendor_collision(
    tmp_path: Path,
) -> None:
    repo = _setup_repository(tmp_path)
    repo.add_vendor(
        VendorEntity(
            vendor_id="vnd_003",
            legal_name="Shell Advisory Ltd",
            canonical_key=derive_canonical_vendor_key("Shell Advisory Ltd"),
            status="active",
            bank_accounts=[
                VendorBankAccount(
                    account_number="12345678",
                    iban="GB74BARC20000012345678",
                )
            ],
            tax_ids=[VendorTaxId(tax_id="GB333444555", tax_type="VAT")],
        )
    )
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_tax_id="GB123456789",
        vendor_bank_account="gb74-barc-2000-0012-3456-78",
    )
    findings, resolution = check_vendor_registry(invoice, repo)
    assert resolution is not None
    assert resolution.resolved_vendor_id == "vnd_001"
    shared = [f for f in findings if f.finding_type == "shared_vendor_bank_account"]
    assert len(shared) == 1
    assert shared[0].severity == "high"
    assert shared[0].comparison_source == "vendor_registry"
    assert "Shell Advisory Ltd (vnd_003)" in shared[0].explanation
    assert shared[0].details == {
        "extracted_bank_account": "gb74-barc-2000-0012-3456-78",
        "normalized_bank_account": "GB74BARC20000012345678",
        "resolved_vendor_id": "vnd_001",
        "colliding_vendor_ids": "vnd_003",
        "colliding_vendor_count": 1,
        "matched_vendor_count": 2,
    }


def test_check_shared_vendor_bank_account_flags_unresolved_ambiguity_and_redirection(
    tmp_path: Path,
) -> None:
    repo = _setup_repository(tmp_path)
    repo.add_vendor(
        VendorEntity(
            vendor_id="vnd_003",
            legal_name="Shell Advisory Ltd",
            canonical_key=derive_canonical_vendor_key("Shell Advisory Ltd"),
            status="active",
            bank_accounts=[
                VendorBankAccount(
                    account_number="12345678",
                    iban="GB74BARC20000012345678",
                )
            ],
            tax_ids=[VendorTaxId(tax_id="GB333444555", tax_type="VAT")],
        )
    )

    # Unresolved invoice with bank account shared by 2 vendors (ambiguous_bank_account)
    ambiguous_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Unmatched Name Ltd",
        vendor_bank_account="GB74BARC20000012345678",
    )
    findings, resolution = check_vendor_registry(ambiguous_invoice, repo)
    assert resolution is not None
    assert resolution.confidence == "unresolved"
    shared = [f for f in findings if f.finding_type == "shared_vendor_bank_account"]
    assert len(shared) == 1
    assert shared[0].severity == "high"
    assert shared[0].details["resolved_vendor_id"] is None
    assert shared[0].details["colliding_vendor_ids"] == "vnd_001,vnd_003"
    assert shared[0].details["colliding_vendor_count"] == 2
    assert shared[0].details["matched_vendor_count"] == 2

    # Unresolved invoice with bank account belonging to 0 vendors emits []
    unregistered_bank = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Unknown Supplier",
        vendor_bank_account="GB00NONE00000000000000",
    )
    assert check_shared_vendor_bank_account(None, unregistered_bank, repo) == []

    # Cross-vendor redirection: Vendor A resolved via Tax ID, carrying Vendor B's IBAN
    redirected_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_tax_id="GB123456789",
        vendor_bank_account="GB82HSBC99999999",
    )
    redir_findings, redir_resolution = check_vendor_registry(redirected_invoice, repo)
    assert redir_resolution is not None
    assert redir_resolution.resolved_vendor_id == "vnd_001"
    finding_types = {f.finding_type for f in redir_findings}
    assert "vendor_bank_account_mismatch" in finding_types
    assert "shared_vendor_bank_account" in finding_types
    redir_shared = [
        f for f in redir_findings if f.finding_type == "shared_vendor_bank_account"
    ]
    assert redir_shared[0].details["colliding_vendor_ids"] == "vnd_002"
    assert redir_shared[0].details["matched_vendor_count"] == 1


def test_verification_service_routes_shared_vendor_bank_account_to_review(
    tmp_path: Path,
) -> None:
    from veridoc.processing.verdict import derive_verdict

    repo = _setup_repository(tmp_path)
    repo.add_vendor(
        VendorEntity(
            vendor_id="vnd_003",
            legal_name="Shell Advisory Ltd",
            canonical_key=derive_canonical_vendor_key("Shell Advisory Ltd"),
            status="active",
            bank_accounts=[
                VendorBankAccount(
                    account_number="12345678",
                    iban="GB74BARC20000012345678",
                )
            ],
            tax_ids=[VendorTaxId(tax_id="GB333444555", tax_type="VAT")],
        )
    )
    service = VerificationService(repo)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_tax_id="GB123456789",
        vendor_bank_account="GB74BARC20000012345678",
    )
    snapshot = invoice.model_copy(deep=True)
    result = service.verify(invoice)
    assert invoice == snapshot
    shared = [
        f for f in result.findings if f.finding_type == "shared_vendor_bank_account"
    ]
    assert len(shared) == 1
    assert shared[0].severity == "high"
    assert shared[0].details["colliding_vendor_ids"] == "vnd_003"
    assert derive_verdict(result).status == "review_required"


def test_check_shared_vendor_tax_id_skips_absent_and_unique_tax_ids(
    tmp_path: Path,
) -> None:
    repo = _setup_repository(tmp_path)
    no_tax = InvoiceExtraction(document_type="invoice", vendor_name="Acme")
    blank_tax = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme",
        vendor_tax_id=" - . ",
    )
    unique_tax = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_tax_id="GB123456789",
    )
    unregistered_tax = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Unknown Supplier",
        vendor_tax_id="GB000000000",
    )

    assert check_shared_vendor_tax_id(None, unique_tax, None) == []
    assert check_shared_vendor_tax_id(None, no_tax, repo) == []
    assert check_shared_vendor_tax_id(None, blank_tax, repo) == []
    assert check_shared_vendor_tax_id(None, unregistered_tax, repo) == []
    assert check_shared_vendor_tax_id(None, unique_tax, repo) == []

    findings, resolution = check_vendor_registry(unique_tax, repo)
    assert resolution is not None
    assert resolution.resolved_vendor_id == "vnd_001"
    assert not [f for f in findings if f.finding_type == "shared_vendor_tax_id"]


def test_check_shared_vendor_tax_id_flags_unresolved_ambiguity_with_formatting_variants(
    tmp_path: Path,
) -> None:
    repo = _setup_repository(tmp_path)
    repo.add_vendor(
        VendorEntity(
            vendor_id="vnd_003",
            legal_name="Shell Advisory Ltd",
            canonical_key=derive_canonical_vendor_key("Shell Advisory Ltd"),
            status="active",
            bank_accounts=[
                VendorBankAccount(
                    account_number="55556666",
                    iban="GB29NWBK60161331926819",
                )
            ],
            tax_ids=[VendorTaxId(tax_id="GB123456789", tax_type="VAT")],
        )
    )

    ambiguous_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_tax_id="gb-123.4567.89",
    )
    findings, resolution = check_vendor_registry(ambiguous_invoice, repo)
    assert resolution is not None
    assert resolution.confidence == "unresolved"
    assert resolution.matched_attribute == "ambiguous_tax_id:GB123456789"
    shared = [f for f in findings if f.finding_type == "shared_vendor_tax_id"]
    assert len(shared) == 1
    assert shared[0].severity == "high"
    assert shared[0].comparison_source == "vendor_registry"
    assert "Acme Corporation Ltd (vnd_001)" in shared[0].explanation
    assert "Shell Advisory Ltd (vnd_003)" in shared[0].explanation
    assert shared[0].details == {
        "extracted_tax_id": "gb-123.4567.89",
        "normalized_tax_id": "GB123456789",
        "resolved_vendor_id": None,
        "colliding_vendor_ids": "vnd_001,vnd_003",
        "colliding_vendor_count": 2,
        "matched_vendor_count": 2,
    }


def test_check_shared_vendor_tax_id_flags_resolved_collision_and_spoofing(
    tmp_path: Path,
) -> None:
    repo = _setup_repository(tmp_path)
    repo.add_vendor(
        VendorEntity(
            vendor_id="vnd_003",
            legal_name="Shell Advisory Ltd",
            canonical_key=derive_canonical_vendor_key("Shell Advisory Ltd"),
            status="active",
            bank_accounts=[
                VendorBankAccount(
                    account_number="55556666",
                    iban="GB29NWBK60161331926819",
                )
            ],
            tax_ids=[VendorTaxId(tax_id="GB123456789", tax_type="VAT")],
        )
    )
    resolved_acme = VendorResolutionResult(
        resolved_vendor_id="vnd_001",
        canonical_key="acme-corporation",
        legal_name="Acme Corporation Ltd",
        confidence="exact_bank",
        score=1.0,
        matched_attribute="bank_account:GB74BARC20000012345678",
        status="active",
    )

    # Resolved to vnd_001, tax ID also registered to vnd_003
    shared_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_tax_id="gb 123 4567 89",
    )
    shared = check_shared_vendor_tax_id(resolved_acme, shared_invoice, repo)
    assert len(shared) == 1
    assert shared[0].finding_type == "shared_vendor_tax_id"
    assert shared[0].severity == "high"
    assert "Shell Advisory Ltd (vnd_003)" in shared[0].explanation
    assert shared[0].details == {
        "extracted_tax_id": "gb 123 4567 89",
        "normalized_tax_id": "GB123456789",
        "resolved_vendor_id": "vnd_001",
        "colliding_vendor_ids": "vnd_003",
        "colliding_vendor_count": 1,
        "matched_vendor_count": 2,
    }

    # Cross-vendor tax-ID spoofing: resolved to vnd_001, carrying vnd_002's tax ID
    acme_entity = repo.get_vendor_by_id("vnd_001")
    spoofed_invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_tax_id="GB999999999",
    )
    mismatch_findings = check_vendor_tax_id(resolved_acme, spoofed_invoice, acme_entity)
    collision_findings = check_shared_vendor_tax_id(
        resolved_acme, spoofed_invoice, repo
    )
    assert [f.finding_type for f in mismatch_findings] == ["vendor_tax_id_mismatch"]
    assert len(collision_findings) == 1
    assert collision_findings[0].finding_type == "shared_vendor_tax_id"
    assert collision_findings[0].details["colliding_vendor_ids"] == "vnd_002"
    assert collision_findings[0].details["matched_vendor_count"] == 1


def test_verification_service_routes_shared_vendor_tax_id_to_review(
    tmp_path: Path,
) -> None:
    from veridoc.processing.verdict import derive_verdict

    repo = _setup_repository(tmp_path)
    repo.add_vendor(
        VendorEntity(
            vendor_id="vnd_003",
            legal_name="Shell Advisory Ltd",
            canonical_key=derive_canonical_vendor_key("Shell Advisory Ltd"),
            status="active",
            bank_accounts=[
                VendorBankAccount(
                    account_number="55556666",
                    iban="GB29NWBK60161331926819",
                )
            ],
            tax_ids=[VendorTaxId(tax_id="GB123456789", tax_type="VAT")],
        )
    )
    service = VerificationService(repo)
    invoice = InvoiceExtraction(
        document_type="invoice",
        vendor_name="Acme Corporation Ltd",
        vendor_tax_id="GB123456789",
        vendor_bank_account="GB74BARC20000012345678",
    )
    snapshot = invoice.model_copy(deep=True)
    result = service.verify(invoice)
    assert invoice == snapshot
    shared = [f for f in result.findings if f.finding_type == "shared_vendor_tax_id"]
    assert len(shared) == 1
    assert shared[0].severity == "high"
    assert shared[0].details["colliding_vendor_ids"] == "vnd_001,vnd_003"
    assert derive_verdict(result).status == "review_required"
