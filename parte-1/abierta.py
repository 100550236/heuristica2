from estado import Estado

class Abierta():
    def __init__(self):
        self.heap = []

    def insertar(self, estado):
        self.heap.append(estado)
        self.heap.sort()

    def isEmpty(self):
            return len(self.heap) == 0
    
    def extraer_minimo(self):
        if self.isEmpty():
            return None
        return self.heap.pop(0)
