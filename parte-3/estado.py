class Vuelo:
    """Representa un vuelo diario programado entre dos aeropuertos."""

    def __init__(self,origen: str, destino: str, callsign: str, salida_seg: int, duracion_seg: int, hora_salida: str, hora_llegada: str,):
        self.origen = origen
        self.destino = destino
        self.callsign = callsign
        self.salida_seg = salida_seg       
        self.duracion_seg = duracion_seg    
        self.hora_salida = hora_salida      
        self.hora_llegada = hora_llegada    


class Estado:
    """Representa un estado en el espacio de búsqueda de la Parte 3."""

    def __init__(self,aeropuerto: str, g: int,tiempo_actual: int, padre=None, vuelo: Vuelo = None, num_vuelos: int = 0,):
        self.aeropuerto = aeropuerto       
        self.g = g                          
        self.tiempo_actual = tiempo_actual  
        self.padre = padre                  
        self.vuelo = vuelo                  
        self.num_vuelos = num_vuelos        

    def __lt__(self, otro):
        # Prioriza menor tiempo total g; en caso de empate exacto, menos escalas
        return (self.g, self.num_vuelos, self.aeropuerto) < (
            otro.g,
            otro.num_vuelos,
            otro.aeropuerto,
        )

    def reconstruir_camino(self):
        """Devuelve la lista ordenada de objetos Vuelo desde el origen hasta este estado."""
        vuelos = []
        actual = self
        while actual.vuelo is not None:
            vuelos.append(actual.vuelo)
            actual = actual.padre
        return vuelos[::-1]