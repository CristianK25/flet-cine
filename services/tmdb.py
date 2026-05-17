import os
import requests
import json

class TMDBService:
    def __init__(self, key_filepath="tmdb_key.txt"):
        self.key_filepath = key_filepath
        self.api_key = self._load_api_key()
        self.base_url = "https://api.themoviedb.org/3"
        
        # Datos Mock estéticos premium (Fallback Offline o sin API Key)
        self.mock_movies = [
            {
                "id": 101,
                "title": "Avatar: Fire and Ash",
                "overview": "La tercera entrega de la saga épica de Pandora. James Cameron nos sumerge en un viaje más oscuro y conflictivo, presentando a la 'Gente de la Ceniza', una tribu de Na'vi que revela el lado más hostil y destructivo de su cultura en un mundo en constante cambio.",
                "release_date": "2026-12-18",
                "poster_path": "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600&auto=format&fit=crop&q=80",
                "backdrop_path": "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=1200&auto=format&fit=crop&q=80",
                "studio": "20th Century Studios",
                "rating": 9.2,
                "trailer_url": "https://www.youtube.com/watch?v=zD_G8Pcr0Y0"
            },
            {
                "id": 102,
                "title": "Avengers: Doomsday",
                "overview": "Robert Downey Jr. regresa triunfal al Universo Cinematográfico de Marvel, esta vez asumiendo el manto del icónico y temible villano Víctor von Doom (Doctor Doom). Los héroes más poderosos de la Tierra deberán unirse ante una amenaza multiversal sin precedentes.",
                "release_date": "2026-05-01",
                "poster_path": "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600&auto=format&fit=crop&q=80",
                "backdrop_path": "https://images.unsplash.com/photo-1478760329108-5c3ed9d495a0?w=1200&auto=format&fit=crop&q=80",
                "studio": "Marvel Studios",
                "rating": 9.5,
                "trailer_url": "https://www.youtube.com/watch?v=hA6hldpSTF8"
            },
            {
                "id": 103,
                "title": "The Batman: Part II",
                "overview": "Robert Pattinson regresa como el Caballero Oscuro en la secuela del aclamado thriller noir dirigido por Matt Reeves. Bruce Wayne se adentra aún más en las profundidades de la corrupción de Gotham City, enfrentando nuevos villanos y sus propios demonios psicológicos.",
                "release_date": "2026-10-02",
                "poster_path": "https://images.unsplash.com/photo-1509281373149-e957c6296406?w=600&auto=format&fit=crop&q=80",
                "backdrop_path": "https://images.unsplash.com/photo-1515621061946-eff1c2a352bd?w=1200&auto=format&fit=crop&q=80",
                "studio": "Warner Bros. Pictures",
                "rating": 8.9,
                "trailer_url": "https://www.youtube.com/watch?v=mqqft2x_Aa4"
            },
            {
                "id": 104,
                "title": "Superman: Legacy",
                "overview": "Una nueva visión del Hombre de Acero dirigida por James Gunn. La película explora los inicios de Clark Kent en Metrópolis, buscando conciliar su herencia kryptoniana con su crianza humana como un símbolo de verdad, justicia y un mañana mejor en un mundo cínico.",
                "release_date": "2025-07-11",
                "poster_path": "https://images.unsplash.com/photo-1568832359672-e36cf5d74f54?w=600&auto=format&fit=crop&q=80",
                "backdrop_path": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=1200&auto=format&fit=crop&q=80",
                "studio": "DC Studios",
                "rating": 8.7,
                "trailer_url": "https://www.youtube.com/watch?v=q6gP91h-e5w"
            },
            {
                "id": 105,
                "title": "Dune: Messiah",
                "overview": "Denis Villeneuve concluye su monumental trilogía adaptando la segunda novela de Frank Herbert. Paul Atreides, ahora Emperador del universo conocido, enfrenta las devastadoras consecuencias de su ascenso al poder y la terrible y sangrienta yihad que se libra en su nombre.",
                "release_date": "2026-12-20",
                "poster_path": "https://images.unsplash.com/photo-1534447677768-be436bb09401?w=600&auto=format&fit=crop&q=80",
                "backdrop_path": "https://images.unsplash.com/photo-1506703719100-a0f3a48c0f86?w=1200&auto=format&fit=crop&q=80",
                "studio": "Legendary Pictures",
                "rating": 9.4,
                "trailer_url": "https://www.youtube.com/watch?v=U2Qp5pL3s14"
            }
        ]

    def _load_api_key(self):
        """Intenta cargar la API key desde un archivo local o variable de entorno."""
        if os.path.exists(self.key_filepath):
            try:
                with open(self.key_filepath, "r") as f:
                    key = f.read().strip()
                    if key and key != "TU_API_KEY_AQUI":
                        return key
            except Exception:
                pass
        return os.environ.get("TMDB_API_KEY", "")

    def save_api_key(self, key):
        """Guarda la API key en el archivo de texto local."""
        self.api_key = key.strip()
        try:
            with open(self.key_filepath, "w") as f:
                f.write(self.api_key)
            return True
        except Exception as e:
            print(f"Error al guardar la API Key: {e}")
            return False

    def is_configured(self):
        """Retorna True si hay una API Key configurada."""
        return bool(self.api_key)

    def get_upcoming_movies(self, query=None):
        """Obtiene las próximas películas. Si no hay API Key o falla, retorna datos Mock."""
        movies_list = []
        
        if self.is_configured():
            try:
                url = f"{self.base_url}/movie/upcoming?api_key={self.api_key}&language=es-ES&region=ES"
                response = requests.get(url, timeout=5)
                
                if response.status_code == 200:
                    data = response.json()
                    results = data.get("results", [])
                    
                    for item in results:
                        poster_path = item.get("poster_path")
                        full_poster_url = (
                            f"https://image.tmdb.org/t/p/w500{poster_path}"
                            if poster_path
                            else "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600"
                        )
                        backdrop_path = item.get("backdrop_path")
                        full_backdrop_url = (
                            f"https://image.tmdb.org/t/p/w1280{backdrop_path}"
                            if backdrop_path
                            else "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=1200"
                        )
                        
                        # Buscamos un trailer en YouTube para esta película
                        trailer_url = self._fetch_youtube_trailer(item.get("id"))
                        
                        # Armamos la estructura de película consistente
                        movies_list.append({
                            "id": item.get("id"),
                            "title": item.get("title"),
                            "overview": item.get("overview") or "Sin sinopsis disponible.",
                            "release_date": item.get("release_date") or "Fecha desconocida",
                            "poster_path": full_poster_url,
                            "backdrop_path": full_backdrop_url,
                            "studio": "Estudio de Producción", # TMDB requiere otra llamada para esto, usamos genérico
                            "rating": round(item.get("vote_average", 0.0), 1),
                            "trailer_url": trailer_url
                        })
                else:
                    print(f"Error de TMDB API (Código {response.status_code}). Usando Fallback.")
                    movies_list = self.mock_movies
            except Exception as e:
                print(f"Excepción al consumir TMDB API: {e}. Usando Fallback.")
                movies_list = self.mock_movies
        else:
            movies_list = self.mock_movies
            
        # Filtrado del lado del cliente por título o estudio si se provee una query
        if query:
            q = query.lower().strip()
            movies_list = [
                m for m in movies_list
                if q in m["title"].lower() or q in m["studio"].lower() or q in m["overview"].lower()
            ]
            
        return movies_list

    def _fetch_youtube_trailer(self, movie_id):
        """Intenta obtener el video de trailer de YouTube de una película desde la API."""
        if not self.api_key:
            return "https://www.youtube.com"
            
        try:
            url = f"{self.base_url}/movie/{movie_id}/videos?api_key={self.api_key}&language=es-ES"
            response = requests.get(url, timeout=3)
            
            if response.status_code == 200:
                videos = response.json().get("results", [])
                
                # Buscamos primero trailers oficiales
                trailers = [v for v in videos if v.get("type") == "Trailer" and v.get("site") == "YouTube"]
                if not trailers:
                    trailers = [v for v in videos if v.get("site") == "YouTube"]
                    
                if trailers:
                    key = trailers[0].get("key")
                    return f"https://www.youtube.com/watch?v={key}"
        except Exception:
            pass
            
        return "https://www.youtube.com"
