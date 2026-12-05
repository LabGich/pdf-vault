
"""Tests for PDF Vault file utilities."""

from pathlib import Path

import pytest

from pdf_vault.core.exceptions import OutputFileError
from pdf_vault.utils.file_utils import (
    create_directory,
    create_temporary_file,
    format_file_size,
    generate_output_path,
    get_file_size,
    is_file_accessible,
)


def test_get_file_size(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.pdf"
    file_path.write_bytes(b"PDF content")

    assert get_file_size(file_path) == 11


def test_get_file_size_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        get_file_size(tmp_path / "missing.pdf")


@pytest.mark.parametrize(
    ("size", "expected"),
    [
        (0, "0.00 B"),
        (1024, "1.00 KB"),
        (1048576, "1.00 MB"),
        (1073741824, "1.00 GB"),
    ],
)
def test_format_file_size(size: int, expected: str) -> None:
    assert format_file_size(size) == expected


def test_negative_file_size_is_rejected() -> None:
    with pytest.raises(ValueError):
        format_file_size(-1)


def test_create_directory(tmp_path: Path) -> None:
    directory = tmp_path / "new_folder"

    result = create_directory(directory)

    assert result == directory
    assert directory.is_dir()


def test_create_existing_directory(tmp_path: Path) -> None:
    directory = tmp_path / "existing_folder"
    directory.mkdir()

    assert create_directory(directory) == directory


def test_generate_output_path_preserves_filename(
    tmp_path: Path,
) -> None:
    source_directory = tmp_path / "input"
    output_directory = tmp_path / "output"

    source_directory.mkdir()
    output_directory.mkdir()

    source = source_directory / "Employment Contract.pdf"
    source.write_bytes(b"PDF content")

    result = generate_output_path(source, output_directory)

    assert result.name == "Employment Contract.pdf"
    assert result.parent == output_directory


def test_existing_output_file_is_rejected(tmp_path: Path) -> None:
    source_directory = tmp_path / "input"
    output_directory = tmp_path / "output"

    source_directory.mkdir()
    output_directory.mkdir()

    source = source_directory / "sample.pdf"
    source.write_bytes(b"Original")

    existing_output = output_directory / "sample.pdf"
    existing_output.write_bytes(b"Existing")

    with pytest.raises(OutputFileError):
        generate_output_path(source, output_directory)

    assert existing_output.read_bytes() == b"Existing"


def test_output_cannot_be_original_location(tmp_path: Path) -> None:
    source = tmp_path / "sample.pdf"
    source.write_bytes(b"Original")

    with pytest.raises(OutputFileError):
        generate_output_path(source, tmp_path)


def test_missing_output_directory_is_rejected(
    tmp_path: Path,
) -> None:
    source = tmp_path / "sample.pdf"
    source.write_bytes(b"PDF content")

    with pytest.raises(OutputFileError):
        generate_output_path(source, tmp_path / "missing")


def test_file_accessibility(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.pdf"
    file_path.write_bytes(b"PDF content")

    assert is_file_accessible(file_path)


def test_missing_file_is_not_accessible(tmp_path: Path) -> None:
    assert not is_file_accessible(tmp_path / "missing.pdf")


def test_create_temporary_file(tmp_path: Path) -> None:
    temporary_file = create_temporary_file(tmp_path, suffix=".pdf")

    try:
        assert temporary_file.exists()
        assert temporary_file.parent == tmp_path
        assert temporary_file.suffix == ".pdf"
    finally:
        temporary_file.unlink(missing_ok=True)


def test_temporary_file_requires_existing_directory(
    tmp_path: Path,
) -> None:
    with pytest.raises(OutputFileError):
        create_temporary_file(tmp_path / "missing")
