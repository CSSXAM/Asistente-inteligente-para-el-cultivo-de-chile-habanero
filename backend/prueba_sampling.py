from app.modules.astar.sampling import seleccionar_indices

print("Prueba 1:", seleccionar_indices(12, 4))
print("Prueba 2:", seleccionar_indices(7, 3))
print("Prueba 3:", seleccionar_indices(12, 1))
print("Prueba 4:", seleccionar_indices(5, 5))
print("Prueba 5:", seleccionar_indices(1, 1))

try:
    seleccionar_indices(5, 8)

except ValueError as error:
    print("Prueba 6:", error)

    from app.modules.astar.grid import (
    distribuir_bloques,
    generar_cultivos
)

from app.modules.astar.sampling import (
    seleccionar_cultivos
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

seleccionados = seleccionar_cultivos(
    cultivos,
    surcos_por_bloque=1,
    plantas_por_surco=2
)

print("\n--- PLANTAS SELECCIONADAS ---")

for planta in seleccionados:

    print(
        f"{planta['id_planta']} | "
        f"X: {planta['x']:.2f} | "
        f"Y: {planta['y']:.2f}"
    )

print("\n--- RESUMEN ---")

print(
    f"Total de plantas seleccionadas: "
    f"{len(seleccionados)}"
)

print(
    f"Cobertura: "
    f"{len(seleccionados) / 216 * 100:.2f}%"
)