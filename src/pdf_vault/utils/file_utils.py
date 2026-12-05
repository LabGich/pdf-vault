
"""Reusable file-management utilities for PDF Vault."""

import os
import tempfile
from pathlib import Path

from pdf_vault.core.exceptions import OutputFileError


def get_file_size(file_path: str | Path) -> int:
    """Return the file size in bytes."""
    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError("The requested file does not exist.")

    return path.stat().st_size


def format_file_size(size_bytes: int) -> str:
    """Convert a file size in bytes into a human-readable format."""
    if size_bytes < 0:
        raise ValueError("File size cannot be negative.")

    size = float(size_bytes)

    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.2f} {unit}"

        size /= 1024

    return f"{size:.2f} TB"


def create_directory(directory_path: str | Path) -> Path:
    """Create a directory if it does not already exist."""
    path = Path(directory_path)

    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise OutputFileError(
            "Unable to create the requested directory."
        ) from error

    return path


def generate_output_path(
    input_path: str | Path,
    output_directory: str | Path,
) -> Path:
    """Generate an output path while preserving the original filename."""
    source = Path(input_path)
    destination = Path(output_directory)

    if source.suffix.lower() != ".pdf":
        raise OutputFileError("Only PDF files are supported.")

    if not source.exists() or not source.is_file():
        raise FileNotFoundError("The source file does not exist.")

    if not destination.exists() or not destination.is_dir():
        raise OutputFileError("The output directory does not exist.")

    output_path = destination / source.name

    if source.resolve() == output_path.resolve():
        raise OutputFileError(
            "The output location cannot be the original file location."
        )

    if output_path.exists():
        raise OutputFileError(
            "A file with the same name already exists in the output folder."
        )

    return output_path


def is_file_accessible(file_path: str | Path) -> bool:
    """Check whether a file exists and can be read."""
    path = Path(file_path)

    if not path.exists() or not path.is_file():
        return False

    try:
        with path.open("rb"):
            return True
    except OSError:
        return False


def create_temporary_file(
    directory: str | Path,
    suffix: str = ".tmp",
) -> Path:
    """Create a temporary file inside the specified directory."""
    target_directory = Path(directory)

    if not target_directory.exists() or not target_directory.is_dir():
        raise OutputFileError("The temporary file directory does not exist.")

    try:
        file_descriptor, temporary_path = tempfile.mkstemp(
            dir=target_directory,
            suffix=suffix,
        )

        os.close(file_descriptor)

        return Path(temporary_path)

    except OSError as error:
        raise OutputFileError(
            "Unable to create a temporary file."
        ) from error
