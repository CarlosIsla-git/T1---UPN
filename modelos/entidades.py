"""Clases Pedido, Persona y Cliente."""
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
