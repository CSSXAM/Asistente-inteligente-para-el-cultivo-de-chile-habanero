import heapq

from itertools import count
from time import perf_counter

from app.modules.astar.algorithm import (
    astar_multiobjetivo
)

def dijkstra_multiobjetivo(
    parcela,
    inicio,
    objetivos
):
    tiempo_inicio = perf_counter()

    filas = len(parcela)
    columnas = len(parcela[0])

    objetivos = frozenset(objetivos)

    movimientos = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    visitados_iniciales = frozenset(
        {inicio} & objetivos
    )

    estado_inicial = (
        inicio,
        visitados_iniciales
    )

    contador = count()

    cola = [
        (0, next(contador), estado_inicial)
    ]

    costos = {
        estado_inicial: 0
    }

    estados_expandidos = 0

    while cola:

        g_actual, _, estado = heapq.heappop(cola)

        if g_actual != costos[estado]:
            continue

        estados_expandidos += 1

        posicion, visitados = estado

        if visitados == objetivos:

            return {
                "movimientos": g_actual,
                "estados_expandidos": estados_expandidos,
                "estados_descubiertos": len(costos),
                "tiempo_segundos": (
                    perf_counter() - tiempo_inicio
                )
            }

        fila, columna = posicion

        for df, dc in movimientos:

            nf = fila + df
            nc = columna + dc

            if not (
                0 <= nf < filas
                and 0 <= nc < columnas
            ):
                continue

            if parcela[nf][nc] not in (0, 4):
                continue

            vecino = (nf, nc)

            nuevos_visitados = visitados

            if vecino in objetivos:

                nuevos_visitados = (
                    visitados | {vecino}
                )

            nuevo_estado = (
                vecino,
                nuevos_visitados
            )

            nuevo_g = g_actual + 1

            if nuevo_g < costos.get(
                nuevo_estado,
                float("inf")
            ):

                costos[nuevo_estado] = nuevo_g

                heapq.heappush(
                    cola,
                    (
                        nuevo_g,
                        next(contador),
                        nuevo_estado
                    )
                )

    return None

parcela = [
    [0, 0, 0, 0, 0, 0, 0],
    [0, 4, 0, 1, 0, 4, 0],
    [0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 0],
    [0, 4, 0, 1, 0, 4, 0],
    [0, 0, 0, 0, 0, 0, 0]
]

inicio = (0, 0)

objetivos = [
    (1, 1),
    (1, 5),
    (4, 1),
    (4, 5)
]

metricas_astar = {}

ruta = astar_multiobjetivo(
    parcela,
    inicio,
    objetivos,
    metricas=metricas_astar
)

metricas_dijkstra = dijkstra_multiobjetivo(
    parcela,
    inicio,
    objetivos
)

assert ruta is not None
assert metricas_dijkstra is not None

print("--- RESULTADOS A* ---")

for clave, valor in metricas_astar.items():
    print(f"{clave}: {valor}")

print("\n--- RESULTADOS DIJKSTRA ---")

for clave, valor in metricas_dijkstra.items():
    print(f"{clave}: {valor}")

costo_astar = metricas_astar["movimientos"]

costo_dijkstra = metricas_dijkstra["movimientos"]

assert costo_astar == costo_dijkstra

expandidos_astar = metricas_astar[
    "estados_expandidos"
]

expandidos_dijkstra = metricas_dijkstra[
    "estados_expandidos"
]

reduccion = (
    1 - expandidos_astar / expandidos_dijkstra
) * 100

print("\n--- COMPARACIÓN ---")

print("Costo A*:", costo_astar)

print("Costo Dijkstra:", costo_dijkstra)

print("Estados expandidos A*:", expandidos_astar)

print("Estados expandidos Dijkstra:", expandidos_dijkstra)

print(f"Reducción de estados: {reduccion:.2f}%")

print("\nValidación de optimalidad aprobada.")