#!/usr/bin/env python3
import csv
import sys
from datetime import datetime

from abierta import Abierta
from cerrada import Cerrada
from estado import Estado, Vuelo

SEGUNDOS_DIA = 86400


def cargar_grafo(ruta_vertices="vertices.csv", ruta_edges="edges.csv"):
    """Carga los aeropuertos y todos los vuelos diarios (multigrafo dirigido)."""
    grafo = {}

    with open(ruta_vertices, "r", encoding="utf-8") as csvfile:
        for fila in csv.DictReader(csvfile):
            iata = fila["acronym"].strip()
            grafo[iata] = []

    with open(ruta_edges, "r", encoding="utf-8") as csvfile:
        for fila in csv.DictReader(csvfile):
            ori = fila["origin"].strip()
            dest = fila["destination"].strip()

            # Ignoramos autobucles y aeropuertos no registrados
            if ori == dest or ori not in grafo or dest not in grafo:
                continue

            dep_dt = datetime.fromisoformat(fila["departure_time_utc"].replace("Z", "+00:00"))
            arr_dt = datetime.fromisoformat(fila["arrival_time_utc"].replace("Z", "+00:00"))

            salida_seg = dep_dt.hour * 3600 + dep_dt.minute * 60 + dep_dt.second
            duracion_seg = int((arr_dt - dep_dt).total_seconds())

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
    """Lee aeropuerto de origen, destino, hora de inicio (HH:MM) y holgura (min)."""
    with open(ruta_entrada, "r", encoding="utf-8") as f:
        lineas = [linea.strip() for linea in f if linea.strip()]

    if len(lineas) < 4:
        raise ValueError("El fichero de entrada debe contener 4 líneas válidas.")

    origen = lineas[0]
    destino = lineas[1]

    partes_hora = lineas[2].split(":")
    if len(partes_hora) != 2:
        raise ValueError("La hora de inicio debe tener formato HH:MM.")

    horas, minutos = int(partes_hora[0]), int(partes_hora[1])
    if not (0 <= horas <= 23 and 0 <= minutos <= 59):
        raise ValueError("Hora de inicio fuera de rango (00:00 - 23:59).")

    holgura_min = int(lineas[3])
    if holgura_min < 0:
        raise ValueError("El tiempo de holgura no puede ser negativo.")

    t_inicio_seg = horas * 3600 + minutos * 60
    holgura_seg = holgura_min * 60
    return origen, destino, t_inicio_seg, holgura_seg


def buscar(origen, destino, t_inicio_seg, holgura_seg, grafo):
    """Búsqueda de Coste Uniforme (fuerza bruta óptima) minimizando el tiempo total."""
    abierta = Abierta()
    cerrada = Cerrada()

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

        if actual.aeropuerto == destino:
            return actual.reconstruir_camino(), actual.g

        if cerrada.contiene(actual.aeropuerto):
            continue

        cerrada.insertar(actual.aeropuerto)

        # La holgura aplica únicamente en conexiones (tras aterrizar de un vuelo previo)
        if actual.padre is None:
            tiempo_disponible = actual.tiempo_actual
        else:
            tiempo_disponible = actual.tiempo_actual + holgura_seg

        for vuelo in grafo[actual.aeropuerto]:
            if cerrada.contiene(vuelo.destino):
                continue

            # Espera hasta la próxima salida diaria de este vuelo (>= tiempo_disponible)
            espera_seg = (vuelo.salida_seg - tiempo_disponible) % SEGUNDOS_DIA
            tiempo_llegada = tiempo_disponible + espera_seg + vuelo.duracion_seg
            g_nuevo = tiempo_llegada - t_inicio_seg

            nuevo_estado = Estado(
                aeropuerto=vuelo.destino,
                g=g_nuevo,
                tiempo_actual=tiempo_llegada,
                padre=actual,
                vuelo=vuelo,
                num_vuelos=actual.num_vuelos + 1,
            )
            abierta.insertar(nuevo_estado)

    return None, None


def formatear_vuelo(vuelo: Vuelo):
    return (
        f"{vuelo.origen} - {vuelo.destino} {vuelo.callsign} "
        f"{vuelo.hora_salida} - {vuelo.hora_llegada}"
    )


def main():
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

    for linea in lineas:
        print(linea)

    with open(salida, "w", encoding="utf-8", newline="\n") as f:
        if lineas:
            f.write("\n".join(lineas) + "\n")


if __name__ == "__main__":
    main()