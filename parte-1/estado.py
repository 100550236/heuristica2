class Estado():
    """Representa un estado (aeropuerto) en el espacio de búsqueda por distancia."""

    def __init__(self, aeropuerto: str, g: float, h: float, padre=None):
        self.aeropuerto = aeropuerto  # Código IATA del aeropuerto actual
        self.g = g                    # Distancia acumulada desde el origen (km)
        self.h = h                    # Estimación heurística hasta el destino (0.0 en fuerza bruta)
        self.f = self.g + self.h      # Coste total estimado f(n) = g(n) + h(n)
        self.padre = padre            # Estado anterior para reconstruir la ruta

    def __lt__(self, otro):
        # Ordena la cola de prioridad por menor f; en caso de empate, prioriza menor h
        return (self.f, self.h) < (otro.f, otro.h)

    def reconstruir_camino(self):
        """Recorre los padres hacia atrás y devuelve la lista de aeropuertos desde el origen."""
        camino = []
        actual = self
        while actual is not None:
            camino.append(actual.aeropuerto)
            actual = actual.padre
        return camino[::-1]  # Invierte la lista para ir del origen al destino