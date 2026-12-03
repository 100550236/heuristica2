#!/usr/bin/env python3
import csv
import math
import sys
from cerrada import Cerrada
from estado import Estado
from abierta import Abierta

# Comprobamos que se pasan exactamente el fichero de entrada y el de salida
if len(sys.argv) != 3:
    print("Uso: python3 sol-1.py <entrada> <salida>")
    sys.exit(1)

entrada = sys.argv[1]
salida = sys.argv[2]

coordenadas = {}  # {IATA: (latitud, longitud)}
grafo = {}        # {origen: {destino: distancia_km}}

# Cargamos los aeropuertos y sus coordenadas desde vertices.csv
with open('vertices.csv', 'r', encoding='utf-8') as csvfile:
    for fila in csv.DictReader(csvfile):
        iata = fila["acronym"]
        coordenadas[iata] = (float(fila["latitude_deg"]), float(fila["longitude_deg"]))
        grafo[iata] = {}

# Cargamos las conexiones aéreas y sus distancias Haversine desde edges.csv
with open('edges.csv', 'r', encoding='utf-8') as csvfile:
    for fila in csv.DictReader(csvfile):
        ori = fila["origin"]
        dest = fila["destination"]
        distancia = float(fila["haversine_km"])
        # Ignoramos autobucles (vuelos con mismo origen y destino)
        if ori != dest:
            grafo[ori][dest] = distancia

# Leemos el aeropuerto de origen y destino del fichero de entrada
with open(entrada, 'r', encoding='utf-8') as f:
    origen = f.readline().strip()
    destino = f.readline().strip()

if origen not in grafo or destino not in grafo:
    print("Error: El aeropuerto de origen o el de destino no existe")
    sys.exit(1)


def haversine(lat1, lon1, lat2, lon2):
    """Calcula la distancia ortodrómica (en km) entre dos coordenadas geográficas."""
    R = 6371.0088  # Radio medio de la Tierra en km
    lat1, lon1 = math.radians(lat1), math.radians(lon1)
    lat2, lon2 = math.radians(lat2), math.radians(lon2)

    dif_lat = lat2 - lat1
    dif_lon = lon2 - lon1

    a = math.sin(dif_lat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dif_lon / 2)**2
    d = 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return d


def buscar(origen, destino, grafo, coordenadas, usar_heuristica=True):
    """
    Algoritmo de búsqueda óptima en grafos:
    - Con usar_heuristica=False ejecuta Dijkstra / Coste Uniforme (h = 0).
    - Con usar_heuristica=True ejecuta A* usando la distancia Haversine como heurística.
    """
    abierta = Abierta()
    cerrada = Cerrada()

    if usar_heuristica is True:
        h = haversine(coordenadas[origen][0], coordenadas[origen][1], coordenadas[destino][0], coordenadas[destino][1])
    else:
        h = 0.0

    estado_inicial = Estado(origen, 0.0, h, None)
    abierta.insertar(estado_inicial)

    while abierta.isEmpty() is False:
        actual = abierta.extraer_minimo()

        # Al extraer el destino de la cola de prioridad, garantizamos la solución óptima
        if actual.aeropuerto == destino:
            return actual.reconstruir_camino(), actual.g

        # Si el aeropuerto ya fue cerrado antes con un coste menor o igual, lo ignoramos
        if cerrada.contiene(actual.aeropuerto):
            continue

        cerrada.insertar(actual.aeropuerto)

        # Expandimos todos los aeropuertos conectados directamente con el actual
        for vecino in grafo[actual.aeropuerto]:
            if cerrada.contiene(vecino):
                continue

            g_vecino = grafo[actual.aeropuerto][vecino] + actual.g
            if usar_heuristica:
                h_vecino = haversine(coordenadas[vecino][0], coordenadas[vecino][1], coordenadas[destino][0], coordenadas[destino][1])
            else:
                h_vecino = 0.0

            nuevo_estado = Estado(vecino, g_vecino, h_vecino, actual)
            abierta.insertar(nuevo_estado)

    # No existe ninguna ruta factible hasta el destino
    return None, None


# En la Parte 1 ejecutamos fuerza bruta (usar_heuristica=False)
camino, distancia_total = buscar(origen, destino, grafo, coordenadas, usar_heuristica=False)
if camino is None:
    print("No existe ruta para ir desde {} hasta {}".format(origen, destino))
    sys.exit(1)

# Mostramos el resultado por salida estándar
print(f"{distancia_total:.2f}")
print(" - ".join(camino))

# Escribimos exactamente el mismo resultado en el fichero de salida
with open(salida, 'w', encoding='utf-8') as f:
    f.write(f"{distancia_total:.2f}\n")
    f.write(" - ".join(camino) + "\n")