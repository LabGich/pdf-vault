from pathlib import Path

# Application information
APP_NAME = "PDF Vault"
APP_VERSION = "0.1.0"


APP_DESCRIPTION = (
    "An offline-first PDF encryption and decryption application."
)

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESOURCE_DIR = PROJECT_ROOT / "resources"
ICON_DIR = RESOURCE_DIR / "icons"

INPUT_DIR = PROJECT_ROOT / "input"
OUTPUT_DIR = PROJECT_ROOT / "output"

LOG_DIR = PROJECT_ROOT / "logs"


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
