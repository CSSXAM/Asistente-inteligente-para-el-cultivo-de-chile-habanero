from app.modules.astar.algorithm import (
    astar_multiobjetivo
)


# CASO 1: Sin objetivos

parcela = [
    [0, 0, 0, 0],
    [0, 0, 0, 0],
    [0, 0, 0, 0],
    [0, 0, 0, 0]
]

ruta = astar_multiobjetivo(
    parcela,
    (0, 0),
    []
)

assert ruta == [(0, 0)]

print("Caso 1: Aprobado")


# CASO 2: Inicio sobre un objetivo

ruta = astar_multiobjetivo(
    parcela,
    (1, 1),
    [(1, 1), (3, 3)]
)

assert ruta is not None
assert len(ruta) - 1 == 4
assert (1, 1) in ruta
assert (3, 3) in ruta

print("Caso 2: Aprobado")


# CASO 3: Objetivos duplicados

ruta = astar_multiobjetivo(
    parcela,
    (0, 0),
    [(2, 2), (2, 2)]
)

assert ruta is not None
assert len(ruta) - 1 == 4

print("Caso 3: Aprobado")


# CASO 4: Objetivo inaccesible

parcela_bloqueada = [
    [0, 1, 0, 0],
    [0, 1, 0, 0],
    [0, 1, 4, 0],
    [0, 1, 0, 0]
]

ruta = astar_multiobjetivo(
    parcela_bloqueada,
    (0, 0),
    [(2, 2)]
)

assert ruta is None

print("Caso 4: Aprobado")


# CASO 5: Objetivo no transitable

try:

    astar_multiobjetivo(
        parcela_bloqueada,
        (0, 0),
        [(2, 1)]
    )

except ValueError as error:

    print("Caso 5: Aprobado")
    print("Mensaje:", error)

else:

    raise AssertionError(
        "Debió rechazar el objetivo."
    )


# CASO 6: Inicio no transitable

try:

    astar_multiobjetivo(
        parcela_bloqueada,
        (0, 1),
        [(2, 2)]
    )

except ValueError as error:

    print("Caso 6: Aprobado")
    print("Mensaje:", error)

else:

    raise AssertionError(
        "Debió rechazar el inicio."
    )


print("\nTodas las pruebas aprobadas.")