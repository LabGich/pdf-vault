
"""Application entry point for PDF Vault."""

import logging

from pdf_vault.config import APP_NAME, APP_VERSION
from pdf_vault.ui.app import PDFVaultApp
from pdf_vault.utils.logging_config import configure_logging


def main() -> None:
    """Start the PDF Vault desktop application."""

    try:
        logger = configure_logging()
        logger.info(
            "Starting %s version %s",
            APP_NAME,
            APP_VERSION,
        )
    except OSError:
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(APP_NAME)
        logger.exception("Unable to initialize file logging.")

    try:
        application = PDFVaultApp()
        application.mainloop()
    except Exception:
        logger.exception("An unexpected application error occurred.")
        raise
    finally:
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)


if __name__ == "__main__":
    main()
