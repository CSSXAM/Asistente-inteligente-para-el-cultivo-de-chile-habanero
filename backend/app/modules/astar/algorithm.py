# Representación de la parcela, obstáculos y surcos prioritarios.

from itertools import count
from functools import lru_cache
from time import perf_counter

import heapq


from app.modules.astar.heuristics import (
    distancia_objetivo_cercano,
    calcular_mst
)

from app.modules.astar.grid import (
    PASILLO,
    HILERA_PLANTAS,
    OBSTACULO_FIJO,
    OBSTACULO_TEMPORAL,
    PUNTO_INTERES,
)

OBSTACULOS = {
    HILERA_PLANTAS,
    OBSTACULO_FIJO,
    OBSTACULO_TEMPORAL,
}

COSTOS = {
    PASILLO: 1,
    PUNTO_INTERES: 1,
}


def heuristica(actual, destino):
    return (
        abs(actual[0] - destino[0])
        + abs(actual[1] - destino[1])
    )


def astar(parcela, inicio, destino):
    filas = len(parcela)
    columnas = len(parcela[0])

    if parcela[inicio[0]][inicio[1]] in OBSTACULOS:
        return None

    if parcela[destino[0]][destino[1]] in OBSTACULOS:
        return None

    abiertos = []
    heapq.heappush(abiertos, (0, inicio))

    anteriores = {}
    costos_acumulados = {inicio: 0}

    movimientos = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1),
    ]

    while abiertos:
        _, actual = heapq.heappop(abiertos)

        if actual == destino:
            ruta = [actual]

            while actual in anteriores:
                actual = anteriores[actual]
                ruta.append(actual)

            return ruta[::-1]

        for movimiento_fila, movimiento_columna in movimientos:
            nueva_fila = actual[0] + movimiento_fila
            nueva_columna = actual[1] + movimiento_columna

            if not (
                0 <= nueva_fila < filas
                and 0 <= nueva_columna < columnas
            ):
                continue

            tipo_celda = parcela[nueva_fila][nueva_columna]

            if tipo_celda in OBSTACULOS:
                continue

            vecino = (nueva_fila, nueva_columna)

            nuevo_costo = (
                costos_acumulados[actual]
                + COSTOS[tipo_celda]
            )

            if (
                vecino not in costos_acumulados
                or nuevo_costo < costos_acumulados[vecino]
            ):
                costos_acumulados[vecino] = nuevo_costo
                anteriores[vecino] = actual

                prioridad = (
                    nuevo_costo
                    + heuristica(vecino, destino)
                )

                heapq.heappush(
                    abiertos,
                    (prioridad, vecino)
                )

    return None


def ruta_inspeccion(parcela, inicio, destino, puntos):
    """Visita todos los puntos por prioridad (alta, media, baja).

    Dentro de cada prioridad elige el siguiente punto alcanzable con
    menor costo A*. Si alguno es inaccesible, no entrega ruta parcial.
    """
    orden = {"alta": 0, "media": 1, "baja": 2}
    restantes = list(puntos)
    actual = tuple(inicio)
    recorrido = [actual]
    visitados = []

    for prioridad in ("alta", "media", "baja"):
        grupo = [p for p in restantes if p["prioridad"] == prioridad]
        while grupo:
            candidatos = []
            for punto in grupo:
                posicion = tuple(punto["posicion"])
                tramo = astar(parcela, actual, posicion)
                if tramo is not None:
                    candidatos.append((len(tramo) - 1, posicion, punto, tramo))
            if not candidatos:
                return None, visitados, [p["posicion"] for p in grupo]
            _, posicion, elegido, tramo = min(candidatos, key=lambda x: (x[0], x[1]))
            recorrido.extend(tramo[1:])
            actual = posicion
            visitados.append(elegido)
            grupo.remove(elegido)

    ultimo_tramo = astar(parcela, actual, tuple(destino))
    if ultimo_tramo is None:
        return None, visitados, [list(destino)]
    recorrido.extend(ultimo_tramo[1:])
    return recorrido, visitados, []

def astar_multiobjetivo(
    parcela,
    inicio,
    objetivos,
    metricas=None,
    max_estados=200_000,
    tiempo_limite=10
):
    tiempo_inicio = perf_counter()

    estados_expandidos = 0

    filas = len(parcela)
    columnas = len(parcela[0])

    objetivos = frozenset(objetivos)

    movimientos = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    def es_transitable(posicion):

        fila, columna = posicion

        return (
            0 <= fila < filas
            and 0 <= columna < columnas
            and parcela[fila][columna] not in OBSTACULOS
        )

    if not es_transitable(inicio):
        raise ValueError("Inicio no transitable.")

    for objetivo in objetivos:

        if not es_transitable(objetivo):
            raise ValueError(
                f"Objetivo no transitable: {objetivo}"
            )

    @lru_cache(maxsize=4096)
    def mst_cache(pendientes):

        return calcular_mst(pendientes)

    def calcular_heuristica(posicion, visitados):

        pendientes = objetivos - visitados

        if not pendientes:
            return 0

        return (
            distancia_objetivo_cercano(
                posicion,
                pendientes
            )
            + mst_cache(pendientes)
        )

    visitados_iniciales = frozenset(
        {inicio} & objetivos
    )

    estado_inicial = (
        inicio,
        visitados_iniciales
    )

    cola = []

    contador = count()

    costos = {
        estado_inicial: 0
    }

    anteriores = {}

    h_inicial = calcular_heuristica(
        inicio,
        visitados_iniciales
    )

    heapq.heappush(
        cola,
        (
            h_inicial,
            next(contador),
            0,
            estado_inicial
        )
    )

    while cola:
        if (
            len(costos) > max_estados
            or perf_counter() - tiempo_inicio > tiempo_limite
        ):
            raise RuntimeError(
                "Se alcanzó el límite de búsqueda."
            )
        
        _, _, g_actual, estado = heapq.heappop(cola)

        if g_actual != costos[estado]:
            continue
        estados_expandidos += 1
        
        posicion, visitados = estado

        if visitados == objetivos:

            ruta = [posicion]

            while estado in anteriores:

                estado = anteriores[estado]

                ruta.append(estado[0])

            ruta.reverse()

            if metricas is not None:

                metricas.update({
                    "tiempo_segundos": (
                        perf_counter() - tiempo_inicio
                    ),
                    "estados_expandidos": estados_expandidos,
                    "estados_descubiertos": len(costos),
                    "movimientos": len(ruta) - 1,
                    "objetivos": len(objetivos),
                    "cache_mst_aciertos": mst_cache.cache_info().hits,
                    "cache_mst_fallos": mst_cache.cache_info().misses
                })

            return ruta

        fila, columna = posicion

        for df, dc in movimientos:

            vecino = (
                fila + df,
                columna + dc
            )

            if not es_transitable(vecino):
                continue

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

                anteriores[nuevo_estado] = estado

                h = calcular_heuristica(
                    vecino,
                    nuevos_visitados
                )

                f = nuevo_g + h

                heapq.heappush(
                    cola,
                    (
                        f,
                        next(contador),
                        nuevo_g,
                        nuevo_estado
                    )
                )

    return None