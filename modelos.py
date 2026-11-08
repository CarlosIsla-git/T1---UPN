# modelos.py - CLASES, CONSTANTES Y DATOS FIJOS
# Aqui no hay ventana, solo moldes y datos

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

# --- 15 pedidos iniciales ---
DATOS_INICIALES = [
    ("PED001", "Carlos Torres", "Lima", 2.5, "Alta", 120),
    ("PED002", "Ana Lopez", "Arequipa", 5.0, "Media", 250),
    ("PED003", "Luis Garcia", "Cusco", 1.2, "Baja", 80),
    ("PED004", "Maria Torres", "Trujillo", 3.0, "Alta", 320),
    ("PED005", "Jorge Torres", "Piura", 4.5, "Media", 150),
    ("PED006", "Fernanda Ruiz", "Chiclayo", 2.0, "Alta", 210),
    ("PED007", "Roberto Diaz", "Lima", 6.0, "Baja", 90),
    ("PED008", "Torres Corporation", "Arequipa", 7.2, "Alta", 480),
    ("PED009", "Lucia Mendoza", "Cusco", 1.8, "Media", 175),
    ("PED010", "Carlos Torres Jr", "Lima", 3.3, "Baja", 110),
    ("PED011", "Andrea Torres", "Trujillo", 2.9, "Media", 300),
    ("PED012", "Miguel Torres", "Piura", 5.5, "Alta", 410),
    ("PED013", "Sofia Lopez", "Chiclayo", 1.5, "Alta", 220),
    ("PED014", "Pedro Torres", "Lima", 4.0, "Media", 185),
    ("PED015", "Valeria Torres", "Cusco", 2.2, "Baja", 95),
]

# --- Clase Pedido ---
class Pedido:
    """Molde de un pedido. Se guarda como dict en la BD."""
    def __init__(self, codigo, cliente, ciudad, peso, prioridad, costo):
        self.codigo = codigo
        self.cliente = cliente
        self.ciudad = ciudad
        self.peso = peso
        self.prioridad = prioridad
        self.costo = costo
    def a_dict(self):
        return {"Codigo": self.codigo, "Cliente": self.cliente, "Ciudad": self.ciudad,
                "Peso": self.peso, "Prioridad": self.prioridad, "Costo": self.costo}

# --- POO: Herencia / Encapsulamiento / Polimorfismo ---
class Persona:
    def __init__(self, nombre):
        self.nombre = nombre
    def saludar(self):
        return f"Hola soy {self.nombre}"

class Cliente(Persona):  # HERENCIA: Cliente hereda de Persona
    def __init__(self, nombre, dni):
        super().__init__(nombre)
        self.__dni = dni  # ENCAPSULAMIENTO: __ = privado
    def saludar(self):  # POLIMORFISMO: mismo nombre, otra forma
        return f"Hola soy cliente {self.nombre}"
    def get_dni(self):
        return self.__dni
