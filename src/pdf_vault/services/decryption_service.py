
"""PDF decryption service for PDF Vault."""

#validate_pdf_file() rejects encrypted PDFs
# so the decryption service needs its own validation path

import logging
import os
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from pdf_vault.core.exceptions import (
    DecryptionError,
    FileValidationError,
    OutputFileError,
    VerificationError,
)
from pdf_vault.utils.file_utils import (
    create_temporary_file,
    generate_output_path,
)

logger = logging.getLogger("PDF Vault")


def _validate_encrypted_pdf(file_path: str | Path) -> Path:
    """Validate that a source file is a readable, encrypted PDF."""
    path = Path(file_path)

    if not path.exists():
        raise FileValidationError("The selected file does not exist.")

    if not path.is_file():
        raise FileValidationError("The selected path is not a file.")

    if path.suffix.lower() != ".pdf":
        raise FileValidationError("Only PDF files are supported.")

    if path.stat().st_size == 0:
        raise FileValidationError("The selected PDF file is empty.")

    try:
        reader = PdfReader(str(path), strict=False)

        if not reader.is_encrypted:
            raise FileValidationError(
                "The selected PDF is not password-protected."
            )

    except FileValidationError:
        raise
    except Exception as error:
        raise FileValidationError(
            "The selected PDF is invalid, corrupted, or unreadable."
        ) from error

    return path


def _verify_decrypted_pdf(
    file_path: Path,
    expected_page_count: int,
) -> None:
    """Verify that the generated PDF is readable and unencrypted."""
    try:
        reader = PdfReader(str(file_path), strict=False)

        if reader.is_encrypted:
            raise VerificationError(
                "The decrypted PDF is still encrypted."
            )

        if len(reader.pages) != expected_page_count:
            raise VerificationError(
                "The decrypted PDF failed its page-count verification."
            )

    except VerificationError:
        raise
    except Exception as error:
        raise VerificationError(
            "The decrypted PDF could not be verified."
        ) from error


def decrypt_pdf(
    input_path: str | Path,
    output_directory: str | Path,
    password: str,
) -> Path:
    """
    Decrypt a password-protected PDF.

    The encrypted original remains unchanged. The decrypted result
    retains the original filename and is published only after verification.
    """
    source = _validate_encrypted_pdf(input_path)

    if not isinstance(password, str) or not password:
        raise DecryptionError("A valid PDF password must be supplied.")

    output_path = generate_output_path(
        input_path=source,
        output_directory=output_directory,
    )

    temporary_path = create_temporary_file(
        directory=output_path.parent,
        suffix=".pdf",
    )

    try:
        reader = PdfReader(str(source), strict=False)

        if not reader.decrypt(password):
            raise DecryptionError(
                "The password is incorrect or the PDF cannot be unlocked."
            )

        original_page_count = len(reader.pages)

        writer = PdfWriter()
        writer.clone_document_from_reader(reader)

        with temporary_path.open("wb") as output_file:
            writer.write(output_file)

        _verify_decrypted_pdf(
            file_path=temporary_path,
            expected_page_count=original_page_count,
        )

        # Publish without overwriting an existing destination.
        try:
            os.link(temporary_path, output_path)
        except FileExistsError as error:
            raise OutputFileError(
                "A file with the same name already exists."
            ) from error
        except OSError as error:
            raise OutputFileError(
                "Unable to safely save the decrypted PDF."
            ) from error

        logger.info(
            "PDF decryption completed successfully: %s",
            output_path.name,
        )

        return output_path

    except (
        FileValidationError,
        DecryptionError,
        OutputFileError,
        VerificationError,
    ):
        raise

    except Exception as error:
        logger.error(
            "PDF decryption failed (%s).",
            type(error).__name__,
        )

        raise DecryptionError(
            "Unable to decrypt the selected PDF."
        ) from error

    finally:
        temporary_path.unlink(missing_ok=True)
