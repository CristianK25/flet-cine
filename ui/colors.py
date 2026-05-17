import flet as ft

# --- Paleta de Colores "Dark Space Neon" ---
BG_COLOR = "#080B11"           # Deep space absolute dark
SURFACE_COLOR = "#111726"      # Glassmorphism/card solid base
SURFACE_HOVER = "#1B243B"      # Lighted up surface for hover effects
PRIMARY = "#8B5CF6"            # Electric Violet (Neon primary)
SECONDARY = "#6366F1"          # Bright Indigo (Neon secondary)
ACCENT = "#06B6D4"             # Vibrant Cyan (For details and links)
SUCCESS = "#10B981"            # Emerald Green
ERROR = "#F43F5E"              # Neon Rose Red

# Textos
TEXT_PRIMARY = "#F3F4F6"       # Off-white for maximum legibility
TEXT_SECONDARY = "#9CA3AF"     # Muted gray for subheadings
TEXT_MUTED = "#6B7280"         # Darker gray for details/dates

# --- Degradados Premium ---
BG_GRADIENT = ft.LinearGradient(
    begin=ft.alignment.Alignment(0, -1),
    end=ft.alignment.Alignment(0, 1),
    colors=["#0A0E1A", "#06080F"]
)

PRIMARY_GRADIENT = ft.LinearGradient(
    begin=ft.alignment.Alignment(-1, 0),
    end=ft.alignment.Alignment(1, 0),
    colors=[PRIMARY, SECONDARY]
)

ACCENT_GRADIENT = ft.LinearGradient(
    colors=[SECONDARY, ACCENT]
)

CARD_GRADIENT = ft.LinearGradient(
    begin=ft.alignment.Alignment(-1, -1),
    end=ft.alignment.Alignment(1, 1),
    colors=[SURFACE_COLOR, "#161E33"]
)

# --- Sombras Estéticas ---
SHADOW_CARD = ft.BoxShadow(
    spread_radius=1,
    blur_radius=12,
    color=ft.Colors.with_opacity(0.4, "#000000"),
    offset=ft.Offset(0, 4),
    blur_style=ft.BlurStyle.NORMAL
)

SHADOW_GLOW_PRIMARY = ft.BoxShadow(
    spread_radius=0,
    blur_radius=15,
    color=ft.Colors.with_opacity(0.3, PRIMARY),
    offset=ft.Offset(0, 4)
)

# --- Bordes Redondeados Estándar ---
BORDER_RADIUS_LG = 16
BORDER_RADIUS_MD = 12
BORDER_RADIUS_SM = 8
