
"""Main application window for PDF Vault."""

import customtkinter as ctk

from pdf_vault.config import (
    MIN_WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_TITLE,
    WINDOW_WIDTH,
)
from pdf_vault.ui.components.sidebar import Sidebar
from pdf_vault.ui.screens.dashboard_screen import DashboardScreen
from pdf_vault.ui.screens.decrypt_screen import DecryptScreen
from pdf_vault.ui.screens.encrypt_screen import EncryptScreen
from pdf_vault.ui.screens.verify_screen import VerifyScreen
from pdf_vault.ui.theme import COLORS, configure_theme


class PDFVaultApp(ctk.CTk):
    """Main PDF Vault desktop application."""

    def __init__(self):
        configure_theme()
        super().__init__()

        self.title(WINDOW_TITLE)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        self.configure(fg_color=COLORS["background"])

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(
            self,
            on_navigate=self.navigate,
        )
        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        self.content_area = ctk.CTkFrame(
            self,
            fg_color=COLORS["background"],
            corner_radius=0,
        )
        self.content_area.grid(
            row=0,
            column=1,
            sticky="nsew",
        )
        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(0, weight=1)

        self.current_screen = None

        self.navigate("dashboard")

    def navigate(self, screen_id: str) -> None:
        """Display the selected application screen."""

        # Prevent navigation while a background operation is running.
        if (
            isinstance(
                self.current_screen,
                (EncryptScreen, DecryptScreen, VerifyScreen),
            )
            and self.current_screen.is_processing
        ):
            if isinstance(self.current_screen, EncryptScreen):
                operation = "encryption"
            elif isinstance(self.current_screen, DecryptScreen):
                operation = "decryption"
            else:
                operation = "verification"

            self.current_screen._show_status(
                f"Please wait for {operation} to finish before navigating.",
                "warning",
            )
            return

        if self.current_screen is not None:
            self.current_screen.destroy()

        self.sidebar.set_active_screen(screen_id)

        if screen_id == "dashboard":
            screen = DashboardScreen(
                self.content_area,
                on_navigate=self.navigate,
            )
        elif screen_id == "encrypt":
            screen = EncryptScreen(self.content_area)
        elif screen_id == "decrypt":
            screen = DecryptScreen(self.content_area)
        elif screen_id == "verify":
            screen = VerifyScreen(self.content_area)
        else:
            screen = self._create_placeholder_screen(screen_id)

        screen.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        self.current_screen = screen

    def _create_placeholder_screen(self, screen_id: str):
        """Display a fallback screen for an unsupported navigation target."""

        screen = ctk.CTkFrame(
            self.content_area,
            fg_color=COLORS["background"],
            corner_radius=0,
        )

        ctk.CTkLabel(
            screen,
            text="Page not found",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(
            anchor="w",
            padx=30,
            pady=(35, 12),
        )

        ctk.CTkLabel(
            screen,
            text=f"The requested page '{screen_id}' is unavailable.",
            font=("Segoe UI", 13),
            text_color=COLORS["text_secondary"],
        ).pack(
            anchor="w",
            padx=30,
        )

        return screen
