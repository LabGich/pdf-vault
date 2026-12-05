
"""Custom exceptions used throughout PDF Vault."""


class PDFVaultError(Exception):
    """Base exception for all application-specific errors."""


class FileValidationError(PDFVaultError):
    """Raised when a selected file is invalid or unsupported."""


class PasswordValidationError(PDFVaultError):
    """Raised when a password fails application validation."""


class EncryptionError(PDFVaultError):
    """Raised when PDF encryption fails."""


class DecryptionError(PDFVaultError):
    """Raised when PDF decryption fails."""


class VerificationError(PDFVaultError):
    """Raised when PDF security verification fails."""


class OutputFileError(PDFVaultError):
    """Raised when an output file cannot be created or saved."""


class DuplicateOutputError(OutputFileError):
    """Raised when an output file already exists and must not be overwritten."""
