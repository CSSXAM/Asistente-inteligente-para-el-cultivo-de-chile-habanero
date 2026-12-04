from app.modules.astar.grid import (
    distribuir_bloques,
    generar_cultivos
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

total_surcos = 0
total_plantas = 0

for bloque in cultivos:

    print(f"\nBloque: {bloque['id']}")

    for surco in bloque["surcos"]:

        cantidad = len(surco["plantas"])

        print(
            f"{surco['id']} | "
            f"X: {surco['x']:.2f} | "
            f"Plantas: {cantidad}"
        )

        total_surcos += 1
        total_plantas += cantidad

print("\n--- RESUMEN ---")
print(f"Total de bloques: {len(cultivos)}")
print(f"Total de surcos: {total_surcos}")
print(f"Total de plantas: {total_plantas}")

print("\n--- PRIMERA PLANTA ---")
print(cultivos[0]["surcos"][0]["plantas"][0])