
"""Reusable sidebar navigation component for PDF Vault."""

import customtkinter as ctk

from pdf_vault.config import APP_VERSION
from pdf_vault.ui.theme import COLORS, FONTS, LAYOUT


class Sidebar(ctk.CTkFrame):
    """Application sidebar containing branding and navigation."""

    def __init__(
        self,
        master,
        on_navigate,
        active_screen: str = "dashboard",
    ):
        super().__init__(
            master,
            width=LAYOUT["sidebar_width"],
            corner_radius=0,
            fg_color=COLORS["sidebar"],
        )

        self.on_navigate = on_navigate
        self.active_screen = active_screen
        self.navigation_buttons = {}

        self.grid_propagate(False)

        self._build_branding()
        self._build_navigation()
        self._build_footer()

    def _build_branding(self) -> None:
        """Display application branding."""

        branding_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        branding_frame.pack(
            fill="x",
            padx=22,
            pady=(30, 40),
        )

        logo = ctk.CTkLabel(
            branding_frame,
            text="PDF",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["primary"],
        )
        logo.pack(anchor="w")

        name = ctk.CTkLabel(
            branding_frame,
            text="VAULT",
            font=("Segoe UI", 17, "bold"),
            text_color=COLORS["text_primary"],
        )
        name.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            branding_frame,
            text="SECURE DOCUMENT MANAGER",
            font=("Segoe UI", 9),
            text_color=COLORS["text_muted"],
        )
        subtitle.pack(anchor="w", pady=(5, 0))

    def _build_navigation(self) -> None:
        """Create the main navigation buttons."""

        navigation_label = ctk.CTkLabel(
            self,
            text="WORKSPACE",
            font=("Segoe UI", 10, "bold"),
            text_color=COLORS["text_muted"],
        )
        navigation_label.pack(
            anchor="w",
            padx=22,
            pady=(0, 12),
        )

        navigation_items = [
            ("dashboard", "Dashboard"),
            ("encrypt", "Encrypt PDF"),
            ("decrypt", "Decrypt PDF"),
            ("verify", "Verify PDF"),
        ]

        for screen_id, label in navigation_items:
            button = ctk.CTkButton(
                self,
                text=label,
                height=42,
                corner_radius=8,
                anchor="w",
                font=FONTS["body_bold"],
                fg_color=(
                    COLORS["primary"]
                    if screen_id == self.active_screen
                    else "transparent"
                ),
                hover_color=(
                    COLORS["primary_hover"]
                    if screen_id == self.active_screen
                    else COLORS["surface_hover"]
                ),
                text_color=COLORS["text_primary"],
                command=lambda selected=screen_id: (
                    self.on_navigate(selected)
                ),
            )

            button.pack(
                fill="x",
                padx=14,
                pady=4,
            )

            self.navigation_buttons[screen_id] = button

    def _build_footer(self) -> None:
        """Display application version information."""

        footer = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        footer.pack(
            side="bottom",
            fill="x",
            padx=22,
            pady=22,
        )

        version_label = ctk.CTkLabel(
            footer,
            text=f"PDF Vault v{APP_VERSION}",
            font=FONTS["small"],
            text_color=COLORS["text_muted"],
        )
        version_label.pack(anchor="w")

        status_label = ctk.CTkLabel(
            footer,
            text="●  Offline & Secure",
            font=FONTS["small"],
            text_color=COLORS["success"],
        )
        status_label.pack(anchor="w", pady=(6, 0))

    def set_active_screen(self, screen_id: str) -> None:
        """Update the visual state of the selected navigation item."""

        if screen_id not in self.navigation_buttons:
            return

        self.active_screen = screen_id

        for button_id, button in self.navigation_buttons.items():
            is_active = button_id == screen_id

            button.configure(
                fg_color=(
                    COLORS["primary"]
                    if is_active
                    else "transparent"
                ),
                hover_color=(
                    COLORS["primary_hover"]
                    if is_active
                    else COLORS["surface_hover"]
                ),
            )
