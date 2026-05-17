import flet as ft
from ui.colors import PRIMARY, SECONDARY, TEXT_MUTED

class MovieLoader(ft.Container):
    def __init__(self):
        super().__init__()
        self.content = ft.Column(
            controls=[
                ft.ProgressRing(
                    width=40,
                    height=40,
                    stroke_width=4,
                    color=PRIMARY
                ),
                ft.Text(
                    "Buscando películas en cartelera...",
                    size=14,
                    color=TEXT_MUTED,
                    weight=ft.FontWeight.W_500
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER
        )
        self.alignment = ft.alignment.Alignment(0, 0)
        self.padding = 40
        self.expand = True
