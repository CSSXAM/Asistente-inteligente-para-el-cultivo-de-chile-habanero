from app.modules.astar.metric_closure import (
    construir_clausura_metrica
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

resultado = construir_clausura_metrica(
    parcela,
    inicio,
    objetivos
)

nodos = resultado["nodos"]
distancias = resultado["distancias"]
caminos = resultado["caminos"]

print("--- RESUMEN DE CLAUSURA MÉTRICA ---")

print("Nodos:", len(nodos))
print("Distancias almacenadas:", len(distancias))
print("Caminos almacenados:", len(caminos))

print("\n--- MATRIZ DE DISTANCIAS ---")

for origen in nodos:

    fila = [
        distancias[(origen, destino)]
        for destino in nodos
    ]

    print(f"{origen}: {fila}")


# Validaciones

assert len(nodos) == 5

assert len(distancias) == 25

assert len(caminos) == 25

for origen in nodos:

    for destino in nodos:

        costo = distancias[(origen, destino)]

        ruta = caminos[(origen, destino)]

        assert ruta[0] == origen

        assert ruta[-1] == destino

        assert costo == len(ruta) - 1

        assert costo == distancias[(destino, origen)]

        for fila, columna in ruta:

            assert parcela[fila][columna] in (0, 4)

        for actual, siguiente in zip(ruta, ruta[1:]):

            assert (
                abs(actual[0] - siguiente[0])
                + abs(actual[1] - siguiente[1])
            ) == 1

print("\nValidaciones aprobadas.")