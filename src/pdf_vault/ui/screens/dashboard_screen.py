
"""Dashboard screen for PDF Vault."""

import customtkinter as ctk

from pdf_vault.ui.theme import COLORS, FONTS, LAYOUT


class DashboardScreen(ctk.CTkFrame):
    """Main dashboard displaying application features."""

    def __init__(self, master, on_navigate):
        super().__init__(
            master,
            fg_color=COLORS["background"],
            corner_radius=0,
        )

        self.on_navigate = on_navigate

        self._build_header()
        self._build_welcome_section()
        self._build_feature_cards()
        self._build_security_notice()

    def _build_header(self):
        """Build the dashboard heading."""

        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        header.pack(
            fill="x",
            padx=LAYOUT["content_padding"],
            pady=(30, 10),
        )

        ctk.CTkLabel(
            header,
            text="Dashboard",
            font=FONTS["heading"],
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Manage and protect your PDF documents.",
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", pady=(6, 0))

    def _build_welcome_section(self):
        """Build the dashboard welcome panel."""

        welcome = ctk.CTkFrame(
            self,
            fg_color=COLORS["surface"],
            corner_radius=LAYOUT["corner_radius"],
        )
        welcome.pack(
            fill="x",
            padx=LAYOUT["content_padding"],
            pady=(20, 25),
        )

        ctk.CTkLabel(
            welcome,
            text="Your documents. Your security.",
            font=("Segoe UI", 21, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=25, pady=(25, 8))

        ctk.CTkLabel(
            welcome,
            text=(
                "Encrypt, decrypt and verify PDF documents "
                "securely on your computer."
            ),
            font=FONTS["body"],
            text_color=COLORS["text_secondary"],
            wraplength=650,
            justify="left",
        ).pack(anchor="w", padx=25, pady=(0, 22))

        ctk.CTkButton(
            welcome,
            text="Encrypt a PDF",
            width=155,
            height=40,
            font=FONTS["button"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=lambda: self.on_navigate("encrypt"),
        ).pack(anchor="w", padx=25, pady=(0, 25))

    def _build_feature_cards(self):
        """Display the three main PDF operations."""

        section = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        section.pack(
            fill="x",
            padx=LAYOUT["content_padding"],
            pady=(0, 20),
        )

        ctk.CTkLabel(
            section,
            text="PDF TOOLS",
            font=("Segoe UI", 11, "bold"),
            text_color=COLORS["text_muted"],
        ).pack(anchor="w", pady=(0, 14))

        cards_frame = ctk.CTkFrame(
            section,
            fg_color="transparent",
        )
        cards_frame.pack(fill="x")

        for column in range(3):
            cards_frame.grid_columnconfigure(
                column,
                weight=1,
                uniform="feature",
            )

        features = [
            (
                "Encrypt PDF",
                "Protect documents with AES-256 encryption.",
                "encrypt",
            ),
            (
                "Decrypt PDF",
                "Unlock documents using the correct password.",
                "decrypt",
            ),
            (
                "Verify PDF",
                "Inspect document encryption and accessibility.",
                "verify",
            ),
        ]

        for column, (title, description, screen_id) in enumerate(features):
            card = ctk.CTkFrame(
                cards_frame,
                fg_color=COLORS["surface"],
                corner_radius=LAYOUT["corner_radius"],
            )
            card.grid(
                row=0,
                column=column,
                sticky="nsew",
                padx=(0 if column == 0 else 7, 7 if column < 2 else 0),
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=FONTS["subheading"],
                text_color=COLORS["text_primary"],
            ).pack(anchor="w", padx=17, pady=(20, 8))

            ctk.CTkLabel(
                card,
                text=description,
                font=FONTS["small"],
                text_color=COLORS["text_secondary"],
                wraplength=180,
                justify="left",
            ).pack(
                anchor="w",
                fill="x",
                padx=17,
                pady=(0, 18),
            )

            ctk.CTkButton(
                card,
                text="Open tool",
                height=34,
                font=FONTS["body_bold"],
                fg_color=COLORS["surface_hover"],
                hover_color=COLORS["primary"],
                command=lambda selected=screen_id: (
                    self.on_navigate(selected)
                ),
            ).pack(
                anchor="w",
                padx=17,
                pady=(0, 17),
            )

    def _build_security_notice(self):
        """Display the offline security information."""

        notice = ctk.CTkFrame(
            self,
            fg_color=COLORS["surface"],
            corner_radius=LAYOUT["corner_radius"],
            border_width=1,
            border_color=COLORS["border"],
        )
        notice.pack(
            fill="x",
            padx=LAYOUT["content_padding"],
            pady=(5, 20),
        )

        ctk.CTkLabel(
            notice,
            text="Your privacy matters",
            font=FONTS["body_bold"],
            text_color=COLORS["success"],
        ).pack(anchor="w", padx=18, pady=(15, 5))

        ctk.CTkLabel(
            notice,
            text=(
                "PDF Vault processes your documents locally. "
                "Your files are not uploaded to a cloud service."
            ),
            font=FONTS["small"],
            text_color=COLORS["text_secondary"],
            wraplength=650,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(0, 15))
