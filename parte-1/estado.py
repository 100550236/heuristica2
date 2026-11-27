class Estado():
    def __init__(self, aeropuerto=str, g=int,h=int, f=int, padre=None):
        self.aeropuerto = aeropuerto #Codigo IATA
        self.g = g
        self.h = h
        self.f = self.g * self.h
        self.padre = padre

    def __lt__(self, other):
        return (self.f, self.h) < (otro.f, otro.h)

    def reconstruir_camino(self):
        camino = []
        actual = self
        while actual is not None:
            camino.append(actual.aeropuerto)
            actual = actual.padre
        return camino[::-1]  # Devuelve el camino en orden desde el inicio hasta el objetivo    