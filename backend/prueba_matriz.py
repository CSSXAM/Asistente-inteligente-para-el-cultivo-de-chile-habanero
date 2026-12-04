from app.modules.astar.grid import (
    generar_parcela,
    distribuir_bloques,
    generar_cultivos,
    marcar_camas_cultivo,
    coordenadas_a_celda,
    PASILLO,
    HILERA_PLANTAS
)

parcela = generar_parcela(
    largo=25,
    ancho=15,
    separacion_surcos=1.5,
    separacion_plantas=0.5,
    separacion_bloques=1.5,
    margen_perimetral=1.5
)

bloques = distribuir_bloques(
    largo=25,
    ancho=15,
    bloques_longitudinales=3,
    bloques_transversales=3,
    separacion_bloques=1.5,
    margen_perimetral=1.5
)

cultivos = generar_cultivos(
    bloques,
    separacion_surcos=1.5,
    separacion_plantas=0.5
)

parcela = marcar_camas_cultivo(
    parcela,
    cultivos
)

matriz = parcela["matriz"]

transitables = sum(
    fila.count(PASILLO)
    for fila in matriz
)

no_transitables = sum(
    fila.count(HILERA_PLANTAS)
    for fila in matriz
)

print("--- RESUMEN DE MATRIZ ---")
print("Filas:", parcela["filas"])
print("Columnas:", parcela["columnas"])
print("Resolución:", parcela["resolucion"])
print("Total de celdas:", parcela["total_celdas"])
print("Celdas transitables:", transitables)
print("Celdas no transitables:", no_transitables)

print("\n--- VALIDACIÓN DE PLANTAS ---")

total_plantas = 0
plantas_correctas = 0

for bloque in cultivos:
    for surco in bloque["surcos"]:
        for planta in surco["plantas"]:

            fila, columna = coordenadas_a_celda(
                planta["x"],
                planta["y"],
                parcela["resolucion"]
            )

            total_plantas += 1

            if matriz[fila][columna] == HILERA_PLANTAS:
                plantas_correctas += 1

from app.modules.astar.sampling import seleccionar_cultivos

from app.modules.astar.grid import (
    asignar_puntos_inspeccion,
    PUNTO_INTERES
)

seleccionados = seleccionar_cultivos(
    cultivos,
    surcos_por_bloque=1,
    plantas_por_surco=2
)

resultado = asignar_puntos_inspeccion(
    parcela,
    seleccionados
)

puntos = resultado["puntos"]
sin_acceso = resultado["sin_acceso"]

print("\n--- PUNTOS DE INSPECCIÓN ---")

for punto in puntos:

    print(
        f"{punto['id']} | "
        f"Posición: {punto['posicion']}"
    )

print("\n--- RESUMEN DE INSPECCIÓN ---")

print("Plantas seleccionadas:", len(seleccionados))
print("Puntos asignados:", len(puntos))
print("Plantas sin punto:", len(sin_acceso))

celdas_interes = sum(
    fila.count(PUNTO_INTERES)
    for fila in matriz
)

print("Celdas de interés:", celdas_interes)

assert len(puntos) == len(seleccionados)

for punto in puntos:

    fila, columna = punto["posicion"]

    assert matriz[fila][columna] == PUNTO_INTERES

print("\nValidaciones de inspección aprobadas.")

print("Total de plantas:", total_plantas)
print("Plantas en camas:", plantas_correctas)
print("Plantas fuera de camas:", total_plantas - plantas_correctas)

assert transitables + no_transitables == parcela["total_celdas"]
assert plantas_correctas == total_plantas

print("\nValidaciones aprobadas.")