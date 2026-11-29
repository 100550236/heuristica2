from estado import Estado 

class Cerrada():
    def __init__(self):
        self.visitados = set()

    def insertar(self, aeropuerto):
        self.visitados.add(aeropuerto)

    def contiene(self, aeropuerto):
        return aeropuerto in self.visitados

    def tamano(self):
        return len(self.visitados)