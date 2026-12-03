#!/usr/bin/env python3
import csv
import sys
from datetime import datetime

from abierta import Abierta
from cerrada import Cerrada
from estado import Estado, Vuelo

# Número total de segundos en un día (24 * 3600), usado para el horario cíclico diario
SEGUNDOS_DIA = 86400


def cargar_grafo(ruta_vertices="vertices.csv", ruta_edges="edges.csv"):
    """Carga los aeropuertos y los vuelos diarios en un multigrafo dirigido."""
    grafo = {}

    # Cargamos todos los aeropuertos válidos como claves del diccionario
    with open(ruta_vertices, "r", encoding="utf-8") as csvfile:
        for fila in csv.DictReader(csvfile):
            iata = fila["acronym"].strip()
            grafo[iata] = []

    # Cargamos los vuelos diarios como lista de aristas salientes por aeropuerto
    with open(ruta_edges, "r", encoding="utf-8") as csvfile:
        for fila in csv.DictReader(csvfile):
            ori = fila["origin"].strip()
            dest = fila["destination"].strip()

            # Ignoramos autobucles y vuelos con aeropuertos no registrados
            if ori == dest or ori not in grafo or dest not in grafo:
                continue

            # Convertimos las fechas de salida y llegada de texto a objetos datetime
            dep_dt = datetime.fromisoformat(fila["departure_time_utc"].replace("Z", "+00:00"))
            arr_dt = datetime.fromisoformat(fila["arrival_time_utc"].replace("Z", "+00:00"))

            # Hora de salida en segundos desde las 00:00 UTC y duración real del vuelo
            salida_seg = dep_dt.hour * 3600 + dep_dt.minute * 60 + dep_dt.second
            duracion_seg = int((arr_dt - dep_dt).total_seconds())

            # Descartamos registros con duración inválida
            if duracion_seg <= 0:
                continue

            vuelo = Vuelo(
                origen=ori,
                destino=dest,
                callsign=fila["callsign"].strip(),
                salida_seg=salida_seg,
                duracion_seg=duracion_seg,
                hora_salida=dep_dt.strftime("%H:%M"),
                hora_llegada=arr_dt.strftime("%H:%M"),
            )
            grafo[ori].append(vuelo)

    return grafo


def leer_entrada(ruta_entrada):
    """Lee y valida el fichero de entrada: origen, destino, hora de inicio (HH:MM) y holgura (min)."""
    with open(ruta_entrada, "r", encoding="utf-8") as f:
        lineas = [linea.strip() for linea in f if linea.strip()]

    if len(lineas) < 4:
        raise ValueError("El fichero de entrada debe contener 4 líneas válidas.")

    origen = lineas[0].upper()
    destino = lineas[1].upper()

    # Validamos el formato HH:MM de la hora de inicio
    partes_hora = lineas[2].split(":")
    if len(partes_hora) != 2:
        raise ValueError("La hora de inicio debe tener formato HH:MM.")

    horas, minutos = int(partes_hora[0]), int(partes_hora[1])
    if not (0 <= horas <= 23 and 0 <= minutos <= 59):
        raise ValueError("Hora de inicio fuera de rango (00:00 - 23:59).")

    holgura_min = int(lineas[3])
    if holgura_min < 0:
        raise ValueError("El tiempo de holgura no puede ser negativo.")

    # Convertimos hora de inicio y holgura a segundos para trabajar en la misma unidad
    t_inicio_seg = horas * 3600 + minutos * 60
    holgura_seg = holgura_min * 60
    return origen, destino, t_inicio_seg, holgura_seg


