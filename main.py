import flet as ft
from services.tmdb import TMDBService
from services.google_calendar import GoogleCalendarService
from ui.main_view import MainView

def main(page: ft.Page):
    # --- Configuración Estética de Flet Page ---
    page.title = "Cine Tracker"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#080B11" # Evita parpadeos blancos durante la carga
    
    # Importante: Quitamos el padding por defecto para que nuestro contenedor con gradiente
    # ocupe todo el espacio de la ventana de forma inmersiva y elegante.
    page.padding = 0
    
    # --- Configuración de Ventana de Escritorio ---
    page.window_width = 1150
    page.window_height = 850
    page.window_min_width = 450
    page.window_min_height = 550
    
    # --- Inicialización de Servicios desacoplados (SOLID) ---
    tmdb_service = TMDBService()
    calendar_service = GoogleCalendarService()

    # --- Renderizado de la Vista Principal ---
    app_layout = MainView(
        tmdb_service=tmdb_service,
        calendar_service=calendar_service,
        page=page
    )
    
    page.add(app_layout)
    page.update()

if __name__ == "__main__":
    import os
    port = int(os.getenv("FLET_PORT", 8550))
    print("\n" + "=" * 60)
    print("🚀 ¡CINE TRACKER LEVANTADO CON ÉXITO EN MODO WEB!")
    print(f"🔗 Hacé clic o ingresá acá desde Windows: http://localhost:{port}")
    print("=" * 60 + "\n")
    ft.app(target=main, view=ft.AppView.WEB_BROWSER, port=port)
