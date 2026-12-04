from app.modules.astar.grid import (
    generar_parcela,
    distribuir_bloques,
    generar_cultivos,
    marcar_camas_cultivo,
    asignar_puntos_inspeccion
)

from app.modules.astar.sampling import (
    seleccionar_cultivos,
    PESOS_PRIORIDAD
)

from app.modules.astar.metric_closure import (
    planificar_inspeccion
)


# CONFIGURACIÓN DE LA PARCELA

largo = 25
ancho = 15

separacion_surcos = 1.5
separacion_plantas = 0.5
separacion_bloques = 1.5
margen_perimetral = 1.5

bloques_longitudinales = 3
bloques_transversales = 3

surcos_por_bloque = 1
plantas_por_surco = 2


# GENERACIÓN DE PARCELA

parcela = generar_parcela(
    largo,
    ancho,
    separacion_surcos,
    separacion_plantas,
    separacion_bloques,
    margen_perimetral
)

bloques = distribuir_bloques(
    largo,
    ancho,
    bloques_longitudinales,
    bloques_transversales,
    separacion_bloques,
    margen_perimetral
)

cultivos = generar_cultivos(
    bloques,
    separacion_surcos,
    separacion_plantas
)

parcela = marcar_camas_cultivo(
    parcela,
    cultivos
)


# PRIORIDADES DE SURCOS

prioridades_surcos = {
    "B1-S2": "alta",
    "B5-S2": "alta",
    "B9-S2": "alta",
    "B3-S1": "media",
    "B7-S1": "media"
}


# SELECCIÓN DE PLANTAS

seleccionados = seleccionar_cultivos(
    cultivos,
    surcos_por_bloque,
    plantas_por_surco,
    prioridades_surcos
)

asignacion = asignar_puntos_inspeccion(
    parcela,
    seleccionados
)

puntos = asignacion["puntos"]

assert not asignacion["sin_acceso"]

objetivos = [
    punto["posicion"]
    for punto in puntos
]

prioridades = {
    punto["posicion"]: punto["prioridad"]
    for punto in puntos
}

matriz = parcela["matriz"]

inicio = (0, 0)


# INFORMACIÓN GENERAL

print("--- PARCELA ---")

print("Dimensiones:", largo, "x", ancho, "m")
print("Resolución:", parcela["resolucion"], "m")
print("Celdas:", parcela["total_celdas"])
print("Bloques:", len(bloques))
print("Plantas seleccionadas:", len(seleccionados))
print("Objetivos únicos:", len(set(objetivos)))

print("\n--- PRIORIDADES ---")

for prioridad in ("alta", "media", "baja"):

    cantidad = sum(
        punto["prioridad"] == prioridad
        for punto in puntos
    )

    print(f"{prioridad}: {cantidad}")


# PRUEBA PROGRESIVA

for cantidad in (4, 9, 18):

    print(f"\n--- INSPECCIÓN DE {cantidad} OBJETIVOS ---")

    objetivos_prueba = objetivos[:cantidad]

    try:

        resultado = planificar_inspeccion(
            matriz,
            inicio,
            objetivos_prueba,
            prioridades=prioridades,
            factor_prioridad=0.1
        )

    except RuntimeError as error:

        print("Límite de búsqueda:", error)
        break

    assert resultado is not None

    ruta = resultado["ruta"]

    # Validaciones de la ruta

    assert ruta[0] == inicio

    assert set(objetivos_prueba).issubset(ruta)

    assert resultado["movimientos"] == len(ruta) - 1

    for fila, columna in ruta:

        assert matriz[fila][columna] in (0, 4)

    for actual, siguiente in zip(ruta, ruta[1:]):

        assert (
            abs(actual[0] - siguiente[0])
            + abs(actual[1] - siguiente[1])
        ) == 1

    # Validar costo ponderado

    pendientes = set(objetivos_prueba) - {inicio}

    costo_verificado = 0

    for posicion in ruta[1:]:

        peso = sum(
            PESOS_PRIORIDAD[prioridades[punto]]
            for punto in pendientes
        )

        costo_verificado += 1 + 0.1 * peso

        pendientes.discard(posicion)

    assert abs(
        costo_verificado
        - resultado["costo_ponderado"]
    ) < 0.000001

    # Resultados

    print("Objetivos visitados:",
          len(resultado["objetivos_visitados"]))

    print("Movimientos:",
          resultado["movimientos"])

    print("Distancia recorrida:",
          round(
              resultado["movimientos"]
              * parcela["resolucion"], 2
          ), "m")

    print("Costo ponderado:",
          round(resultado["costo_ponderado"], 2))

    print("Estados expandidos:",
          resultado["estados_expandidos"])

    print("Estados descubiertos:",
          resultado["estados_descubiertos"])

    print("Tiempo clausura:",
          round(resultado["tiempo_clausura"], 4), "s")

    print("Tiempo búsqueda:",
          round(resultado["tiempo_segundos"], 4), "s")

    print("Tiempo total:",
          round(resultado["tiempo_total"], 4), "s")

    print("Validaciones aprobadas.")