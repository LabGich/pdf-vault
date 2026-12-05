
"""Tests for PDF Vault validation functions."""

from pathlib import Path

import pytest
from pypdf import PdfWriter

from pdf_vault.core.exceptions import (
    FileValidationError,
    OutputFileError,
    PasswordValidationError,
)
from pdf_vault.core.validators import (
    validate_new_password,
    validate_output_path,
    validate_password_confirmation,
    validate_pdf_file,
)


@pytest.fixture
def valid_pdf(tmp_path: Path) -> Path:
    """Create a minimal valid PDF for testing."""
    pdf_path = tmp_path / "sample.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)

    with pdf_path.open("wb") as pdf_file:
        writer.write(pdf_file)

    return pdf_path


def test_valid_pdf_is_accepted(valid_pdf: Path) -> None:
    assert validate_pdf_file(valid_pdf) == valid_pdf


def test_missing_pdf_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(FileValidationError):
        validate_pdf_file(tmp_path / "missing.pdf")


def test_non_pdf_file_is_rejected(tmp_path: Path) -> None:
    text_file = tmp_path / "document.txt"
    text_file.write_text("Not a PDF", encoding="utf-8")

    with pytest.raises(FileValidationError):
        validate_pdf_file(text_file)


def test_empty_pdf_is_rejected(tmp_path: Path) -> None:
    empty_pdf = tmp_path / "empty.pdf"
    empty_pdf.write_bytes(b"")

    with pytest.raises(FileValidationError):
        validate_pdf_file(empty_pdf)


def test_encrypted_pdf_is_rejected(valid_pdf: Path) -> None:
    encrypted_pdf = valid_pdf.parent / "encrypted.pdf"

    writer = PdfWriter(clone_from=str(valid_pdf))
    writer.encrypt("StrongTestPassword123!")

    with encrypted_pdf.open("wb") as pdf_file:
        writer.write(pdf_file)

    with pytest.raises(FileValidationError):
        validate_pdf_file(encrypted_pdf)


def test_valid_password_is_accepted() -> None:
    validate_new_password("StrongTestPassword123!")


def test_short_password_is_rejected() -> None:
    with pytest.raises(PasswordValidationError):
        validate_new_password("short")


def test_password_confirmation_matches() -> None:
    validate_password_confirmation(
        "StrongTestPassword123!",
        "StrongTestPassword123!",
    )


def test_password_confirmation_mismatch_is_rejected() -> None:
    with pytest.raises(PasswordValidationError):
        validate_password_confirmation(
            "StrongTestPassword123!",
            "DifferentPassword123!",
        )


def test_valid_output_path_is_accepted(tmp_path: Path) -> None:
    output_path = tmp_path / "output.pdf"

    assert validate_output_path(output_path) == output_path


def test_existing_output_file_is_rejected(tmp_path: Path) -> None:
    output_path = tmp_path / "existing.pdf"
    output_path.write_bytes(b"existing file")

    with pytest.raises(OutputFileError):
        validate_output_path(output_path)


def test_output_cannot_overwrite_original(valid_pdf: Path) -> None:
    with pytest.raises(OutputFileError):
        validate_output_path(valid_pdf, valid_pdf)


def test_output_folder_must_exist(tmp_path: Path) -> None:
    output_path = tmp_path / "missing_folder" / "output.pdf"

    with pytest.raises(OutputFileError):
        validate_output_path(output_path)
