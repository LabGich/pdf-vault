
"""PDF encryption service for PDF Vault."""

import logging
import os
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from pdf_vault.core.exceptions import (
    EncryptionError,
    FileValidationError,
    OutputFileError,
    PasswordValidationError,
    VerificationError,
)
from pdf_vault.core.validators import (
    validate_new_password,
    validate_pdf_file,
)
from pdf_vault.utils.file_utils import (
    create_temporary_file,
    generate_output_path,
)

logger = logging.getLogger("PDF Vault")


def _verify_encrypted_pdf(
    file_path: Path,
    password: str,
) -> None:
    """Verify that an encrypted PDF opens with the supplied password."""
    try:
        reader = PdfReader(str(file_path), strict=False)

        if not reader.is_encrypted:
            raise VerificationError(
                "The generated PDF is not encrypted."
            )

        if not reader.decrypt(password):
            raise VerificationError(
                "The generated PDF could not be unlocked."
            )

        if len(reader.pages) == 0:
            raise VerificationError(
                "The generated PDF contains no pages."
            )

    except VerificationError:
        raise
    except Exception as error:
        raise VerificationError(
            "The generated PDF could not be verified."
        ) from error


def encrypt_pdf(
    input_path: str | Path,
    output_directory: str | Path,
    password: str,
) -> Path:
    """
    Encrypt a PDF using AES-256.

    The original file remains unchanged. The encrypted result retains
    the original filename and is published only after verification.
    """
    source = validate_pdf_file(input_path)
    validate_new_password(password)

    output_path = generate_output_path(
        input_path=source,
        output_directory=output_directory,
    )

    temporary_path = create_temporary_file(
        directory=output_path.parent,
        suffix=".pdf",
    )

    try:
        writer = PdfWriter(clone_from=str(source))

        writer.encrypt(
            user_password=password,
            algorithm="AES-256",
        )

        with temporary_path.open("wb") as output_file:
            writer.write(output_file)

        _verify_encrypted_pdf(
            file_path=temporary_path,
            password=password,
        )

        # Create the final file without replacing an existing file.
        # The temporary file is in the same directory, so this is
        # a same-filesystem operation.
        try:
            os.link(temporary_path, output_path)
        except FileExistsError as error:
            raise OutputFileError(
                "A file with the same name already exists."
            ) from error
        except OSError as error:
            raise OutputFileError(
                "Unable to safely save the encrypted PDF."
            ) from error

        logger.info(
            "PDF encryption completed successfully: %s",
            output_path.name,
        )

        return output_path

    except (
        FileValidationError,
        PasswordValidationError,
        OutputFileError,
        VerificationError,
        EncryptionError,
    ):
        raise

    except Exception as error:
        logger.error(
            "PDF encryption failed (%s).",
            type(error).__name__,
        )

        raise EncryptionError(
            "Unable to encrypt the selected PDF."
        ) from error

    finally:
        temporary_path.unlink(missing_ok=True)
