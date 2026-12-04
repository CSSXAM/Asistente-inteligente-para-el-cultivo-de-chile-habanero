from app.modules.astar.heuristics import (
    manhattan,
    distancia_objetivo_cercano
)

print("Prueba 1:", manhattan((0, 0), (3, 4)))

print("Prueba 2:", manhattan((2, 3), (7, 1)))

print("Prueba 3:", manhattan((5, 5), (5, 5)))

print("Prueba 4:", manhattan((7, 1), (2, 3)))

pendientes = [
    (3, 4),
    (2, 2),
    (8, 5)
]

print(
    "Prueba 5:",
    distancia_objetivo_cercano(
        (0, 0),
        pendientes
    )
)

print(
    "Prueba 6:",
    distancia_objetivo_cercano(
        (0, 0),
        []
    )
)

print(
    "Prueba 7:",
    distancia_objetivo_cercano(
        (19, 22),
        [(19, 18)]
    )
)

from app.modules.astar.heuristics import (
    calcular_mst,
    heuristica_multiobjetivo
)

objetivos = [
    (1, 1),
    (1, 5),
    (4, 5),
    (4, 2)
]

print("\n--- PRUEBAS MST ---")

print("Prueba 8:", calcular_mst([]))

print("Prueba 9:", calcular_mst([(1, 1)]))

print(
    "Prueba 10:",
    calcular_mst([(0, 0), (3, 4)])
)

print(
    "Prueba 11:",
    calcular_mst(objetivos)
)

print(
    "Prueba 12:",
    calcular_mst([
        (0, 0),
        (0, 3),
        (3, 0),
        (3, 3)
    ])
)

print("\n--- PRUEBAS HEURÍSTICA MULTIOBJETIVO ---")

print(
    "Prueba 13:",
    heuristica_multiobjetivo(
        (0, 0),
        objetivos
    )
)

print(
    "Prueba 14:",
    heuristica_multiobjetivo(
        (0, 0),
        []
    )
)

print(
    "Prueba 15:",
    heuristica_multiobjetivo(
        (0, 0),
        [(3, 4)]
    )
)

print(
    "Prueba 16:",
    heuristica_multiobjetivo(
        (1, 1),
        objetivos
    )
)

assert calcular_mst(objetivos) == 10

assert heuristica_multiobjetivo(
    (0, 0),
    objetivos
) == 12

print("\nValidaciones aprobadas.")