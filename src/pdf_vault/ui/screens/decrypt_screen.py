
"""PDF decryption screen for PDF Vault."""

import logging
import threading
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk
from pypdf import PdfReader

from pdf_vault.config import OUTPUT_DIR
from pdf_vault.core.exceptions import PDFVaultError
from pdf_vault.services.decryption_service import decrypt_pdf
from pdf_vault.ui.theme import COLORS, FONTS, LAYOUT
from pdf_vault.utils.file_utils import (
    create_directory,
    format_file_size,
    get_file_size,
)

logger = logging.getLogger("PDF Vault")


class DecryptScreen(ctk.CTkFrame):
    """Interface for selecting and decrypting PDF documents."""

    def __init__(self, master):
        super().__init__(
            master,
            fg_color=COLORS["background"],
            corner_radius=0,
        )

        self.selected_file: Path | None = None
        self.output_directory = Path(OUTPUT_DIR)
        self.is_processing = False

        self.file_label = None
        self.file_details = None
        self.password_entry = None
        self.output_label = None
        self.progress_bar = None
        self.status_label = None
        self.decrypt_button = None

        self._build_interface()

    def _build_interface(self):
        """Build the decryption interface."""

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
        self._build_output_section(content)
        self._build_action_section(content)

    def _build_header(self, parent):
        """Display the screen heading."""

        ctk.CTkLabel(
            parent,
            text="Decrypt PDF",
            font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            parent,
            text="Unlock password-protected PDF documents.",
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
        """Build the encrypted PDF selection section."""

        section = self._create_section(
            parent,
            "1. Select encrypted PDF",
            "Choose a password-protected PDF document to unlock.",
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
        """Build the password entry section."""

        section = self._create_section(
            parent,
            "2. Enter PDF password",
            "Enter the password used to protect this document.",
        )

        self.password_entry = ctk.CTkEntry(
            section,
            height=42,
            placeholder_text="Enter PDF password",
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

    def _build_output_section(self, parent):
        """Build the output folder selection section."""

        section = self._create_section(
            parent,
            "3. Output location",
            "Choose where the decrypted document will be saved.",
        )

        output_row = ctk.CTkFrame(
            section,
            fg_color="transparent",
        )
        output_row.pack(
            fill="x",
            padx=20,
            pady=(0, 18),
        )

        self.output_label = ctk.CTkLabel(
            output_row,
            text=str(self.output_directory),
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            anchor="w",
        )
        self.output_label.pack(
            side="left",
            fill="x",
            expand=True,
        )

        ctk.CTkButton(
            output_row,
            text="Change folder",
            width=125,
            height=36,
            fg_color=COLORS["surface_hover"],
            hover_color=COLORS["primary"],
            command=self._select_output_directory,
        ).pack(side="right", padx=(10, 0))

    def _build_action_section(self, parent):
        """Build the decryption button and processing feedback."""

        action = ctk.CTkFrame(
            parent,
            fg_color="transparent",
        )
        action.pack(fill="x", pady=(5, 20))

        self.decrypt_button = ctk.CTkButton(
            action,
            text="Decrypt PDF",
            height=46,
            width=180,
            font=FONTS["button"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self._start_decryption,
        )
        self.decrypt_button.pack(anchor="w")

        self.progress_bar = ctk.CTkProgressBar(
            action,
            height=8,
            progress_color=COLORS["primary"],
        )
        self.progress_bar.pack(fill="x", pady=(18, 8))
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            action,
            text="Ready to decrypt.",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            anchor="w",
        )
        self.status_label.pack(anchor="w")

    def _select_pdf(self):
        """Open a dialog to select an encrypted PDF."""

        selected = filedialog.askopenfilename(
            title="Select encrypted PDF",
            filetypes=[
                ("PDF documents", "*.pdf"),
                ("All files", "*.*"),
            ],
        )

        if not selected:
            return

        try:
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

            reader = PdfReader(str(path), strict=False)

            if not reader.is_encrypted:
                self.selected_file = None
                self.file_label.configure(
                    text="No document selected",
                    text_color=COLORS["text_muted"],
                )
                self.file_details.configure(
                    text="File information will appear here."
                )
                self._show_status(
                    "This PDF is not password-protected.",
                    "warning",
                )
                return

            self.selected_file = path
            size = get_file_size(path)

            self.file_label.configure(
                text=path.name,
                text_color=COLORS["text_primary"],
            )

            self.file_details.configure(
                text=(
                    f"{format_file_size(size)}  |  "
                    "Password-protected PDF"
                ),
                text_color=COLORS["success"],
            )

            if (
                self.selected_file.parent.resolve()
                == self.output_directory.resolve()
            ):
                self._show_status(
                    "Select a different output folder before decrypting.",
                    "warning",
                )
            else:
                self._show_status(
                    "Encrypted PDF selected successfully.",
                    "success",
                )

        except Exception as error:
            self.selected_file = None

            self.file_label.configure(
                text="No document selected",
                text_color=COLORS["text_muted"],
            )
            self.file_details.configure(
                text="File information will appear here."
            )

            logger.error(
                "Unable to inspect selected PDF (%s).",
                type(error).__name__,
            )

            self._show_status(
                "The selected PDF is invalid, corrupted, or unreadable.",
                "danger",
            )

    def _select_output_directory(self):
        """Open a dialog to select the output folder."""

        selected = filedialog.askdirectory(
            title="Select output folder",
            initialdir=(
                str(self.output_directory)
                if self.output_directory.exists()
                else None
            ),
            mustexist=True,
        )

        if selected:
            self.output_directory = Path(selected)

            self.output_label.configure(
                text=str(self.output_directory),
            )

            if (
                self.selected_file is not None
                and self.selected_file.parent.resolve()
                == self.output_directory.resolve()
            ):
                self._show_status(
                    "This is the original PDF folder. "
                    "Choose a different output folder.",
                    "warning",
                )
            else:
                self._show_status(
                    "Output folder selected successfully.",
                    "success",
                )

    def _toggle_password_visibility(self):
        """Show or hide the PDF password."""

        self.password_entry.configure(
            show="" if self.show_password.get() else "*"
        )

    def _start_decryption(self):
        """Validate the form and start background decryption."""

        if self.is_processing:
            return

        if self.selected_file is None:
            self._show_status(
                "Please select an encrypted PDF first.",
                "danger",
            )
            return

        password = self.password_entry.get()

        if not password:
            self.password_entry.focus_set()
            self._show_status(
                "Please enter the PDF password.",
                "danger",
            )
            return

        if (
            self.selected_file.parent.resolve()
            == self.output_directory.resolve()
        ):
            self._show_status(
                "Choose a different output folder. "
                "The encrypted original must be preserved.",
                "warning",
            )
            return

        try:
            output_directory = create_directory(
                self.output_directory
            )
        except PDFVaultError as error:
            self._show_status(str(error), "danger")
            return

        self.is_processing = True

        self.decrypt_button.configure(
            state="disabled",
            text="Decrypting...",
        )

        self.progress_bar.configure(mode="indeterminate")
        self.progress_bar.start()

        self._show_status(
            "Decrypting and verifying your document...",
            "info",
        )

        worker = threading.Thread(
            target=self._decryption_worker,
            args=(
                self.selected_file,
                output_directory,
                password,
            ),
            daemon=True,
        )
        worker.start()

    def _decryption_worker(
        self,
        input_path: Path,
        output_directory: Path,
        password: str,
    ):
        """Perform decryption away from the UI thread."""

        try:
            output_path = decrypt_pdf(
                input_path=input_path,
                output_directory=output_directory,
                password=password,
            )

            self.after(
                0,
                lambda: self._decryption_completed(output_path),
            )

        except PDFVaultError as error:
            message = str(error)

            self.after(
                0,
                lambda: self._decryption_failed(message),
            )

        except Exception as error:
            logger.error(
                "Unexpected decryption interface error (%s).",
                type(error).__name__,
            )

            self.after(
                0,
                lambda: self._decryption_failed(
                    "An unexpected error occurred during decryption."
                ),
            )

    def _decryption_completed(self, output_path: Path):
        """Update the interface after successful decryption."""

        self._finish_processing()

        self._show_status(
            f"Decryption successful: {output_path.name}",
            "success",
        )

        self.password_entry.delete(0, "end")

    def _decryption_failed(self, message: str):
        """Display a friendly decryption failure message."""

        self._finish_processing()
        self._show_status(message, "danger")

    def _finish_processing(self):
        """Restore the interface after processing."""

        self.is_processing = False

        self.progress_bar.stop()
        self.progress_bar.configure(mode="determinate")
        self.progress_bar.set(0)

        self.decrypt_button.configure(
            state="normal",
            text="Decrypt PDF",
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
