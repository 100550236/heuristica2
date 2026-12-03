class Vuelo:
    """Representa un vuelo diario programado entre dos aeropuertos."""

    def __init__(
        self,
        origen: str,
        destino: str,
        callsign: str,
        salida_seg: int,
        duracion_seg: int,
        hora_salida: str,
        hora_llegada: str,
    ):
        self.origen = origen              # Código IATA del aeropuerto de salida
        self.destino = destino            # Código IATA del aeropuerto de llegada
        self.callsign = callsign          # Identificador del vuelo
        self.salida_seg = salida_seg      # Hora de salida en segundos desde las 00:00 UTC
        self.duracion_seg = duracion_seg  # Duración total del vuelo en segundos
        self.hora_salida = hora_salida    # Hora de salida en formato HH:MM (para la salida)
        self.hora_llegada = hora_llegada  # Hora de llegada en formato HH:MM (para la salida)


class Estado:
    """Representa un estado en el espacio de búsqueda de la Parte 3."""

    def __init__(
        self,
        aeropuerto: str,
        g: int,
        tiempo_actual: int,
        padre=None,
        vuelo: Vuelo = None,
        num_vuelos: int = 0,
    ):
        self.aeropuerto = aeropuerto      # Código IATA del aeropuerto actual
        self.g = g                        # Tiempo total transcurrido desde el inicio (en segundos)
        self.tiempo_actual = tiempo_actual  # Instante absoluto de llegada (segundos desde 00:00 día 0)
        self.padre = padre                # Estado anterior para reconstruir la ruta
        self.vuelo = vuelo                # Vuelo utilizado para llegar a este estado
        self.num_vuelos = num_vuelos      # Número de vuelos acumulados hasta aquí

    def __lt__(self, otro):
        """Ordena la cola de prioridad por menor tiempo total g; si empatan, prioriza menos vuelos."""
        return (self.g, self.num_vuelos, self.aeropuerto) < (
            otro.g,
            otro.num_vuelos,
            otro.aeropuerto,
        )

    def reconstruir_camino(self):
        """Recorre los padres hacia atrás y devuelve la lista ordenada de vuelos desde el origen."""
        vuelos = []
        actual = self
        while actual.vuelo is not None:
            vuelos.append(actual.vuelo)
            actual = actual.padre
        # Invertimos la lista para que vaya del primer vuelo al último
        return vuelos[::-1]