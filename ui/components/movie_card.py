import flet as ft
from ui.colors import (
    SURFACE_COLOR, SURFACE_HOVER, PRIMARY, SECONDARY, ACCENT, SUCCESS,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED, BORDER_RADIUS_LG, SHADOW_CARD
)

class MovieCard(ft.Container):
    def __init__(self, movie, calendar_service, page: ft.Page):
        super().__init__()
        self.movie = movie
        self.calendar_service = calendar_service
        self.page_ref = page
        
        # Estado del botón del calendario
        self.calendar_added = False
        
        # Configuración básica del contenedor
        self.bgcolor = SURFACE_COLOR
        self.border_radius = BORDER_RADIUS_LG
        self.padding = 12
        self.shadow = SHADOW_CARD
        self.clip_behavior = ft.ClipBehavior.ANTI_ALIAS
        
        # Animación de escala para el efecto de hover
        self.scale = 1.0
        self.animate_scale = ft.Animation(250, ft.AnimationCurve.EASE_OUT)
        self.on_hover = self._handle_hover
        
        # Construimos el componente
        self._build_card()

    def _handle_hover(self, e):
        """Aumenta ligeramente el tamaño de la tarjeta y cambia su fondo en hover."""
        self.scale = 1.03 if e.data == "true" else 1.0
        self.bgcolor = SURFACE_HOVER if e.data == "true" else SURFACE_COLOR
        self.update()

    def _build_card(self):
        # 1. Poster de la película con carga asíncrona
        poster = ft.Container(
            content=ft.Image(
                src=self.movie["poster_path"],
                fit=ft.BoxFit.COVER,
                border_radius=8,
                error_content=ft.Icon(ft.Icons.MOVIE, size=50, color=TEXT_MUTED)
            ),
            height=260,
            border_radius=8,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS
        )

        # 2. Badge de Calificación (Estrella flotante sobre el poster)
        rating_badge = ft.Container(
            content=ft.Row([
                ft.Icon(ft.Icons.STAR, color="#FBBF24", size=14),
                ft.Text(f"{self.movie['rating']}", color="#FBBF24", size=12, weight=ft.FontWeight.BOLD)
            ], spacing=2, alignment=ft.MainAxisAlignment.CENTER),
            bgcolor=ft.Colors.with_opacity(0.85, "#0D1322"),
            border_radius=12,
            padding=ft.Padding(left=10, top=6, right=10, bottom=6),
            top=10,
            right=10
        )

        # Usamos un Stack para poner el badge sobre el poster
        poster_stack = ft.Stack([
            poster,
            rating_badge
        ])

        # 3. Detalles de Texto
        title_text = ft.Text(
            self.movie["title"],
            size=18,
            color=TEXT_PRIMARY,
            weight=ft.FontWeight.BOLD,
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS
        )

        # Badge del estudio o distribuidor
        studio_text = ft.Text(
            self.movie["studio"],
            size=12,
            color=ACCENT,
            weight=ft.FontWeight.W_500
        )

        # Fecha de Estreno con icono
        date_row = ft.Row([
            ft.Icon(ft.Icons.CALENDAR_TODAY_OUTLINED, color=TEXT_SECONDARY, size=14),
            ft.Text(
                f"Estreno: {self.movie['release_date']}",
                size=12,
                color=TEXT_SECONDARY,
                weight=ft.FontWeight.W_500
            )
        ], spacing=6)

        # Sinopsis (corta, de máximo 3 líneas)
        overview_text = ft.Text(
            self.movie["overview"],
            size=12,
            color=TEXT_MUTED,
            max_lines=3,
            overflow=ft.TextOverflow.ELLIPSIS
        )

        # 4. Botones de acción
        self.btn_trailer = ft.IconButton(
            icon=ft.Icons.PLAY_CIRCLE_FILL,
            icon_color="#FF0000",
            icon_size=32,
            tooltip="Ver Trailer en YouTube",
            on_click=lambda _: self.page_ref.launch_url(self.movie["trailer_url"])
        )

        self.btn_calendar = ft.Container(
            content=ft.ElevatedButton(
                content=ft.Row([
                    ft.Icon(ft.Icons.CALENDAR_MONTH, size=16),
                    ft.Text("Añadir", size=13, weight=ft.FontWeight.BOLD)
                ], spacing=6, alignment=ft.MainAxisAlignment.CENTER),
                style=ft.ButtonStyle(
                    color=TEXT_PRIMARY,
                    bgcolor=ft.Colors.with_opacity(0.1, TEXT_PRIMARY),
                    shape=ft.RoundedRectangleBorder(radius=8),
                    padding=ft.Padding(left=14, top=8, right=14, bottom=8)
                ),
                on_click=self._handle_add_to_calendar
            )
        )

        actions_row = ft.Row([
            self.btn_trailer,
            ft.Container(expand=True), # Empujador
            self.btn_calendar
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

        # Unimos todo en una estructura vertical
        self.content = ft.Column(
            controls=[
                poster_stack,
                ft.Container(height=4),
                studio_text,
                title_text,
                date_row,
                ft.Container(height=2),
                overview_text,
                ft.Container(height=6),
                ft.Divider(color=ft.Colors.with_opacity(0.1, TEXT_MUTED), height=1),
                ft.Container(height=2),
                actions_row
            ],
            spacing=6
        )

    def _handle_add_to_calendar(self, e):
        """Procesa el añadido a Google Calendar con animación y feedback visual."""
        if self.calendar_added:
            return
            
        # 1. Cambiar el botón a estado "Cargando"
        self.btn_calendar.content = ft.ProgressRing(
            width=20,
            height=20,
            stroke_width=3,
            color=PRIMARY
        )
        self.update()

        try:
            # 2. Ejecutar la acción en el servicio (asíncrono/sincrono de Flet)
            res = self.calendar_service.add_movie_event(
                title=self.movie["title"],
                release_date=self.movie["release_date"],
                overview=self.movie["overview"]
            )

            # 3. Evaluar el resultado y dar feedback
            status = res.get("status")
            msg = res.get("message", "")
            link = res.get("event_link", "https://calendar.google.com")

            if status in ["success", "simulated"]:
                self.calendar_added = True
                
                # Botón verde con icono de check
                self.btn_calendar.content = ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.Icons.CHECK_CIRCLE, color=TEXT_PRIMARY, size=16),
                        ft.Text(
                            "¡Simulado!" if status == "simulated" else "¡Agregado!", 
                            size=13, 
                            color=TEXT_PRIMARY, 
                            weight=ft.FontWeight.BOLD
                        )
                    ], spacing=6, alignment=ft.MainAxisAlignment.CENTER),
                    bgcolor=SUCCESS,
                    border_radius=8,
                    padding=ft.Padding(left=14, top=8, right=14, bottom=8),
                    on_click=lambda _: self.page_ref.launch_url(link) if link else None,
                    tooltip="Abrir evento en Google Calendar"
                )
                
                # Barra de notificación Snackbar en la página
                self.page_ref.snack_bar = ft.SnackBar(
                    content=ft.Row([
                        ft.Icon(ft.Icons.INFO_OUTLINE, color=TEXT_PRIMARY),
                        ft.Text(msg, color=TEXT_PRIMARY, weight=ft.FontWeight.W_500, expand=True)
                    ], spacing=10),
                    bgcolor=SUCCESS if status == "success" else SECONDARY,
                    action="Ver Evento" if link else None,
                    on_action=lambda _: self.page_ref.launch_url(link) if link else None,
                    duration=4000
                )
                self.page_ref.snack_bar.open = True
                
            else:
                # En caso de error, restablecer el botón
                self.page_ref.snack_bar = ft.SnackBar(
                    content=ft.Text(f"⚠️ {msg}", color=TEXT_PRIMARY),
                    bgcolor=ERROR,
                    duration=4000
                )
                self.page_ref.snack_bar.open = True
                
                # Reconstruir botón normal
                self._build_card()
                
        except Exception as ex:
            # Notificación de error
            self.page_ref.snack_bar = ft.SnackBar(
                content=ft.Text(f"Error al agendar estreno: {str(ex)}"),
                bgcolor=ERROR,
                duration=4000
            )
            self.page_ref.snack_bar.open = True
            
        self.page_ref.update()
        self.update()
