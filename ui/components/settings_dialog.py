import flet as ft
from ui.colors import (
    PRIMARY, SECONDARY, ACCENT, SUCCESS, ERROR,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED, BORDER_RADIUS_MD
)

class SettingsDialog(ft.AlertDialog):
    def __init__(self, tmdb_service, calendar_service, on_save_callback, page: ft.Page):
        super().__init__()
        self.tmdb_service = tmdb_service
        self.calendar_service = calendar_service
        self.on_save_callback = on_save_callback
        self.page_ref = page

        # Configuración básica de la modal
        self.title = ft.Row([
            ft.Icon(ft.Icons.SETTINGS, color=PRIMARY, size=24),
            ft.Text("Ajustes de Cine Tracker", color=TEXT_PRIMARY, size=20, weight=ft.FontWeight.BOLD)
        ], alignment=ft.MainAxisAlignment.START, spacing=8)
        
        self.bgcolor = "#0F1422"
        self.surface_tint_color = "transparent"
        self.modal = False

        # Campos de texto y estado
        self.input_tmdb = ft.TextField(
            label="TMDB API Key",
            password=True,
            can_reveal_password=True,
            value=self.tmdb_service.api_key,
            border_color=SECONDARY,
            focused_border_color=PRIMARY,
            text_size=13,
            label_style=ft.TextStyle(color=TEXT_SECONDARY),
            expand=True
        )

        # Construir y renderizar contenido
        self.content = self._build_content()
        self.actions = [
            ft.TextButton(
                "Cerrar",
                style=ft.ButtonStyle(color=TEXT_SECONDARY),
                on_click=lambda _: self.close()
            )
        ]

    def close(self):
        self.open = False
        self.page_ref.update()

    def _build_content(self):
        # --- SECCIÓN 1: TMDB SETUP ---
        tmdb_status_icon = ft.Icon(
            ft.Icons.CHECK_CIRCLE if self.tmdb_service.is_configured() else ft.Icons.CANCEL,
            color=SUCCESS if self.tmdb_service.is_configured() else ERROR,
            size=16
        )
        tmdb_status_text = ft.Text(
            "API Key configurada (Conectado)" if self.tmdb_service.is_configured() else "Sin configurar (Modo Mock / Simulado)",
            color=SUCCESS if self.tmdb_service.is_configured() else TEXT_MUTED,
            size=12,
            weight=ft.FontWeight.W_500
        )
        
        btn_save_tmdb = ft.ElevatedButton(
            "Guardar",
            style=ft.ButtonStyle(
                color=TEXT_PRIMARY,
                bgcolor=PRIMARY,
                shape=ft.RoundedRectangleBorder(radius=6)
            ),
            on_click=self._save_tmdb_key
        )

        tmdb_card = ft.Container(
            content=ft.Column([
                ft.Text("1. Integración de Películas (TMDB)", size=14, color=TEXT_PRIMARY, weight=ft.FontWeight.BOLD),
                ft.Row([tmdb_status_icon, tmdb_status_text], spacing=6),
                ft.Row([self.input_tmdb, btn_save_tmdb], spacing=8, alignment=ft.MainAxisAlignment.CENTER),
                ft.Text("Obtené una API Key gratuita registrándote en themoviedb.org.", size=11, color=TEXT_MUTED)
            ], spacing=10),
            padding=14,
            bgcolor="#171D2F",
            border_radius=BORDER_RADIUS_MD
        )

        # --- SECCIÓN 2: GOOGLE CALENDAR SETUP ---
        is_o_auth_available = self.calendar_service.is_configured()
        is_authenticated = self.calendar_service.is_authenticated()

        # Badges de Google Status
        g_setup_icon = ft.Icon(
            ft.Icons.KEY if is_o_auth_available else ft.Icons.KEY_OFF,
            color=SUCCESS if is_o_auth_available else ERROR,
            size=16
        )
        g_setup_text = ft.Text(
            "Archivo credentials.json detectado" if is_o_auth_available else "Falta credentials.json",
            color=SUCCESS if is_o_auth_available else ERROR,
            size=12,
            weight=ft.FontWeight.W_500
        )

        g_auth_icon = ft.Icon(
            ft.Icons.VERIFIED_USER if is_authenticated else ft.Icons.NO_ACCOUNTS,
            color=SUCCESS if is_authenticated else TEXT_MUTED,
            size=16
        )
        g_auth_text = ft.Text(
            "Autenticado con Google" if is_authenticated else "Sesión no iniciada (Modo Simulación)",
            color=SUCCESS if is_authenticated else TEXT_MUTED,
            size=12,
            weight=ft.FontWeight.W_500
        )

        # Botón de Vinculación Google OAuth
        if not is_o_auth_available:
            btn_google = ft.ElevatedButton(
                "Sincronizar con Google",
                icon=ft.Icons.SYNC,
                disabled=True,
                style=ft.ButtonStyle(
                    color=TEXT_MUTED,
                    bgcolor=ft.Colors.with_opacity(0.1, TEXT_MUTED),
                    shape=ft.RoundedRectangleBorder(radius=6)
                )
            )
        elif is_authenticated:
            btn_google = ft.ElevatedButton(
                "Desvincular Cuenta",
                icon=ft.Icons.LOGOUT,
                style=ft.ButtonStyle(
                    color=TEXT_PRIMARY,
                    bgcolor=ERROR,
                    shape=ft.RoundedRectangleBorder(radius=6)
                ),
                on_click=self._logout_google
            )
        else:
            btn_google = ft.ElevatedButton(
                "Vincular Cuenta (OAuth)",
                icon=ft.Icons.LINK,
                style=ft.ButtonStyle(
                    color=TEXT_PRIMARY,
                    bgcolor=SECONDARY,
                    shape=ft.RoundedRectangleBorder(radius=6)
                ),
                on_click=self._login_google
            )

        # Guía instructiva para Google Calendar
        guide_box = ft.Container(
            content=ft.Column([
                ft.Text("¿Cómo habilitar la sincronización real?", size=12, color=ACCENT, weight=ft.FontWeight.BOLD),
                ft.Text(
                    "1. Ingresá a Google Cloud Console.\n"
                    "2. Habilitá la 'Google Calendar API' para tu cuenta.\n"
                    "3. Creá credenciales de tipo 'ID de cliente de OAuth 2.0' (Desktop App).\n"
                    "4. Descargá el JSON de secretos, renombralo a 'credentials.json' y pegalo en la carpeta raíz del proyecto.\n"
                    "5. ¡Listo! Ya podrás iniciar sesión de forma oficial.",
                    size=11, color=TEXT_SECONDARY, height=100
                )
            ], spacing=6),
            padding=10,
            bgcolor="#0E1220",
            border_radius=8,
            visible=not is_authenticated
        )

        google_card = ft.Container(
            content=ft.Column([
                ft.Text("2. Google Calendar Sync", size=14, color=TEXT_PRIMARY, weight=ft.FontWeight.BOLD),
                ft.Row([g_setup_icon, g_setup_text], spacing=6),
                ft.Row([g_auth_icon, g_auth_text], spacing=6),
                ft.Container(height=2),
                ft.Row([btn_google], alignment=ft.MainAxisAlignment.CENTER),
                ft.Container(height=2),
                guide_box
            ], spacing=10),
            padding=14,
            bgcolor="#171D2F",
            border_radius=BORDER_RADIUS_MD
        )

        # Layout vertical general
        return ft.Container(
            content=ft.Column([
                tmdb_card,
                ft.Container(height=4),
                google_card
            ], spacing=10, tight=True),
            width=420
        )

    def _save_tmdb_key(self, e):
        """Guarda la API Key ingresada en el archivo local."""
        key = self.input_tmdb.value
        success = self.tmdb_service.save_api_key(key)
        
        if success:
            self.page_ref.snack_bar = ft.SnackBar(
                content=ft.Text("¡API Key de TMDB guardada con éxito!"),
                bgcolor=SUCCESS,
                duration=3000
            )
            self.page_ref.snack_bar.open = True
            
            # Recargar contenidos del diálogo
            self.content = self._build_content()
            self.page_ref.update()
            
            # Disparar callback para refrescar la grilla principal
            if self.on_save_callback:
                self.on_save_callback()
        else:
            self.page_ref.snack_bar = ft.SnackBar(
                content=ft.Text("Error al guardar la API Key localmente."),
                bgcolor=ERROR,
                duration=3000
            )
            self.page_ref.snack_bar.open = True
        self.page_ref.update()

    def _login_google(self, e):
        """Dispara el flujo oficial de OAuth2."""
        self.page_ref.snack_bar = ft.SnackBar(
            content=ft.Row([
                ft.ProgressRing(width=20, height=20, color=TEXT_PRIMARY),
                ft.Text("Abriendo el navegador para autenticar con Google...")
            ], spacing=10),
            bgcolor=PRIMARY,
            duration=5000
        )
        self.page_ref.snack_bar.open = True
        self.page_ref.update()
        
        try:
            success = self.calendar_service.authenticate()
            if success:
                self.page_ref.snack_bar = ft.SnackBar(
                    content=ft.Text("¡Sesión de Google Calendar vinculada con éxito!"),
                    bgcolor=SUCCESS,
                    duration=4000
                )
                self.page_ref.snack_bar.open = True
        except Exception as ex:
            self.page_ref.snack_bar = ft.SnackBar(
                content=ft.Text(f"Error de vinculación: {str(ex)}"),
                bgcolor=ERROR,
                duration=5000
            )
            self.page_ref.snack_bar.open = True
            
        self.content = self._build_content()
        self.page_ref.update()

    def _logout_google(self, e):
        """Desvincula la sesión de Google Calendar."""
        self.calendar_service.logout()
        self.page_ref.snack_bar = ft.SnackBar(
            content=ft.Text("Sesión de Google Calendar desvinculada."),
            bgcolor=SECONDARY,
            duration=3000
        )
        self.page_ref.snack_bar.open = True
        
        self.content = self._build_content()
        self.page_ref.update()
