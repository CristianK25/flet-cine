import os
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

class GoogleCalendarService:
    def __init__(self, credentials_path="credentials.json", token_path="token.json"):
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.scopes = ['https://www.googleapis.com/auth/calendar.events']
        self.creds = self._load_credentials()

    def _load_credentials(self):
        """Carga credenciales desde el archivo token.json si existe."""
        if os.path.exists(self.token_path):
            try:
                # Cargar credenciales guardadas anteriormente
                with open(self.token_path, 'r') as token_file:
                    token_data = json.load(token_file)
                    return Credentials.from_authorized_user_info(token_data, self.scopes)
            except Exception as e:
                print(f"Error al cargar token guardado: {e}")
        return None

    def is_configured(self):
        """Retorna True si el archivo credentials.json está presente en el workspace."""
        return os.path.exists(self.credentials_path)

    def is_authenticated(self):
        """Retorna True si las credenciales están activas y son válidas."""
        if not self.creds:
            return False
        
        if self.creds.valid:
            return True
            
        if self.creds.expired and self.creds.refresh_token:
            try:
                self.creds.refresh(Request())
                self._save_token()
                return True
            except Exception as e:
                print(f"Error al refrescar token expirado: {e}")
                self.creds = None
                
        return False

    def _save_token(self):
        """Guarda las credenciales del token actual en token.json."""
        if self.creds:
            try:
                with open(self.token_path, 'w') as token_file:
                    token_file.write(self.creds.to_json())
            except Exception as e:
                print(f"Error al guardar token.json: {e}")

    def authenticate(self):
        """Inicia el flujo de autenticación OAuth 2.0. Abre navegador local."""
        if not self.is_configured():
            raise FileNotFoundError("Archivo credentials.json no encontrado en el proyecto.")

        try:
            flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, self.scopes)
            # Abre el navegador web del usuario para el consentimiento de Google
            self.creds = flow.run_local_server(port=0)
            self._save_token()
            return True
        except Exception as e:
            print(f"Error durante la autenticación OAuth2: {e}")
            raise e

    def logout(self):
        """Elimina la sesión local."""
        self.creds = None
        if os.path.exists(self.token_path):
            try:
                os.remove(self.token_path)
            except Exception:
                pass
        return True

    def add_movie_event(self, title, release_date, overview=""):
        """
        Crea un evento de día entero en el calendario de Google.
        Si no hay autenticación, simula una creación exitosa (Modo Simulación).
        """
        if not self.is_authenticated():
            # Modo Simulación para desarrollo offline / sin credenciales
            print(f"[Simulador] Añadiendo evento: '{title}' para la fecha {release_date}")
            return {
                "status": "simulated",
                "message": "¡Simulación exitosa! Se agregaría el evento al calendario real si estuvieras autenticado.",
                "event_link": "https://calendar.google.com"
            }

        try:
            # Construir el cliente de la API de Calendar
            service = build('calendar', 'v3', credentials=self.creds)
            
            # Crear los detalles del evento
            event_body = {
                'summary': f'Estreno: {title} 🎬',
                'description': f'{overview}\n\nAgregado automáticamente por Cine Tracker.',
                'start': {
                    'date': release_date,
                    'timeZone': 'UTC',
                },
                'end': {
                    'date': release_date,
                    'timeZone': 'UTC',
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'popup', 'minutes': 24 * 60}, # Alerta 1 día antes
                        {'method': 'popup', 'minutes': 9 * 60},  # Alerta 9 horas antes
                    ],
                },
            }

            # Insertar evento
            event = service.events().insert(calendarId='primary', body=event_body).execute()
            
            return {
                "status": "success",
                "message": f"Evento creado con éxito para {title}!",
                "event_link": event.get('htmlLink', "https://calendar.google.com")
            }
            
        except Exception as e:
            print(f"Error al crear evento en Google Calendar: {e}")
            return {
                "status": "error",
                "message": f"Error al interactuar con Google Calendar: {str(e)}",
                "event_link": None
            }
