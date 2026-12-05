# returns a verification result object with details about the PDF file's encryption status, readability, and page count
# None means a check could not be performed yet, rather than that it failed. For example, an encrypted PDF inspected without a password
# will report its algorithm but cannot confirm its page count or readability

"""Tests for PDF Vault's verification service."""

from pathlib import Path

import pytest
from pypdf import PdfWriter

from pdf_vault.core.exceptions import (
    FileValidationError,
    VerificationError,
)
from pdf_vault.services.verification_service import verify_pdf

TEST_PASSWORD = "StrongTestPassword123!"


@pytest.fixture
def encrypted_pdf(tmp_path: Path) -> Path:
    """Create an AES-256 encrypted sample PDF."""
    pdf_path = tmp_path / "encrypted.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.encrypt(
        user_password=TEST_PASSWORD,
        algorithm="AES-256",
    )

    with pdf_path.open("wb") as pdf_file:
        writer.write(pdf_file)

    return pdf_path


@pytest.fixture
def unencrypted_pdf(tmp_path: Path) -> Path:
    """Create an unencrypted sample PDF."""
    pdf_path = tmp_path / "unencrypted.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)

    with pdf_path.open("wb") as pdf_file:
        writer.write(pdf_file)

    return pdf_path


def test_verify_unencrypted_pdf(
    unencrypted_pdf: Path,
) -> None:
    result = verify_pdf(unencrypted_pdf)

    assert result.file_name == unencrypted_pdf.name
    assert not result.is_encrypted
    assert result.encryption_algorithm is None
    assert result.password_verified is None
    assert result.is_readable is True
    assert result.page_count == 1


def test_verify_encrypted_pdf_without_password(
    encrypted_pdf: Path,
) -> None:
    result = verify_pdf(encrypted_pdf)

    assert result.is_encrypted
    assert result.encryption_algorithm == "AES-256"
    assert result.password_verified is None
    assert result.is_readable is None
    assert result.page_count is None


def test_verify_encrypted_pdf_with_correct_password(
    encrypted_pdf: Path,
) -> None:
    result = verify_pdf(
        encrypted_pdf,
        TEST_PASSWORD,
    )

    assert result.is_encrypted
    assert result.encryption_algorithm == "AES-256"
    assert result.password_verified is True
    assert result.is_readable is True
    assert result.page_count == 1


def test_verify_encrypted_pdf_with_wrong_password(
    encrypted_pdf: Path,
) -> None:
    result = verify_pdf(
        encrypted_pdf,
        "WrongPassword123!",
    )

    assert result.is_encrypted
    assert result.password_verified is False
    assert result.is_readable is False
    assert result.page_count is None


def test_verify_unencrypted_pdf_with_password(
    unencrypted_pdf: Path,
) -> None:
    result = verify_pdf(
        unencrypted_pdf,
        TEST_PASSWORD,
    )

    assert not result.is_encrypted
    assert result.password_verified is None
    assert result.is_readable is True


def test_missing_pdf_is_rejected(
    tmp_path: Path,
) -> None:
    with pytest.raises(FileValidationError):
        verify_pdf(tmp_path / "missing.pdf")


def test_non_pdf_file_is_rejected(
    tmp_path: Path,
) -> None:
    text_file = tmp_path / "document.txt"
    text_file.write_text("Not a PDF.", encoding="utf-8")

    with pytest.raises(FileValidationError):
        verify_pdf(text_file)


def test_empty_pdf_file_is_rejected(
    tmp_path: Path,
) -> None:
    empty_pdf = tmp_path / "empty.pdf"
    empty_pdf.write_bytes(b"")

    with pytest.raises(FileValidationError):
        verify_pdf(empty_pdf)


def test_corrupted_pdf_is_rejected(
    tmp_path: Path,
) -> None:
    corrupted_pdf = tmp_path / "corrupted.pdf"
    corrupted_pdf.write_text(
        "This is not a valid PDF.",
        encoding="utf-8",
    )

    with pytest.raises(VerificationError):
        verify_pdf(corrupted_pdf)


def test_invalid_password_type_is_rejected(
    encrypted_pdf: Path,
) -> None:
    with pytest.raises(VerificationError):
        verify_pdf(encrypted_pdf, 123)  # type: ignore[arg-type]
