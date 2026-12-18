"""Compara rutas de menor latencia en una red hipotética de seis routers.

Requiere Python 3.10 o posterior y solo usa la biblioteca estándar.
Ejemplos de ejecución desde la carpeta del archivo:
    py simulacion_dijkstra.py
    py simulacion_dijkstra.py --origen A --destino E --latencia-be 8

Cada enlace es bidireccional y tiene la misma latencia en ambos sentidos.
Las latencias están en milisegundos, son aditivas y se mantienen fijas
durante cada ejecución de Dijkstra. Son valores elegidos para el ejercicio.
"""

from argparse import ArgumentParser
from heapq import heappop, heappush
from math import inf


ROUTERS = ("A", "B", "C", "D", "E", "F")
ENLACE_VARIABLE = ("B", "E")
LATENCIA_INICIAL_BE = 2
LATENCIA_COMPARACION_BE = 10
ENLACES = (
    ("A", "B", 3),
    ("A", "C", 2),
    ("B", "C", 3),
    (*ENLACE_VARIABLE, LATENCIA_INICIAL_BE),
    ("C", "D", 4),
    ("D", "E", 4),
    ("D", "F", 6),
    ("E", "F", 4),
)


def construir_red(
    latencia_be: int = LATENCIA_INICIAL_BE,
    *,
    cambios: dict[tuple[str, str], int] | None = None,
) -> dict[str, dict[str, int]]:
    """Devuelve la lista de adyacencia de la red para un escenario."""
    red: dict[str, dict[str, int]] = {router: {} for router in ROUTERS}
    for u, v, latencia in ENLACES:
        if (u, v) == ENLACE_VARIABLE:
            latencia = latencia_be
        if cambios is not None:
            latencia = cambios.get((u, v), latencia)
        red[u][v] = latencia
        red[v][u] = latencia
    return red


def dijkstra(
    red: dict[str, dict[str, int]],
    origen: str,
    destino: str,
    *,
    pasos: list[tuple[str, int, dict[str, int]]] | None = None,
) -> tuple[list[str], int] | None:
    """Devuelve una ruta óptima y su latencia, o None si no hay conexión."""
    if origen not in red or destino not in red:
        raise ValueError("El origen y el destino deben existir en la red.")
    if any(peso < 0 for vecinos in red.values() for peso in vecinos.values()):
        raise ValueError("Dijkstra requiere latencias no negativas.")

    distancias = {origen: 0}
    anterior: dict[str, str] = {}
    pendientes = [(0, origen)]

    while pendientes:
        latencia, actual = heappop(pendientes)
        # Puede quedar una entrada anterior si ya encontramos una ruta mejor.
        if latencia != distancias[actual]:
            continue
        if actual == destino:
            if pasos is not None:
                pasos.append((actual, latencia, {}))
            ruta = [destino]
            while ruta[-1] != origen:
                ruta.append(anterior[ruta[-1]])
            ruta.reverse()
            return ruta, latencia

        actualizaciones = {}
        for vecino, peso in red[actual].items():
            nueva_latencia = latencia + peso
            if nueva_latencia < distancias.get(vecino, inf):
                distancias[vecino] = nueva_latencia
                anterior[vecino] = actual
                heappush(pendientes, (nueva_latencia, vecino))
                actualizaciones[vecino] = nueva_latencia
        if pasos is not None:
            pasos.append((actual, latencia, actualizaciones))

    return None


def mostrar_escenario(
    titulo: str, latencia_be: int, origen: str, destino: str
) -> None:
    red = construir_red(latencia_be)
    resultado = dijkstra(red, origen, destino)
    print(f"\n{titulo} (enlace B-E de {latencia_be} ms)")
    if resultado is None:
        print(f"No existe una ruta entre {origen} y {destino}.")
        return

    ruta, latencia = resultado
    pesos = [str(red[u][v]) for u, v in zip(ruta, ruta[1:])]
    print(f"Ruta elegida: {' -> '.join(ruta)}")
    suma = f"{' + '.join(pesos)} = " if pesos else ""
    print(f"Latencia total: {suma}{latencia} ms")


def main() -> None:
    parser = ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--origen", type=str.upper, choices=ROUTERS, default="A")
    parser.add_argument("--destino", type=str.upper, choices=ROUTERS, default="F")
    parser.add_argument(
        "--latencia-be",
        type=int,
        default=LATENCIA_COMPARACION_BE,
        metavar="MS",
        help="Latencia no negativa de B-E para el segundo escenario (por defecto, 10).",
    )
    args = parser.parse_args()
    if args.latencia_be < 0:
        parser.error("--latencia-be debe ser 0 o mayor.")

    print(f"Ruta de {args.origen} a {args.destino} en una red hipotética")
    mostrar_escenario("Escenario inicial", LATENCIA_INICIAL_BE, args.origen, args.destino)
    mostrar_escenario("Escenario alternativo", args.latencia_be, args.origen, args.destino)


if __name__ == "__main__":
    main()
