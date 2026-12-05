
"""Tests for PDF Vault's encryption service."""

from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

from pdf_vault.core.exceptions import (
    FileValidationError,
    OutputFileError,
    PasswordValidationError,
)
from pdf_vault.services.encryption_service import encrypt_pdf

TEST_PASSWORD = "StrongTestPassword123!"


@pytest.fixture
def source_pdf(tmp_path: Path) -> Path:
    """Create a sample PDF for encryption tests."""
    input_directory = tmp_path / "input"
    input_directory.mkdir()

    pdf_path = input_directory / "sample.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)

    with pdf_path.open("wb") as pdf_file:
        writer.write(pdf_file)

    return pdf_path


@pytest.fixture
def output_directory(tmp_path: Path) -> Path:
    """Create an output directory for encryption tests."""
    directory = tmp_path / "output"
    directory.mkdir()

    return directory


def test_encrypt_pdf_creates_encrypted_output(
    source_pdf: Path,
    output_directory: Path,
) -> None:
    output_path = encrypt_pdf(
        source_pdf,
        output_directory,
        TEST_PASSWORD,
    )

    assert output_path.exists()
    assert output_path.name == source_pdf.name

    reader = PdfReader(str(output_path))

    assert reader.is_encrypted
    assert reader.decrypt(TEST_PASSWORD)
    assert len(reader.pages) == 1


def test_encrypt_pdf_preserves_original(
    source_pdf: Path,
    output_directory: Path,
) -> None:
    original_content = source_pdf.read_bytes()

    encrypt_pdf(
        source_pdf,
        output_directory,
        TEST_PASSWORD,
    )

    assert source_pdf.read_bytes() == original_content


def test_encrypted_pdf_rejects_wrong_password(
    source_pdf: Path,
    output_directory: Path,
) -> None:
    output_path = encrypt_pdf(
        source_pdf,
        output_directory,
        TEST_PASSWORD,
    )

    reader = PdfReader(str(output_path))

    assert reader.is_encrypted
    assert not reader.decrypt("WrongPassword123!")


def test_existing_output_is_never_overwritten(
    source_pdf: Path,
    output_directory: Path,
) -> None:
    existing_output = output_directory / source_pdf.name
    existing_content = b"Existing file must remain unchanged."

    existing_output.write_bytes(existing_content)

    with pytest.raises(OutputFileError):
        encrypt_pdf(
            source_pdf,
            output_directory,
            TEST_PASSWORD,
        )

    assert existing_output.read_bytes() == existing_content


def test_missing_source_file_is_rejected(
    tmp_path: Path,
    output_directory: Path,
) -> None:
    with pytest.raises(FileValidationError):
        encrypt_pdf(
            tmp_path / "missing.pdf",
            output_directory,
            TEST_PASSWORD,
        )


def test_invalid_pdf_is_rejected(
    tmp_path: Path,
    output_directory: Path,
) -> None:
    invalid_pdf = tmp_path / "invalid.pdf"
    invalid_pdf.write_text(
        "This is not a valid PDF.",
        encoding="utf-8",
    )

    with pytest.raises(FileValidationError):
        encrypt_pdf(
            invalid_pdf,
            output_directory,
            TEST_PASSWORD,
        )


def test_short_password_is_rejected(
    source_pdf: Path,
    output_directory: Path,
) -> None:
    with pytest.raises(PasswordValidationError):
        encrypt_pdf(
            source_pdf,
            output_directory,
            "short",
        )

    assert list(output_directory.iterdir()) == []


def test_missing_output_directory_is_rejected(
    source_pdf: Path,
    tmp_path: Path,
) -> None:
    missing_directory = tmp_path / "missing_output"

    with pytest.raises(OutputFileError):
        encrypt_pdf(
            source_pdf,
            missing_directory,
            TEST_PASSWORD,
        )


def test_temporary_file_is_removed_after_success(
    source_pdf: Path,
    output_directory: Path,
) -> None:
    encrypt_pdf(
        source_pdf,
        output_directory,
        TEST_PASSWORD,
    )

    files = list(output_directory.iterdir())

    assert len(files) == 1
    assert files[0].name == source_pdf.name


def test_encryption_preserves_page_count(
    source_pdf: Path,
    output_directory: Path,
) -> None:
    original_reader = PdfReader(str(source_pdf))
    original_page_count = len(original_reader.pages)

    output_path = encrypt_pdf(
        source_pdf,
        output_directory,
        TEST_PASSWORD,
    )

    encrypted_reader = PdfReader(str(output_path))
    encrypted_reader.decrypt(TEST_PASSWORD)

    assert len(encrypted_reader.pages) == original_page_count
