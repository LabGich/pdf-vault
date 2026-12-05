
"""Application entry point for PDF Vault."""

from pdf_vault.ui.app import PDFVaultApp


def main() -> None:
    """Start the PDF Vault desktop application."""

    application = PDFVaultApp()
    application.mainloop()


if __name__ == "__main__":
    main()
