import heapq
from estado import Estado


class Abierta:
    def __init__(self):
        self.heap = []

    def insertar(self, estado):
        heapq.heappush(self.heap, estado)

    def isEmpty(self):
        return len(self.heap) == 0

    def extraer_minimo(self):
        if self.isEmpty():
            return None
        return heapq.heappop(self.heap)

    def tamano(self):
        return len(self.heap)