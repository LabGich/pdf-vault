
"""Central configuration for PDF Vault."""

import os
import sys
from pathlib import Path

# Application information
APP_NAME = "PDF Vault"
APP_VERSION = "0.1.0"

APP_DESCRIPTION = (
    "An offline-first PDF encryption and decryption application."
)

# Application resource locations.
# PyInstaller extracts bundled resources into _MEIPASS.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESOURCE_ROOT = Path(
    getattr(sys, "_MEIPASS", PROJECT_ROOT)
)

RESOURCE_DIR = RESOURCE_ROOT / "resources"
ICON_DIR = RESOURCE_DIR / "icons"

# User document locations
DOCUMENTS_DIR = Path.home() / "Documents"

APP_DOCUMENTS_DIR = DOCUMENTS_DIR / APP_NAME

INPUT_DIR = APP_DOCUMENTS_DIR / "Input"
OUTPUT_DIR = APP_DOCUMENTS_DIR / "Output"

# Application data locations
LOCAL_APP_DATA = Path(
    os.environ.get(
        "LOCALAPPDATA",
        Path.home() / "AppData" / "Local",
    )
)

APP_DATA_DIR = LOCAL_APP_DATA / APP_NAME
LOG_DIR = APP_DATA_DIR / "Logs"

# PDF security configuration
PDF_ENCRYPTION_ALGORITHM = "AES-256"

MIN_PASSWORD_LENGTH = 12

SUPPORTED_FILE_EXTENSION = ".pdf"

# Application interface configuration
WINDOW_TITLE = f"{APP_NAME} - Secure PDF Manager"

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 720

MIN_WINDOW_WIDTH = 850
MIN_WINDOW_HEIGHT = 650
