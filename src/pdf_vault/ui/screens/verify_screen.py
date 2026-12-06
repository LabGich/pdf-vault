
"""PDF verification screen for PDF Vault."""

import logging
import threading
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from pdf_vault.core.exceptions import PDFVaultError
from pdf_vault.services.verification_service import (
    PDFVerificationResult,
    verify_pdf,
)
from pdf_vault.ui.theme import COLORS, FONTS, LAYOUT
from pdf_vault.utils.file_utils import (
    format_file_size,
    get_file_size,
)

logger = logging.getLogger("PDF Vault")


class VerifyScreen(ctk.CTkFrame):
    """Interface for inspecting PDF security and accessibility."""

    def __init__(self, master):
        super().__init__(
            master,
            fg_color=COLORS["background"],
            corner_radius=0,
        )

        self.selected_file: Path | None = None
        self.is_processing = False

        self.file_label = None
        self.file_details = None
        self.password_entry = None
        self.progress_bar = None
        self.status_label = None
        self.verify_button = None

        self.result_labels = {}

        self._build_interface()

    def _build_interface(self):
        """Build the verification interface."""

        content = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=COLORS["surface_hover"],
        )
        content.pack(
            fill="both",
            expand=True,
            padx=LAYOUT["content_padding"],
            pady=25,
        )

        self._build_header(content)
        self._build_file_section(content)
        self._build_password_section(content)
        self._build_results_section(content)
        self._build_action_section(content)

    def _build_header(self, parent):
        """Display the screen heading."""

        ctk.CTkLabel(
            parent,
            text="Verify PDF",
            font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            parent,
            text="Inspect document security and verify PDF accessibility.",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", pady=(6, 22))

    def _create_section(self, parent, title, description):
        """Create a reusable section container."""

        section = ctk.CTkFrame(
            parent,
            fg_color=COLORS["surface"],
            corner_radius=LAYOUT["corner_radius"],
        )
        section.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(
            section,
            text=title,
            font=FONTS["subheading"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=20, pady=(18, 5))

        ctk.CTkLabel(
            section,
            text=description,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=20, pady=(0, 14))

        return section

    def _build_file_section(self, parent):
        """Build the PDF selection section."""

        section = self._create_section(
            parent,
            "1. Select PDF document",
            "Choose any PDF document to inspect its security.",
        )

        selection_row = ctk.CTkFrame(
            section,
            fg_color="transparent",
        )
        selection_row.pack(
            fill="x",
            padx=20,
            pady=(0, 10),
        )

        ctk.CTkButton(
            selection_row,
            text="Browse for PDF",
            width=145,
            height=38,
            font=FONTS["button"],
            command=self._select_pdf,
        ).pack(side="left")

        self.file_label = ctk.CTkLabel(
            selection_row,
            text="No document selected",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
            anchor="w",
        )
        self.file_label.pack(
            side="left",
            padx=14,
            fill="x",
            expand=True,
        )

        self.file_details = ctk.CTkLabel(
            section,
            text="File information will appear here.",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            anchor="w",
        )
        self.file_details.pack(
            fill="x",
            padx=20,
            pady=(0, 18),
        )

    def _build_password_section(self, parent):
        """Build the optional password entry section."""

        section = self._create_section(
            parent,
            "2. Password verification",
            "For encrypted PDFs, enter the password to verify access. "
            "Leave blank to inspect encryption details only.",
        )

        self.password_entry = ctk.CTkEntry(
            section,
            height=42,
            placeholder_text="Enter PDF password (optional)",
            show="*",
        )
        self.password_entry.pack(
            fill="x",
            padx=20,
            pady=(0, 10),
        )

        self.show_password = ctk.BooleanVar(value=False)

        ctk.CTkCheckBox(
            section,
            text="Show password",
            variable=self.show_password,
            command=self._toggle_password_visibility,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 18),
        )

    def _build_results_section(self, parent):
        """Build the verification results panel."""

        section = self._create_section(
            parent,
            "3. Verification report",
            "The results of the most recent document inspection.",
        )

        results = [
            ("encryption", "Encryption status", "Not checked"),
            ("algorithm", "Encryption algorithm", "Not checked"),
            ("password", "Password verification", "Not checked"),
            ("readability", "Document readability", "Not checked"),
            ("pages", "Page count", "Not checked"),
        ]

        for key, label_text, initial_value in results:
            row = ctk.CTkFrame(
                section,
                fg_color="transparent",
            )
            row.pack(
                fill="x",
                padx=20,
                pady=(0, 12),
            )

            ctk.CTkLabel(
                row,
                text=label_text,
                font=FONTS["body"],
                text_color=COLORS["text_secondary"],
                anchor="w",
            ).pack(
                side="left",
                fill="x",
                expand=True,
            )

            value_label = ctk.CTkLabel(
                row,
                text=initial_value,
                font=FONTS["body_bold"],
                text_color=COLORS["text_muted"],
                anchor="e",
            )
            value_label.pack(side="right")

            self.result_labels[key] = value_label

        ctk.CTkFrame(
            section,
            fg_color="transparent",
            height=6,
        ).pack()

    def _build_action_section(self, parent):
        """Build the verification button and progress feedback."""

        action = ctk.CTkFrame(
            parent,
            fg_color="transparent",
        )
        action.pack(fill="x", pady=(5, 20))

        self.verify_button = ctk.CTkButton(
            action,
            text="Verify PDF",
            height=46,
            width=180,
            font=FONTS["button"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self._start_verification,
        )
        self.verify_button.pack(anchor="w")

        self.progress_bar = ctk.CTkProgressBar(
            action,
            height=8,
            progress_color=COLORS["primary"],
        )
        self.progress_bar.pack(fill="x", pady=(18, 8))
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            action,
            text="Ready to verify.",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            anchor="w",
        )
        self.status_label.pack(anchor="w")

    def _select_pdf(self):
        """Open a dialog to select a PDF document."""

        if self.is_processing:
            return

        selected = filedialog.askopenfilename(
            title="Select PDF document",
            filetypes=[
                ("PDF documents", "*.pdf"),
                ("All files", "*.*"),
            ],
        )

        if not selected:
            return

        path = Path(selected)

        if not path.exists() or not path.is_file():
            self._show_status(
                "The selected file could not be found.",
                "danger",
            )
            return

        if path.suffix.lower() != ".pdf":
            self._show_status(
                "Only PDF files are supported.",
                "danger",
            )
            return

        if path.stat().st_size == 0:
            self._show_status(
                "The selected PDF file is empty.",
                "danger",
            )
            return

        try:
            size = get_file_size(path)
        except Exception as error:
            logger.error(
                "Unable to inspect selected PDF size (%s).",
                type(error).__name__,
            )
            self._show_status(
                "Unable to inspect the selected PDF.",
                "danger",
            )
            return

        self.selected_file = path

        self.file_label.configure(
            text=path.name,
            text_color=COLORS["text_primary"],
        )

        self.file_details.configure(
            text=format_file_size(size),
            text_color=COLORS["success"],
        )

        self.password_entry.delete(0, "end")
        self._reset_results()

        self._show_status(
            "PDF selected. Ready for verification.",
            "success",
        )

    def _toggle_password_visibility(self):
        """Show or hide the PDF password."""

        self.password_entry.configure(
            show="" if self.show_password.get() else "*"
        )

    def _reset_results(self):
        """Reset the verification report."""

        for label in self.result_labels.values():
            label.configure(
                text="Not checked",
                text_color=COLORS["text_muted"],
            )

    def _start_verification(self):
        """Start PDF verification in a background thread."""

        if self.is_processing:
            return

        if self.selected_file is None:
            self._show_status(
                "Please select a PDF document first.",
                "danger",
            )
            return

        password = self.password_entry.get()

        self.is_processing = True

        self.verify_button.configure(
            state="disabled",
            text="Verifying...",
        )

        self.progress_bar.configure(mode="indeterminate")
        self.progress_bar.start()

        self._reset_results()

        self._show_status(
            "Inspecting document security and accessibility...",
            "info",
        )

        worker = threading.Thread(
            target=self._verification_worker,
            args=(self.selected_file, password),
            daemon=True,
        )
        worker.start()

    def _verification_worker(
        self,
        input_path: Path,
        password: str,
    ):
        """Perform verification away from the UI thread."""

        try:
            result = verify_pdf(
                file_path=input_path,
                password=password if password else None,
            )

            self.after(
                0,
                lambda: self._verification_completed(result),
            )

        except PDFVaultError as error:
            message = str(error)

            self.after(
                0,
                lambda: self._verification_failed(message),
            )

        except Exception as error:
            logger.error(
                "Unexpected verification interface error (%s).",
                type(error).__name__,
            )

            self.after(
                0,
                lambda: self._verification_failed(
                    "An unexpected error occurred during verification."
                ),
            )

    def _verification_completed(
        self,
        result: PDFVerificationResult,
    ):
        """Display the completed verification report."""

        self._finish_processing()

        self.result_labels["encryption"].configure(
            text=(
                "Encrypted"
                if result.is_encrypted
                else "Not encrypted"
            ),
            text_color=(
                COLORS["warning"]
                if result.is_encrypted
                else COLORS["success"]
            ),
        )

        self.result_labels["algorithm"].configure(
            text=result.encryption_algorithm or "None",
            text_color=COLORS["text_primary"],
        )

        if result.password_verified is True:
            password_text = "Verified"
            password_color = COLORS["success"]
        elif result.password_verified is False:
            password_text = "Incorrect password"
            password_color = COLORS["danger"]
        elif result.is_encrypted:
            password_text = "Not checked"
            password_color = COLORS["text_muted"]
        else:
            password_text = "Not required"
            password_color = COLORS["text_secondary"]

        self.result_labels["password"].configure(
            text=password_text,
            text_color=password_color,
        )

        if result.is_readable is True:
            readability_text = "Readable"
            readability_color = COLORS["success"]
        elif result.is_readable is False:
            readability_text = "Not readable"
            readability_color = COLORS["danger"]
        else:
            readability_text = "Not checked"
            readability_color = COLORS["text_muted"]

        self.result_labels["readability"].configure(
            text=readability_text,
            text_color=readability_color,
        )

        self.result_labels["pages"].configure(
            text=(
                str(result.page_count)
                if result.page_count is not None
                else "Unavailable"
            ),
            text_color=(
                COLORS["text_primary"]
                if result.page_count is not None
                else COLORS["text_muted"]
            ),
        )

        if result.is_encrypted and result.password_verified is False:
            self._show_status(
                "The PDF is encrypted, but the supplied password is incorrect.",
                "danger",
            )
        elif result.is_encrypted and result.password_verified is None:
            self._show_status(
                "Encryption detected. Enter the password to verify access.",
                "warning",
            )
        elif result.is_encrypted:
            self._show_status(
                "Verification successful. The encrypted PDF is readable.",
                "success",
            )
        else:
            self._show_status(
                "Verification successful. The PDF is readable and unencrypted.",
                "success",
            )

    def _verification_failed(self, message: str):
        """Display a friendly verification failure message."""

        self._finish_processing()
        self._show_status(message, "danger")

    def _finish_processing(self):
        """Restore the interface after processing."""

        self.is_processing = False

        self.progress_bar.stop()
        self.progress_bar.configure(mode="determinate")
        self.progress_bar.set(0)

        self.verify_button.configure(
            state="normal",
            text="Verify PDF",
        )

    def _show_status(self, message: str, status_type: str):
        """Display a status message using the appropriate colour."""

        status_colors = {
            "success": COLORS["success"],
            "danger": COLORS["danger"],
            "warning": COLORS["warning"],
            "info": COLORS["text_secondary"],
        }

        self.status_label.configure(
            text=message,
            text_color=status_colors.get(
                status_type,
                COLORS["text_secondary"],
            ),
        )
