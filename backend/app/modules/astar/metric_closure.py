import heapq

from itertools import count
from functools import lru_cache
from time import perf_counter

from app.modules.astar.heuristics import calcular_mst

from itertools import combinations

from app.modules.astar.algorithm import astar

from app.modules.astar.sampling import PESOS_PRIORIDAD

from app.modules.astar.connectivity import (
    validar_conectividad
)


def construir_clausura_metrica(
    parcela,
    inicio,
    objetivos
):

    objetivos = set(objetivos)

    conectividad = validar_conectividad(
        parcela,
        inicio,
        objetivos
    )

    if not conectividad["conectado"]:

        raise ValueError(
            "Existen objetivos inaccesibles: "
            f"{conectividad['objetivos_inaccesibles']}"
        )

    nodos = [
        inicio,
        *sorted(objetivos - {inicio})
    ]

    distancias = {}
    caminos = {}

    for nodo in nodos:

        distancias[(nodo, nodo)] = 0

        caminos[(nodo, nodo)] = [nodo]

    for origen, destino in combinations(nodos, 2):

        ruta = astar(
            parcela,
            origen,
            destino
        )

        if ruta is None:

            raise ValueError(
                f"No existe camino entre "
                f"{origen} y {destino}."
            )

        costo = len(ruta) - 1

        distancias[(origen, destino)] = costo

        distancias[(destino, origen)] = costo

        caminos[(origen, destino)] = ruta

        caminos[(destino, origen)] = ruta[::-1]

    return {
        "nodos": nodos,
        "distancias": distancias,
        "caminos": caminos
    }
def astar_grafo_reducido(
    clausura,
    inicio,
    objetivos,
    prioridades=None,
    factor_prioridad=0.1,
    max_estados=200_000,
    tiempo_limite=15
):

    tiempo_inicio = perf_counter()

    distancias = clausura["distancias"]
    caminos = clausura["caminos"]

    objetivos = frozenset(objetivos)

    prioridades = prioridades or {}

    if not 0 <= factor_prioridad <= 1:
        raise ValueError("Factor de prioridad inválido.")

    pesos = {
        objetivo: PESOS_PRIORIDAD[
            prioridades.get(objetivo, "baja")
        ]
        for objetivo in objetivos
    }

    def distancia(origen, destino):

        return distancias[(origen, destino)]

    @lru_cache(maxsize=8192)
    def mst_cache(pendientes):

        return calcular_mst(
            pendientes,
            distancia
        )

    def heuristica(actual, pendientes):

        if not pendientes:
            return 0

        distancia_minima = min(
            distancia(actual, objetivo)
            for objetivo in pendientes
        )

        costo_recorrido = (
            distancia_minima
            + mst_cache(pendientes)
        )

        costo_prioridades = factor_prioridad * sum(
            pesos[objetivo] * distancia(actual, objetivo)
            for objetivo in pendientes
        )

        return costo_recorrido + costo_prioridades

    pendientes = objetivos - {inicio}

    estado_inicial = (
        inicio,
        pendientes
    )

    costos = {
        estado_inicial: 0
    }

    anteriores = {}

    contador = count()

    cola = [
        (
            heuristica(inicio, pendientes),
            next(contador),
            0,
            estado_inicial
        )
    ]

    estados_expandidos = 0

    while cola:

        if (
            len(costos) > max_estados
            or perf_counter() - tiempo_inicio > tiempo_limite
        ):

            raise RuntimeError(
                "Se alcanzó el límite de búsqueda."
            )

        _, _, g_actual, estado = heapq.heappop(
            cola
        )

        if g_actual != costos[estado]:
            continue

        estados_expandidos += 1

        actual, pendientes = estado

        if not pendientes:

            orden = [actual]

            while estado in anteriores:

                estado = anteriores[estado]

                orden.append(estado[0])

            orden.reverse()

            ruta = [inicio]

            for origen, destino in zip(
                orden,
                orden[1:]
            ):

                tramo = caminos[(origen, destino)]

                ruta.extend(tramo[1:])

            visitados = []
            registrados = set()

            for posicion in ruta:

                if (
                    posicion in objetivos
                    and posicion not in registrados
                ):

                    visitados.append(posicion)

                    registrados.add(posicion)

            return {
                "ruta": ruta,
                "orden_nodos": orden,
                "objetivos_visitados": visitados,
                "movimientos": len(ruta) - 1,
                "costo_ponderado": g_actual,
                "estados_expandidos": estados_expandidos,
                "estados_descubiertos": len(costos),
                "tiempo_segundos": (
                    perf_counter() - tiempo_inicio
                )
            }

        for destino in sorted(pendientes):

            tramo = caminos[(actual, destino)]

            restantes = set(pendientes)

            costo_tramo = 0

            # Evaluar cada movimiento del tramo.
            # También considera objetivos encontrados
            # durante el desplazamiento.

            peso_pendiente = sum(
            pesos[punto]
            for punto in restantes
            )

            for posicion in tramo[1:]:

                costo_tramo += (
                    1 + factor_prioridad * peso_pendiente
                 )

                if posicion in restantes:

                    peso_pendiente -= pesos[posicion]

                    restantes.remove(posicion)

            nuevos_pendientes = frozenset(
                restantes
            )

            nuevo_estado = (
                destino,
                nuevos_pendientes
            )

            nuevo_g = g_actual + costo_tramo

            if nuevo_g < costos.get(
                nuevo_estado,
                float("inf")
            ):

                costos[nuevo_estado] = nuevo_g

                anteriores[nuevo_estado] = estado

                h = heuristica(
                    destino,
                    nuevos_pendientes
                )

                heapq.heappush(
                    cola,
                    (
                        nuevo_g + h,
                        next(contador),
                        nuevo_g,
                        nuevo_estado
                    )
                )

    return None

def planificar_inspeccion(
    parcela,
    inicio,
    objetivos,
    prioridades=None,
    factor_prioridad=0.1
):

    tiempo_inicio = perf_counter()

    objetivos = set(objetivos)

    clausura = construir_clausura_metrica(
        parcela,
        inicio,
        objetivos
    )

    tiempo_clausura = (
        perf_counter() - tiempo_inicio
    )

    resultado = astar_grafo_reducido(
        clausura,
        inicio,
        objetivos,
        prioridades=prioridades,
        factor_prioridad=factor_prioridad
    )

    if resultado is None:
        return None

    resultado["tiempo_clausura"] = tiempo_clausura

    resultado["tiempo_total"] = (
        perf_counter() - tiempo_inicio
    )

    resultado["nodos_grafo"] = len(
        clausura["nodos"]
    )

    return resultado