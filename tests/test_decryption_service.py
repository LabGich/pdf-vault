
"""Tests for PDF Vault's decryption service."""

from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

from pdf_vault.core.exceptions import (
    DecryptionError,
    FileValidationError,
    OutputFileError,
)
from pdf_vault.services.decryption_service import decrypt_pdf

TEST_PASSWORD = "StrongTestPassword123!"


@pytest.fixture
def encrypted_pdf(tmp_path: Path) -> Path:
    """Create a sample AES-256 encrypted PDF."""
    input_directory = tmp_path / "input"
    input_directory.mkdir()

    pdf_path = input_directory / "sample.pdf"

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
def output_directory(tmp_path: Path) -> Path:
    """Create a directory for decrypted output."""
    directory = tmp_path / "output"
    directory.mkdir()

    return directory


@pytest.fixture
def unencrypted_pdf(tmp_path: Path) -> Path:
    """Create a regular, unencrypted PDF."""
    pdf_path = tmp_path / "unencrypted.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)

    with pdf_path.open("wb") as pdf_file:
        writer.write(pdf_file)

    return pdf_path


def test_decrypt_pdf_creates_readable_output(
    encrypted_pdf: Path,
    output_directory: Path,
) -> None:
    output_path = decrypt_pdf(
        encrypted_pdf,
        output_directory,
        TEST_PASSWORD,
    )

    assert output_path.exists()
    assert output_path.name == encrypted_pdf.name

    reader = PdfReader(str(output_path))

    assert not reader.is_encrypted
    assert len(reader.pages) == 1


def test_decrypt_pdf_preserves_original(
    encrypted_pdf: Path,
    output_directory: Path,
) -> None:
    original_content = encrypted_pdf.read_bytes()

    decrypt_pdf(
        encrypted_pdf,
        output_directory,
        TEST_PASSWORD,
    )

    assert encrypted_pdf.read_bytes() == original_content


def test_decrypted_pdf_is_not_encrypted(
    encrypted_pdf: Path,
    output_directory: Path,
) -> None:
    output_path = decrypt_pdf(
        encrypted_pdf,
        output_directory,
        TEST_PASSWORD,
    )

    reader = PdfReader(str(output_path))

    assert not reader.is_encrypted


def test_wrong_password_is_rejected(
    encrypted_pdf: Path,
    output_directory: Path,
) -> None:
    with pytest.raises(DecryptionError):
        decrypt_pdf(
            encrypted_pdf,
            output_directory,
            "WrongPassword123!",
        )

    assert list(output_directory.iterdir()) == []


def test_unencrypted_pdf_is_rejected(
    unencrypted_pdf: Path,
    output_directory: Path,
) -> None:
    with pytest.raises(FileValidationError):
        decrypt_pdf(
            unencrypted_pdf,
            output_directory,
            TEST_PASSWORD,
        )


def test_missing_source_file_is_rejected(
    tmp_path: Path,
    output_directory: Path,
) -> None:
    with pytest.raises(FileValidationError):
        decrypt_pdf(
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
        decrypt_pdf(
            invalid_pdf,
            output_directory,
            TEST_PASSWORD,
        )


def test_existing_output_is_never_overwritten(
    encrypted_pdf: Path,
    output_directory: Path,
) -> None:
    existing_output = output_directory / encrypted_pdf.name
    existing_content = b"Existing file must remain unchanged."

    existing_output.write_bytes(existing_content)

    with pytest.raises(OutputFileError):
        decrypt_pdf(
            encrypted_pdf,
            output_directory,
            TEST_PASSWORD,
        )

    assert existing_output.read_bytes() == existing_content


def test_empty_password_is_rejected(
    encrypted_pdf: Path,
    output_directory: Path,
) -> None:
    with pytest.raises(DecryptionError):
        decrypt_pdf(
            encrypted_pdf,
            output_directory,
            "",
        )

    assert list(output_directory.iterdir()) == []


def test_temporary_file_is_removed_after_success(
    encrypted_pdf: Path,
    output_directory: Path,
) -> None:
    decrypt_pdf(
        encrypted_pdf,
        output_directory,
        TEST_PASSWORD,
    )

    files = list(output_directory.iterdir())

    assert len(files) == 1
    assert files[0].name == encrypted_pdf.name
