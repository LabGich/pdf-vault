
"""Validation functions for PDF files, passwords, and output paths."""

from pathlib import Path

from pypdf import PdfReader

from pdf_vault.config import MIN_PASSWORD_LENGTH
from pdf_vault.core.exceptions import (
    FileValidationError,
    OutputFileError,
    PasswordValidationError,
)


def validate_pdf_file(file_path: str | Path) -> Path:
    """Validate that a file exists, is a PDF, and can be opened."""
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

        if reader.is_encrypted:
            raise FileValidationError(
                "This PDF is encrypted. A password is required."
            )

        if len(reader.pages) == 0:
            raise FileValidationError(
                "The selected PDF does not contain any pages."
            )

    except FileValidationError:
        raise
    except Exception as error:
        raise FileValidationError(
            "The selected PDF is invalid, corrupted, or unreadable."
        ) from error

    return path


def validate_new_password(password: str) -> None:
    """Validate a password intended for encrypting a PDF."""
    if not isinstance(password, str):
        raise PasswordValidationError("The password must be text.")

    if len(password) < MIN_PASSWORD_LENGTH:
        raise PasswordValidationError(
            f"The password must contain at least "
            f"{MIN_PASSWORD_LENGTH} characters."
        )

    if not password.strip():
        raise PasswordValidationError("The password cannot be empty.")


def validate_password_confirmation(
    password: str,
    confirmation: str,
) -> None:
    """Ensure the password confirmation matches the original."""
    if password != confirmation:
        raise PasswordValidationError("The passwords do not match.")


def validate_output_path(
    output_path: str | Path,
    input_path: str | Path | None = None,
) -> Path:
    """Validate an output path without creating or overwriting a file."""
    path = Path(output_path)

    if path.suffix.lower() != ".pdf":
        raise OutputFileError("The output file must have a PDF extension.")

    if input_path is not None:
        source = Path(input_path)

        if path.resolve() == source.resolve():
            raise OutputFileError(
                "The output file cannot overwrite the original PDF."
            )

    if path.exists():
        raise OutputFileError(
            "A file already exists at the selected output location."
        )

    if not path.parent.exists() or not path.parent.is_dir():
        raise OutputFileError(
            "The selected output folder does not exist."
        )

    return path
