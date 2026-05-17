import flet as ft
from ui.colors import (
    BG_GRADIENT, PRIMARY, SECONDARY, ACCENT, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED
)
from ui.components.movie_card import MovieCard
from ui.components.loader import MovieLoader
from ui.components.settings_dialog import SettingsDialog

class MainView(ft.Container):
    def __init__(self, tmdb_service, calendar_service, page: ft.Page):
        super().__init__()
        self.tmdb_service = tmdb_service
        self.calendar_service = calendar_service
        self.page_ref = page

        # Configuración del contenedor principal
        self.gradient = BG_GRADIENT
        self.expand = True
        self.padding = ft.Padding(left=24, top=20, right=24, bottom=20)

        # Controles internos de la vista
        self.input_search = ft.TextField(
            label="Filtrar estrenos por título, estudio o sinopsis...",
            label_style=ft.TextStyle(color=TEXT_MUTED),
            border_color=SECONDARY,
            focused_border_color=PRIMARY,
            text_size=14,
            text_color=TEXT_PRIMARY,
            expand=True,
            on_submit=self._trigger_search,
            prefix_icon=ft.Icons.SEARCH
        )
        
        # Grid responsivo de películas
        self.movies_grid = ft.GridView(
            expand=True,
            max_extent=300, # Ancho máximo para cada tarjeta antes de escalar responsivamente
            spacing=20,
            run_spacing=20,
            child_aspect_ratio=0.58, # Relación de aspecto perfecta para la tarjeta de película
            padding=ft.Padding(left=0, top=10, right=0, bottom=10)
        )
        
        # Contenedor dinámico que aloja el Grid, Cargador o Estado Vacío
        self.content_area = ft.Container(
            content=self.movies_grid,
            expand=True
        )

        # Ensamblamos la UI
        self._assemble_ui()
        
        # Carga inicial de películas
        self.load_movies()

    def _assemble_ui(self):
        # 1. Cabecera (Header) Premium
        header = ft.Row([
            ft.Row([
                ft.Icon(ft.Icons.THEATERS, color=PRIMARY, size=32),
                ft.Text(
                    "CINE TRACKER",
                    size=26,
                    color=TEXT_PRIMARY,
                    weight=ft.FontWeight.BOLD,
                    letter_spacing=1.5
                )
            ], spacing=10),
            ft.IconButton(
                icon=ft.Icons.SETTINGS,
                icon_color=TEXT_SECONDARY,
                icon_size=24,
                tooltip="Configuración de APIs",
                style=ft.ButtonStyle(
                    bgcolor=ft.Colors.with_opacity(0.05, TEXT_SECONDARY),
                    shape=ft.CircleBorder()
                ),
                on_click=self.open_settings
            )
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

        subtitle = ft.Text(
            "Seguí los próximos estrenos de cine y planificá tu agenda con Google Calendar.",
            size=14,
            color=TEXT_SECONDARY,
            weight=ft.FontWeight.W_400
        )

        # 2. Barra de Búsqueda y Filtros
        btn_buscar = ft.IconButton(
            icon=ft.Icons.SEARCH_SHARP,
            icon_color=TEXT_PRIMARY,
            icon_size=24,
            bgcolor=PRIMARY,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=14
            ),
            tooltip="Buscar estrenos",
            on_click=self._trigger_search
        )
        
        search_row = ft.Row([
            self.input_search,
            btn_buscar
        ], spacing=10)

        # Layout general vertical
        self.content = ft.Column(
            controls=[
                header,
                subtitle,
                ft.Container(height=4),
                search_row,
                ft.Divider(color=ft.Colors.with_opacity(0.1, TEXT_MUTED), height=20),
                self.content_area
            ],
            spacing=10
        )

    def load_movies(self, query=None):
        """Muestra el cargador y asíncronamente carga las películas filtradas."""
        # 1. Mostrar cargador
        self.content_area.content = MovieLoader()
        self.page_ref.update()
        
        # 2. Obtener películas del servicio
        movies = self.tmdb_service.get_upcoming_movies(query)
        
        # 3. Validar resultados vacíos
        if not movies:
            self._render_empty_state()
            return
            
        # 4. Renderizar tarjetas de películas
        self.movies_grid.controls.clear()
        for movie in movies:
            card = MovieCard(
                movie=movie,
                calendar_service=self.calendar_service,
                page=self.page_ref
            )
            self.movies_grid.controls.append(card)
            
        # Restablecer el contenido al grid
        self.content_area.content = self.movies_grid
        self.page_ref.update()

    def _render_empty_state(self):
        """Dibuja un layout de estado vacío súper estético en caso de no hallar películas."""
        self.content_area.content = ft.Container(
            content=ft.Column([
                ft.Icon(ft.Icons.SEARCH_OFF, size=64, color=TEXT_MUTED),
                ft.Text(
                    "No encontramos estrenos",
                    size=18,
                    color=TEXT_PRIMARY,
                    weight=ft.FontWeight.BOLD
                ),
                ft.Text(
                    "Probá escribiendo el título de otra película o limpiando la búsqueda.",
                    size=13,
                    color=TEXT_MUTED,
                    text_align=ft.TextAlign.CENTER
                ),
                ft.ElevatedButton(
                    "Ver todos los estrenos",
                    style=ft.ButtonStyle(
                        color=TEXT_PRIMARY,
                        bgcolor=SECONDARY,
                        shape=ft.RoundedRectangleBorder(radius=8)
                    ),
                    on_click=self._clear_search
                )
            ], spacing=12, alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            alignment=ft.alignment.Alignment(0, 0),
            padding=40,
            expand=True
        )
        self.page_ref.update()

    def _trigger_search(self, e):
        """Ejecuta el filtrado basado en el texto del TextField."""
        query = self.input_search.value
        self.load_movies(query)

    def _clear_search(self, e):
        """Limpia el input de búsqueda y recarga el listado completo."""
        self.input_search.value = ""
        self.load_movies()

    def open_settings(self, e):
        """Abre la modal interactiva de ajustes."""
        dialog = SettingsDialog(
            tmdb_service=self.tmdb_service,
            calendar_service=self.calendar_service,
            on_save_callback=self.load_movies,
            page=self.page_ref
        )
        self.page_ref.dialog = dialog
        dialog.open = True
        self.page_ref.update()
