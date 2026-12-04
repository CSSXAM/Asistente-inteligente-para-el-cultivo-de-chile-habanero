from app.modules.astar.connectivity import (
    validar_conectividad
)


parcela = [
    [0, 0, 1, 0, 0],
    [0, 4, 1, 0, 4],
    [0, 0, 1, 0, 0],
    [0, 4, 1, 0, 4],
    [0, 0, 1, 0, 0]
]

inicio = (0, 0)

objetivos = [
    (1, 1),
    (3, 1),
    (1, 4),
    (3, 4)
]


print("--- PRUEBA 1: BARRERA CERRADA ---")

resultado = validar_conectividad(
    parcela,
    inicio,
    objetivos
)

for clave, valor in resultado.items():
    print(f"{clave}: {valor}")

assert resultado["conectado"] is False

assert resultado["celdas_alcanzables"] == 10

assert len(resultado["objetivos_inaccesibles"]) == 2


print("\n--- PRUEBA 2: BARRERA ABIERTA ---")

parcela[2][2] = 0

resultado = validar_conectividad(
    parcela,
    inicio,
    objetivos
)

for clave, valor in resultado.items():
    print(f"{clave}: {valor}")

assert resultado["conectado"] is True

assert resultado["celdas_alcanzables"] == 21

assert len(resultado["objetivos_inaccesibles"]) == 0


print("\nValidaciones aprobadas.")