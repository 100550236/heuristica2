import heapq

class Abierta:
    """Lista abierta implementada como cola de prioridad (min-heap) ordenada por coste."""

    def __init__(self):
        self.heap = []

    def insertar(self, estado):
        """Añade un estado manteniendo el orden del montículo."""
        heapq.heappush(self.heap, estado)

    def isEmpty(self):
        """Devuelve True si no quedan estados por explorar."""
        return len(self.heap) == 0

    def extraer_minimo(self):
        """Extrae y devuelve el estado con menor coste (según Estado.__lt__)."""
        if self.isEmpty():
            return None
        return heapq.heappop(self.heap)

    def tamano(self):
        """Devuelve el número de estados actualmente en la lista abierta."""
        return len(self.heap)
