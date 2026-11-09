"""Constantes y grafo del caso académico."""
# --- Colores UPN ---
COLOR_AMARILLO = "#FFB900"
COLOR_NEGRO = "#000000"
COLOR_BLANCO = "#FFFFFF"
COLOR_FONDO = "#FFFBEB"
COLOR_CREMA = "#FFF3C4"
BILLETES = [200, 100, 50, 20, 10]
CIUDADES = ["", "Lima", "Arequipa", "Cusco", "Trujillo", "Piura", "Chiclayo"]
PRIORIDADES = ["", "Alta", "Media", "Baja"]

# --- Grafo P5: ciudades y distancias en km ---
GRAFO = {
    "Lima": {"Trujillo": 560, "Chiclayo": 770, "Arequipa": 1000, "Cusco": 1100},
    "Trujillo": {"Lima": 560, "Chiclayo": 210, "Piura": 430, "Cusco": 1200},
    "Chiclayo": {"Trujillo": 210, "Piura": 200, "Lima": 770},
    "Piura": {"Chiclayo": 200, "Trujillo": 430},
    "Arequipa": {"Lima": 1000, "Cusco": 330},
    "Cusco": {"Arequipa": 330, "Trujillo": 1200, "Lima": 1100}
}
COORDS = {"Lima": (200, 350), "Trujillo": (200, 200), "Chiclayo": (150, 120),
          "Piura": (100, 50), "Arequipa": (400, 450), "Cusco": (380, 320)}

