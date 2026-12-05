
"""Visual theme configuration for PDF Vault."""

import customtkinter as ctk

# Application appearance
APPEARANCE_MODE = "dark"
COLOR_THEME = "blue"

# Main color palette
COLORS = {
    "background": "#0B1120",
    "sidebar": "#111827",
    "surface": "#172033",
    "surface_hover": "#202D43",
    "border": "#263449",
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "success": "#10B981",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "text_primary": "#F8FAFC",
    "text_secondary": "#94A3B8",
    "text_muted": "#64748B",
}

# Typography
FONTS = {
    "heading": ("Segoe UI", 24, "bold"),
    "subheading": ("Segoe UI", 18, "bold"),
    "body": ("Segoe UI", 13),
    "body_bold": ("Segoe UI", 13, "bold"),
    "small": ("Segoe UI", 11),
    "button": ("Segoe UI", 13, "bold"),
}

# Layout dimensions
LAYOUT = {
    "sidebar_width": 230,
    "header_height": 80,
    "content_padding": 30,
    "corner_radius": 12,
}


def configure_theme() -> None:
    """Apply the application's global appearance settings."""
    ctk.set_appearance_mode(APPEARANCE_MODE)
    ctk.set_default_color_theme(COLOR_THEME)
