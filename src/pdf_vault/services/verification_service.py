
"""PDF security verification service for PDF Vault."""

import logging
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

from pdf_vault.core.exceptions import (
    FileValidationError,
    VerificationError,
)

logger = logging.getLogger("PDF Vault")


@dataclass(frozen=True)
class PDFVerificationResult:
    """Structured results from a PDF security verification."""

    file_name: str
    is_encrypted: bool
    encryption_algorithm: str | None
    password_verified: bool | None
    is_readable: bool | None
    page_count: int | None


def _validate_source_file(file_path: str | Path) -> Path:
    """Validate that the selected source is a non-empty PDF file."""
    path = Path(file_path)

    if not path.exists():
        raise FileValidationError("The selected file does not exist.")

    if not path.is_file():
        raise FileValidationError("The selected path is not a file.")

    if path.suffix.lower() != ".pdf":
        raise FileValidationError("Only PDF files are supported.")

    if path.stat().st_size == 0:
        raise FileValidationError("The selected PDF file is empty.")

    return path


def _get_encryption_algorithm(reader: PdfReader) -> str | None:
    """Identify the PDF encryption algorithm from its encryption dictionary."""
    if not reader.is_encrypted:
        return None

    try:
        encryption_dictionary = reader.trailer["/Encrypt"].get_object()

        crypt_filters = encryption_dictionary.get("/CF")
        if crypt_filters is not None:
            crypt_filters = crypt_filters.get_object()

            standard_filter = crypt_filters.get("/StdCF")
            if standard_filter is not None:
                standard_filter = standard_filter.get_object()
                crypt_method = standard_filter.get("/CFM")

                if crypt_method == "/AESV3":
                    revision = encryption_dictionary.get("/R")

                    if revision == 5:
                        return "AES-256-R5"

                    return "AES-256"

                if crypt_method == "/AESV2":
                    return "AES-128"

                if crypt_method == "/V2":
                    return "RC4-128"

        encryption_version = encryption_dictionary.get("/V")

        if encryption_version == 1:
            return "RC4-40"

        if encryption_version == 2:
            return "RC4-128"

        return "Unknown"

    except Exception as error:
        raise VerificationError(
            "Unable to identify the PDF encryption algorithm."
        ) from error


def verify_pdf(
    file_path: str | Path,
    password: str | None = None,
) -> PDFVerificationResult:
    """
    Inspect a PDF's encryption status and verify its accessibility.

    For encrypted PDFs, a password is optional. Without one, the
    service reports the encryption details but cannot verify readability.
    """
    source = _validate_source_file(file_path)

    if password is not None and not isinstance(password, str):
        raise VerificationError("The supplied password must be text.")

    try:
        reader = PdfReader(str(source), strict=False)

        is_encrypted = reader.is_encrypted
        algorithm = _get_encryption_algorithm(reader)

        if is_encrypted:
            if password is None or password == "":
                return PDFVerificationResult(
                    file_name=source.name,
                    is_encrypted=True,
                    encryption_algorithm=algorithm,
                    password_verified=None,
                    is_readable=None,
                    page_count=None,
                )

            if not reader.decrypt(password):
                return PDFVerificationResult(
                    file_name=source.name,
                    is_encrypted=True,
                    encryption_algorithm=algorithm,
                    password_verified=False,
                    is_readable=False,
                    page_count=None,
                )

            password_verified = True

        else:
            password_verified = None

        page_count = len(reader.pages)

        if page_count == 0:
            raise VerificationError(
                "The PDF does not contain any pages."
            )

        result = PDFVerificationResult(
            file_name=source.name,
            is_encrypted=is_encrypted,
            encryption_algorithm=algorithm,
            password_verified=password_verified,
            is_readable=True,
            page_count=page_count,
        )

        logger.info(
            "PDF verification completed: %s",
            source.name,
        )

        return result

    except VerificationError:
        raise
    except Exception as error:
        logger.error(
            "PDF verification failed (%s).",
            type(error).__name__,
        )

        raise VerificationError(
            "Unable to verify the selected PDF."
        ) from error
