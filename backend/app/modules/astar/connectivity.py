from collections import deque

from app.modules.astar.grid import (
    PASILLO,
    PUNTO_INTERES
)


def obtener_celdas_alcanzables(parcela, inicio):

    filas = len(parcela)
    columnas = len(parcela[0])

    transitables = {
        PASILLO,
        PUNTO_INTERES
    }

    fila, columna = inicio

    if not (
        0 <= fila < filas
        and 0 <= columna < columnas
    ):
        raise ValueError("Inicio fuera de la parcela.")

    if parcela[fila][columna] not in transitables:
        raise ValueError("Inicio no transitable.")

    movimientos = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    visitados = {inicio}

    cola = deque([inicio])

    while cola:

        fila, columna = cola.popleft()

        for df, dc in movimientos:

            nf = fila + df
            nc = columna + dc

            vecino = (nf, nc)

            if not (
                0 <= nf < filas
                and 0 <= nc < columnas
            ):
                continue

            if parcela[nf][nc] not in transitables:
                continue

            if vecino in visitados:
                continue

            visitados.add(vecino)

            cola.append(vecino)

    return visitados

def validar_conectividad(parcela, inicio, objetivos):

    alcanzables = obtener_celdas_alcanzables(
        parcela,
        inicio
    )

    objetivos = set(objetivos)

    accesibles = objetivos & alcanzables

    inaccesibles = objetivos - alcanzables

    return {
        "conectado": not inaccesibles,
        "celdas_alcanzables": len(alcanzables),
        "objetivos_accesibles": sorted(accesibles),
        "objetivos_inaccesibles": sorted(inaccesibles)
    }