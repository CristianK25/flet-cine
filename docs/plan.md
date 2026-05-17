# Plan de Implementación: Cine Tracker Premium en Flet

Este plan define el diseño técnico y la arquitectura para crear una aplicación de seguimiento cinematográfico utilizando **Flet** y **Python**. El objetivo principal es construir una app modular, visualmente impactante y profesional, superando el típico código espagueti de un solo archivo y estableciendo una arquitectura robusta de capas (UI vs. Servicios).

## Arquitectura Propuesta

Para cumplir con principios **SOLID** y asegurar mantenibilidad y testeabilidad, la aplicación se estructurará de la siguiente manera:

```
cine-app/
├── assets/
│   └── icon.png                 # Icono premium generado para la aplicación
├── services/
│   ├── __init__.py
│   ├── tmdb.py                  # Cliente para TMDB API (con fallback de datos mock)
│   └── google_calendar.py       # Integración con Google Calendar OAuth2
├── ui/
│   ├── __init__.py
│   ├── colors.py                # Paleta de colores e HSL tokens (Tema Oscuro Neón)
│   ├── components/
│   │   ├── __init__.py
│   │   ├── movie_card.py        # Tarjetas de películas premium con micro-interacciones
│   │   ├── settings_dialog.py   # Panel interactivo para API keys y credenciales
│   │   └── loader.py            # Animación de carga y shimmers
│   └── main_view.py             # Layout y flujo de la vista principal
├── main.py                      # Punto de entrada de Flet, inicialización de la app
├── requirements.txt             # Dependencias del proyecto
└── .gitignore                   # Exclusiones de Git (seguridad para credenciales)
```

---

## User Review Required

> [!IMPORTANT]
> **Integración con Google Calendar:**
> Para realizar la autenticación real de Google Calendar en una aplicación de escritorio, se requiere un archivo `credentials.json` provisto por Google Cloud Console (OAuth 2.0 Desktop Application).
>
> - **Nuestra Solución:** Desarrollaremos un sistema que detecta automáticamente si las credenciales de Google están configuradas. Si no lo están, el botón "Añadir a Calendar" simulará la acción de manera elegante e indicará al usuario cómo subir su archivo mediante un panel de configuración interactivo dentro de la app.

> [!TIP]
> **TMDB API Key Fallback:**
> Para que no tengas que crear o pegar de inmediato tu API Key de TMDB, el servicio detectará si `TMDB_API_KEY` está vacía o es la de prueba y cargará un listado estético de películas altamente detalladas, permitiendo testear la búsqueda y navegación al instante.

---

## Open Questions

> [!IMPORTANT]
> **Pregunta para el usuario:** ¿Preferís que preparemos de entrada un entorno virtual de Python (`.venv`) y las dependencias de forma automatizada mediante un comando, o preferís hacer vos ese setup inicial en tu terminal para tener el control de tu entorno?

---

## Proposed Changes

### 1. Configuración del Proyecto

#### [NEW] [requirements.txt](file:///home/cristian/personal/proyectos/flet-cine/requirements.txt)

Establece las dependencias necesarias de Flet, requests y las librerías oficiales de Google API.

- Dependencias: `flet`, `requests`, `google-api-python-client`, `google-auth-oauthlib`, `google-auth-httplib2`

#### [NEW] [.gitignore](file:///home/cristian/personal/proyectos/flet-cine/.gitignore)

Evita que se suban entornos virtuales, caché de Python y, lo más importante, las credenciales OAuth (`credentials.json`, `token.json`) y variables locales a repositorios públicos.

---

### 2. Capa de Servicios (Business Logic)

#### [NEW] [tmdb.py](file:///home/cristian/personal/proyectos/flet-cine/services/tmdb.py)

- Consumo del endpoint `/movie/upcoming` de la API de TMDB.
- Formateo de fechas, búsquedas y armado de URLs de posters.
- Modo Fallback incorporado con una lista de 4-5 películas de estreno simuladas (con sinopsis, posters reales libres y trailers funcionales).

#### [NEW] [google_calendar.py](file:///home/cristian/personal/proyectos/flet-cine/services/google_calendar.py)

- Manejo del flujo OAuth2 nativo de Google utilizando `InstalledAppFlow`.
- Persistencia del token local en `token.json` para evitar que el usuario tenga que loguearse en cada inicio de la app.
- Creación de eventos especificando título de la película, fecha de estreno e información adicional.

---

### 3. Capa de Interfaz de Usuario (UI & UX)

#### [NEW] [colors.py](file:///home/cristian/personal/proyectos/flet-cine/ui/colors.py)

Definición de tokens de diseño premium:

- Fondo: Deep space dark blue (gris azulado ultra-oscuro `#0B0F19`)
- Primario: Electric Violet `#8B5CF6`
- Secundario: Bright Neon Indigo `#6366F1`
- Acentos y feedback: Emerald `#10B981` y Rose `#F43F5E`
- Superficies: Semi-transparentes con efecto de vidrio (glassmorphism)

#### [NEW] [movie_card.py](file:///home/cristian/personal/proyectos/flet-cine/ui/components/movie_card.py)

Diseño de una tarjeta premium para cada película:

- Muestra el poster de la película con bordes redondeados y sombra suave.
- Título destacado con tipografía moderna.
- Badge estético con la fecha de estreno.
- Botones de acción minimalistas y responsivos:
  - **YouTube:** Abre el trailer oficial.
  - **Calendar:** Añade a Google Calendar con animación de feedback ("Agregado" en verde con icono de check).

#### [NEW] [settings_dialog.py](file:///home/cristian/personal/proyectos/flet-cine/ui/components/settings_dialog.py)

Diálogo premium tipo modal que permite:

- Ver el estado de la conexión a las APIs.
- Guardar la API Key de TMDB.
- Instrucciones visuales sobre cómo obtener e importar el `credentials.json` de Google Calendar.

#### [NEW] [main_view.py](file:///home/cristian/personal/proyectos/flet-cine/ui/main_view.py)

- Layout principal responsive.
- Cabecera premium con gradiente y botón de configuración.
- Campo de filtro con autocompletado/búsqueda instantánea.
- Grid de tarjetas de películas adaptativo al tamaño de la pantalla.

#### [NEW] [main.py](file:///home/cristian/personal/proyectos/flet-cine/main.py)

- Punto de entrada de la app Flet.
- Inicialización de servicios y estados globales.
- Configuración del tema base (Dark) y renderizado de la `main_view`.

---

## Plan de Verificación

### Verificación Manual

1. **Ejecución local:** Iniciar la app con `flet run main.py`.
2. **Prueba de Fallbacks (Offline/No Keys):**
   - Verificar que al abrir la app se visualicen las películas mockeadas con posters y trailers.
   - Probar el botón "Añadir a Calendar" en modo simulación para verificar que el feedback visual (animación) sea excelente.
3. **Prueba de Configuración:**
   - Abrir el panel de ajustes y validar el guardado de claves.
4. **Verificación Estética:**
   - Redimensionar la ventana para garantizar la adaptabilidad de la UI.
   - Observar los efectos visuales, bordes redondeados, sombras y paleta de colores.
