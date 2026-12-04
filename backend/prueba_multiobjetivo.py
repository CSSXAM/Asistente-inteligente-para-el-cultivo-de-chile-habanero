from app.modules.astar.algorithm import (
    astar_multiobjetivo
)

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

ruta = astar_multiobjetivo(
    parcela,
    inicio,
    objetivos
)

if ruta is None:

    print("No se encontró una ruta.")

else:

    print("--- RUTA MULTIOBJETIVO ---")

    print("Ruta:", ruta)

    print("Movimientos:", len(ruta) - 1)

    print("Objetivos solicitados:", len(objetivos))

    visitados = set(ruta) & set(objetivos)

    print("Objetivos visitados:", len(visitados))

    assert ruta[0] == inicio

    assert visitados == set(objetivos)

    for fila, columna in ruta:

        assert parcela[fila][columna] in (0, 4)

    for actual, siguiente in zip(ruta, ruta[1:]):

        distancia = (
            abs(actual[0] - siguiente[0])
            + abs(actual[1] - siguiente[1])
        )

        assert distancia == 1

    assert len(ruta) - 1 == 14

    print("\nValidaciones aprobadas.")
    