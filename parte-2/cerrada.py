class Cerrada:
    """Lista cerrada implementada con un conjunto (set) para comprobar visitados en O(1)."""

    def __init__(self):
        self.visitados = set()

    def insertar(self, aeropuerto):
        """Marca un aeropuerto como ya expandido."""
        self.visitados.add(aeropuerto)

    def contiene(self, aeropuerto):
        """Devuelve True si el aeropuerto ya fue cerrado anteriormente."""
        return aeropuerto in self.visitados

    def tamano(self):
        """Devuelve el número de aeropuertos cerrados."""
        return len(self.visitados)