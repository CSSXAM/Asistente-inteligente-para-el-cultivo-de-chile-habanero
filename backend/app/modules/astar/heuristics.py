def manhattan(origen, destino):

    fila_origen, columna_origen = origen
    fila_destino, columna_destino = destino

    return (
        abs(fila_origen - fila_destino)
        + abs(columna_origen - columna_destino)
    )

def distancia_objetivo_cercano(actual, pendientes):

    if not pendientes:
        return 0

    return min(
        manhattan(actual, objetivo)
        for objetivo in pendientes
    )

def calcular_mst(pendientes, distancia=manhattan):

    nodos = sorted(set(pendientes))

    if len(nodos) <= 1:
        return 0

    inicial = nodos[0]

    costos = {
        nodo: distancia(inicial, nodo)
        for nodo in nodos[1:]
    }

    costo_total = 0

    while costos:

        siguiente = min(costos, key=costos.get)

        costo_total += costos.pop(siguiente)

        for nodo in costos:

            nuevo_costo = distancia(
                siguiente,
                nodo
            )

            if nuevo_costo < costos[nodo]:

                costos[nodo] = nuevo_costo

    return costo_total

def heuristica_multiobjetivo(actual, pendientes):

    if not pendientes:
        return 0

    distancia_minima = distancia_objetivo_cercano(
        actual,
        pendientes
    )

    costo_mst = calcular_mst(pendientes)

    return distancia_minima + costo_mst