def buscar(origen, destino, t_inicio_seg, holgura_seg, grafo):
    """
    Búsqueda de Coste Uniforme (Dijkstra) que minimiza el tiempo total de viaje.
    En caso de empate exacto en tiempo, prioriza la ruta con menor número de vuelos.
    """
    abierta = Abierta()
    cerrada = Cerrada()
    # Registra el mejor coste (g, num_vuelos) encontrado hasta el momento para cada aeropuerto
    mejor_coste = {origen: (0, 0)}

    estado_inicial = Estado(
        aeropuerto=origen,
        g=0,
        tiempo_actual=t_inicio_seg,
        padre=None,
        vuelo=None,
        num_vuelos=0,
    )
    abierta.insertar(estado_inicial)

    while not abierta.isEmpty():
        actual = abierta.extraer_minimo()

        # Al extraer el destino de la cola de prioridad, garantizamos que es la solución óptima
        if actual.aeropuerto == destino:
            return actual.reconstruir_camino(), actual.g

        # Como los horarios se repiten cada 24 h, la primera vez que cerramos un aeropuerto
        # es siempre la llegada más temprana posible; descartamos llegadas posteriores
        if cerrada.contiene(actual.aeropuerto):
            continue

        cerrada.insertar(actual.aeropuerto)

        # La holgura solo se aplica en escalas (cuando ya hemos aterrizado de un vuelo previo)
        if actual.padre is None:
            tiempo_disponible = actual.tiempo_actual
        else:
            tiempo_disponible = actual.tiempo_actual + holgura_seg

        # Expandimos todos los vuelos salientes desde el aeropuerto actual
        for vuelo in grafo[actual.aeropuerto]:
            if cerrada.contiene(vuelo.destino):
                continue

            # Calculamos el tiempo de espera hasta la próxima salida diaria de este vuelo
            espera_seg = (vuelo.salida_seg - tiempo_disponible) % SEGUNDOS_DIA
            tiempo_llegada = tiempo_disponible + espera_seg + vuelo.duracion_seg
            g_nuevo = tiempo_llegada - t_inicio_seg
            coste_nuevo = (g_nuevo, actual.num_vuelos + 1)

            # Poda de estados dominados: evitamos encolar caminos peores o iguales al ya conocido
            if coste_nuevo >= mejor_coste.get(vuelo.destino, (float("inf"), float("inf"))):
                continue

            mejor_coste[vuelo.destino] = coste_nuevo

            nuevo_estado = Estado(
                aeropuerto=vuelo.destino,
                g=g_nuevo,
                tiempo_actual=tiempo_llegada,
                padre=actual,
                vuelo=vuelo,
                num_vuelos=actual.num_vuelos + 1,
            )
            abierta.insertar(nuevo_estado)

    # No existe ninguna ruta factible hasta el destino
    return None, None


def formatear_vuelo(vuelo: Vuelo):
    """Formatea un vuelo según la especificación de salida de la Parte 3."""
    return (
        f"{vuelo.origen} - {vuelo.destino} {vuelo.callsign} "
        f"{vuelo.hora_salida} - {vuelo.hora_llegada}"
    )


def main():
    # Comprobamos que se reciben exactamente fichero de entrada y fichero de salida
    if len(sys.argv) != 3:
        print("Uso: ./sol-3.py <fichero-entrada> <fichero-salida>")
        sys.exit(1)

    entrada = sys.argv[1]
    salida = sys.argv[2]

    grafo = cargar_grafo("vertices.csv", "edges.csv")

    try:
        origen, destino, t_inicio_seg, holgura_seg = leer_entrada(entrada)
    except (OSError, ValueError) as e:
        print(f"Error al leer el fichero de entrada: {e}")
        sys.exit(1)

    if origen not in grafo or destino not in grafo:
        print("Error: El aeropuerto de origen o el de destino no existe.")
        sys.exit(1)

    camino, _ = buscar(origen, destino, t_inicio_seg, holgura_seg, grafo)

    if camino is None:
        print(f"No existe ruta para ir desde {origen} hasta {destino}")
        sys.exit(1)

    lineas = [formatear_vuelo(v) for v in camino]

    # Mostramos la solución óptima por salida estándar
    for linea in lineas:
        print(linea)

    # Escribimos exactamente la misma salida en el fichero indicado
    with open(salida, "w", encoding="utf-8", newline="\n") as f:
        if lineas:
            f.write("\n".join(lineas) + "\n")


if __name__ == "__main__":
    main()