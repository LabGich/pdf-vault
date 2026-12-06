
"""PDF encryption screen for PDF Vault."""

import logging
import threading
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk
from pypdf import PdfReader

from pdf_vault.config import MIN_PASSWORD_LENGTH, OUTPUT_DIR
from pdf_vault.core.exceptions import PDFVaultError
from pdf_vault.core.validators import validate_pdf_file
from pdf_vault.services.encryption_service import encrypt_pdf
from pdf_vault.ui.theme import COLORS, FONTS, LAYOUT
from pdf_vault.utils.file_utils import (
    create_directory,
    format_file_size,
    get_file_size,
)

logger = logging.getLogger("PDF Vault")


class EncryptScreen(ctk.CTkFrame):
    """Interface for selecting and encrypting PDF documents."""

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
        self.password_entry = None
        self.confirmation_entry = None
        self.output_label = None
        self.strength_label = None
        self.progress_bar = None
        self.status_label = None
        self.encrypt_button = None

        self._build_interface()

    def _build_interface(self):
        """Build the encryption interface."""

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
            text="Encrypt PDF",
            font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            parent,
            text="Protect your documents with AES-256 encryption.",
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
            "Choose an unencrypted PDF document to protect.",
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
        """Build the password and confirmation fields."""

        section = self._create_section(
            parent,
            "2. Set encryption password",
            f"Use a password with at least {MIN_PASSWORD_LENGTH} characters.",
        )

        self.password_entry = ctk.CTkEntry(
            section,
            height=42,
            placeholder_text="Enter encryption password",
            show="*",
        )
        self.password_entry.pack(
            fill="x",
            padx=20,
            pady=(0, 10),
        )
        self.password_entry.bind(
            "<KeyRelease>",
            self._update_password_strength,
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
        ).pack(anchor="w", padx=20, pady=(0, 8))

        self.strength_label = ctk.CTkLabel(
            section,
            text="Password strength: Not entered",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
        )
        self.strength_label.pack(
            anchor="w",
            padx=20,
            pady=(0, 12),
        )

        # live password confirmation feedback
        self.confirmation_entry = ctk.CTkEntry(
            section,
            height=42,
            placeholder_text="Confirm encryption password",
            show="*",
        )
        self.confirmation_entry.pack(
            fill="x",
            padx=20,
            pady=(0, 10),
        )
        
        self.confirmation_entry.bind(
            "<KeyRelease>",
            self._validate_password_confirmation,
        )

        self.confirmation_feedback = ctk.CTkLabel(
            section,
            text="",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
        )
        self.confirmation_feedback.pack(
            anchor="w",
            padx=20,
            pady=(0, 10),
        )


        self.show_confirmation = ctk.BooleanVar(value=False)

        ctk.CTkCheckBox(
            section,
            text="Show confirmation",
            variable=self.show_confirmation,
            command=self._toggle_confirmation_visibility,
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
        ).pack(anchor="w", padx=20, pady=(0, 18))

    def _build_output_section(self, parent):
        """Build the output folder selection section."""

        section = self._create_section(
            parent,
            "3. Output location",
            "Choose where the encrypted document will be saved.",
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
        """Build the encryption action and status panel."""

        action = ctk.CTkFrame(
            parent,
            fg_color="transparent",
        )
        action.pack(fill="x", pady=(5, 20))

        self.encrypt_button = ctk.CTkButton(
            action,
            text="Encrypt PDF",
            height=46,
            width=180,
            font=FONTS["button"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self._start_encryption,
        )
        self.encrypt_button.pack(anchor="w", pady=(0, 16))

        # Dedicated operation status panel.
        self.status_panel = ctk.CTkFrame(
            action,
            fg_color=COLORS["surface"],
            corner_radius=LAYOUT["corner_radius"],
        )
        self.status_panel.pack(fill="x")

        status_header = ctk.CTkFrame(
            self.status_panel,
            fg_color="transparent",
        )
        status_header.pack(
            fill="x",
            padx=18,
            pady=(14, 8),
        )

        self.status_indicator = ctk.CTkLabel(
            status_header,
            text="●",
            font=("Segoe UI", 13),
            text_color=COLORS["text_muted"],
        )
        self.status_indicator.pack(side="left")

        ctk.CTkLabel(
            status_header,
            text="Operation status",
            font=FONTS["body_bold"],
            text_color=COLORS["text_primary"],
        ).pack(side="left", padx=(8, 0))

        self.status_state_label = ctk.CTkLabel(
            status_header,
            text="READY",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
        )
        self.status_state_label.pack(side="right")

        self.progress_bar = ctk.CTkProgressBar(
            self.status_panel,
            height=8,
            progress_color=COLORS["primary"],
        )
        self.progress_bar.pack(
            fill="x",
            padx=18,
            pady=(4, 10),
        )
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            self.status_panel,
            text="Ready to encrypt.",
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            anchor="w",
            wraplength=650,
            justify="left",
        )
        self.status_label.pack(
            fill="x",
            padx=18,
            pady=(0, 15),
        )


    def _select_pdf(self):
        """Open a dialog to select a PDF document."""

        selected = filedialog.askopenfilename(
            title="Select PDF document",
            filetypes=[
                ("PDF documents", "*.pdf"),
                ("All files", "*.*"),
            ],
        )

        if not selected:
            return

        try:
            path = validate_pdf_file(selected)
            reader = PdfReader(str(path), strict=False)
            size = get_file_size(path)

            self.selected_file = path

            self.file_label.configure(
                text=path.name,
                text_color=COLORS["text_primary"],
            )

            self.file_details.configure(
                text=(
                    f"{format_file_size(size)}  |  "
                    f"{len(reader.pages)} pages"
                ),
                text_color=COLORS["success"],
            )

            if self.selected_file.parent.resolve() == self.output_directory.resolve():
                self._show_status(
                    "Select a different output folder before encrypting.",
                    "warning",
                )
            else:
                self._show_status(
                    "PDF selected successfully.",
                    "success",
                )

        except PDFVaultError as error:
            self.selected_file = None
            self.file_label.configure(
                text="No document selected",
                text_color=COLORS["text_muted"],
            )
            self.file_details.configure(
                text="File information will appear here."
            )
            self._show_status(str(error), "danger")

        except Exception as error:
            self.selected_file = None
            logger.error(
                "Unable to inspect selected PDF (%s).",
                type(error).__name__,
            )
            self._show_status(
                "Unable to read the selected PDF.",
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
        """Show or hide the encryption password."""

        self.password_entry.configure(
            show="" if self.show_password.get() else "*"
        )

    def _toggle_confirmation_visibility(self):
        """Show or hide the confirmation password."""

        self.confirmation_entry.configure(
            show="" if self.show_confirmation.get() else "*"
        )

    
    def _update_password_strength(self, _event=None):
        """Update password strength and confirmation feedback."""

        password = self.password_entry.get()

        if not password:
            self.strength_label.configure(
                text="Password strength: Not entered",
                text_color=COLORS["text_muted"],
            )
        else:
            score = sum(
                (
                    len(password) >= MIN_PASSWORD_LENGTH,
                    any(char.islower() for char in password),
                    any(char.isupper() for char in password),
                    any(char.isdigit() for char in password),
                    any(not char.isalnum() for char in password),
                    len(password) >= 16,
                )
            )

            if len(password) < MIN_PASSWORD_LENGTH or score <= 2:
                strength = "Weak"
                color = COLORS["danger"]
            elif score <= 4:
                strength = "Moderate"
                color = COLORS["warning"]
            else:
                strength = "Strong"
                color = COLORS["success"]

            self.strength_label.configure(
                text=f"Password strength: {strength}",
                text_color=color,
            )

        if self.confirmation_entry.get():
            self._validate_password_confirmation()


    def _validate_password_confirmation(self, _event=None) -> bool:
        """Validate password confirmation and provide immediate feedback."""

        password = self.password_entry.get()
        confirmation = self.confirmation_entry.get()

        if not confirmation:
            self.confirmation_feedback.configure(text="")
            self.confirmation_entry.configure(
                border_color=COLORS["border"],
            )
            return False

        if password != confirmation:
            self.confirmation_feedback.configure(
                text="Passwords do not match.",
                text_color=COLORS["danger"],
            )
            self.confirmation_entry.configure(
                border_color=COLORS["danger"],
            )
            return False

        self.confirmation_feedback.configure(
            text="Passwords match.",
            text_color=COLORS["success"],
        )
        self.confirmation_entry.configure(
            border_color=COLORS["success"],
        )

        return True

    def _start_encryption(self):
        """Validate the form and start background encryption."""

        if self.is_processing:
            return

        if self.selected_file is None:
            self._show_status(
                "Please select a PDF document first.",
                "danger",
            )
            return

        password = self.password_entry.get()
        confirmation = self.confirmation_entry.get()

        if len(password) < MIN_PASSWORD_LENGTH:
            self._show_status(
                f"Password must contain at least "
                f"{MIN_PASSWORD_LENGTH} characters.",
                "danger",
            )
            return

        if not password.strip():
            self._show_status(
                "Password cannot be empty.",
                "danger",
            )
            return

        if not confirmation:
            self.confirmation_entry.focus_set()
            self._show_status(
                "Please confirm your encryption password.",
                "danger",
            )
            return

        if not self._validate_password_confirmation():
            self.confirmation_entry.focus_set()
            self._show_status(
                "Your passwords do not match. Please check the confirmation.",
                "danger",
            )
            return

        if (
            self.selected_file.parent.resolve()
            == self.output_directory.resolve()
        ):
            self._show_status(
                "Choose a different output folder. "
                "The original PDF must be preserved.",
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
        self.encrypt_button.configure(
            state="disabled",
            text="Encrypting...",
        )
        self.progress_bar.configure(mode="indeterminate")
        self.progress_bar.start()
        self._show_status(
            "Encrypting and verifying your document...",
            "info",
        )

        worker = threading.Thread(
            target=self._encryption_worker,
            args=(
                self.selected_file,
                output_directory,
                password,
            ),
            daemon=True,
        )
        worker.start()

    def _encryption_worker(
        self,
        input_path: Path,
        output_directory: Path,
        password: str,
    ):
        """Perform encryption away from the UI thread."""

        try:
            output_path = encrypt_pdf(
                input_path=input_path,
                output_directory=output_directory,
                password=password,
            )

            self.after(
                0,
                lambda: self._encryption_completed(output_path),
            )

        except PDFVaultError as error:
            message = str(error)
            self.after(
                0,
                lambda: self._encryption_failed(message),
            )

        except Exception as error:
            logger.error(
                "Unexpected encryption interface error (%s).",
                type(error).__name__,
            )
            self.after(
                0,
                lambda: self._encryption_failed(
                    "An unexpected error occurred during encryption."
                ),
            )

    def _encryption_completed(self, output_path: Path):
        """Update the interface after successful encryption."""

        self._finish_processing()

        self._show_status(
            f"Encryption successful: {output_path.name}",
            "success",
        )

        self.password_entry.delete(0, "end")
        self.confirmation_entry.delete(0, "end")
        self._update_password_strength()

    def _encryption_failed(self, message: str):
        """Display a friendly encryption failure message."""

        self._finish_processing()
        self._show_status(message, "danger")

    def _finish_processing(self):
        """Restore the interface after processing."""

        self.is_processing = False

        self.progress_bar.stop()
        self.progress_bar.configure(mode="determinate")
        self.progress_bar.set(0)

        self.encrypt_button.configure(
            state="normal",
            text="Encrypt PDF",
        )

    
    def _show_status(self, message: str, status_type: str):
        """Display the operation status and update its visual state."""

        status_config = {
            "success": {
                "label": "COMPLETED",
                "color": COLORS["success"],
            },
            "danger": {
                "label": "FAILED",
                "color": COLORS["danger"],
            },
            "warning": {
                "label": "ATTENTION",
                "color": COLORS["warning"],
            },
            "info": {
                "label": "PROCESSING",
                "color": COLORS["primary"],
            },
        }

        config = status_config.get(
            status_type,
            {
                "label": "READY",
                "color": COLORS["text_secondary"],
            },
        )

        self.status_indicator.configure(
            text_color=config["color"],
        )

        self.status_state_label.configure(
            text=config["label"],
            text_color=config["color"],
        )

        self.status_label.configure(
            text=message,
            text_color=config["color"],
        )

