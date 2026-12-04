from decimal import Decimal
from math import floor, ceil, isfinite

# Implementación de A* para calcular rutas.
# Tipos de celdas de la parcela
PASILLO = 0
HILERA_PLANTAS = 1
OBSTACULO_FIJO = 2
OBSTACULO_TEMPORAL = 3
PUNTO_INTERES = 4

# Parcela de ejemplo: 6 filas x 6 columnas
parcela = [
    [0, 0, 0, 0, 0, 0],
    [0, 1, 0, 1, 0, 0],
    [0, 1, 0, 1, 0, 0],
    [0, 1, 0, 1, 0, 0],
    [0, 1, 0, 1, 4, 0],
    [0, 0, 0, 0, 0, 0],
]

MAX_CELDAS = 250_000
MAX_SUPERFICIE_M2 = 10_000
RESOLUCIONES = (0.10, 0.15, 0.20)

ANCHO_CAMA = 0.60

MIN_SEPARACION_SURCOS = 1.20
MAX_SEPARACION_SURCOS = 1.50

MIN_SEPARACION_PLANTAS = 0.20
MAX_SEPARACION_PLANTAS = 0.55

def metros_a_centimetros(valor):
    metros = Decimal(str(valor))

    if not metros.is_finite() or metros <= 0:
        raise ValueError(
            "Las dimensiones deben ser positivas."
        )

    centimetros = metros * 100

    if centimetros != centimetros.to_integral_value():
        raise ValueError(
            "La precisión máxima permitida es de un centímetro."
        )

    return int(centimetros)


def calcular_resolucion(
    largo, ancho, separacion_surcos, separacion_plantas,
    separacion_bloques, margen_perimetral=0
):
    largo_cm = metros_a_centimetros(largo)
    ancho_cm = metros_a_centimetros(ancho)
    metros_a_centimetros(separacion_surcos)
    metros_a_centimetros(separacion_plantas)

    if not isfinite(separacion_bloques) or separacion_bloques < 0:
        raise ValueError("Separación de bloques inválida.")
    if not isfinite(margen_perimetral) or margen_perimetral < 0:
        raise ValueError("Margen perimetral inválido.")
    if separacion_bloques > 0:
        metros_a_centimetros(separacion_bloques)
    if margen_perimetral > 0:
        metros_a_centimetros(margen_perimetral)

    if largo_cm * ancho_cm > MAX_SUPERFICIE_M2 * 10_000:
        raise ValueError("La superficie máxima permitida es de una hectárea.")

    for resolucion in RESOLUCIONES:
        resolucion_cm = metros_a_centimetros(resolucion)
        filas = largo_cm // resolucion_cm
        columnas = ancho_cm // resolucion_cm
        if filas > 0 and columnas > 0 and filas * columnas <= MAX_CELDAS:
            return resolucion

    raise ValueError("No se pudo generar una cuadrícula con una resolución adecuada.")


def generar_parcela(
    largo,
    ancho,
    separacion_surcos,
    separacion_plantas,
    separacion_bloques,
    margen_perimetral=0
):
    resolucion = calcular_resolucion(
        largo,
        ancho,
        separacion_surcos,
        separacion_plantas,
        separacion_bloques,
        margen_perimetral
    )

    resolucion_cm = metros_a_centimetros(resolucion)
    largo_cm = metros_a_centimetros(largo)
    ancho_cm = metros_a_centimetros(ancho)

    filas = largo_cm // resolucion_cm
    columnas = ancho_cm // resolucion_cm

    total_celdas = filas * columnas

    if total_celdas > MAX_CELDAS:
        raise ValueError(
            f"La parcela supera el límite de {MAX_CELDAS} celdas."
        )

    matriz = [
        [PASILLO for _ in range(columnas)]
        for _ in range(filas)
    ]

    superficie_m2 = largo_cm * ancho_cm / 10_000
    hectareas = superficie_m2 / 10_000

    return {
        "matriz": matriz,
        "filas": filas,
        "columnas": columnas,
        "resolucion": resolucion,
        "total_celdas": total_celdas,
        "superficie_m2": superficie_m2,
        "hectareas": hectareas
    }

def distribuir_bloques(
    largo,
    ancho,
    bloques_longitudinales,
    bloques_transversales,
    separacion_bloques,
    margen_perimetral
):
    if largo <= 0 or ancho <= 0:
        raise ValueError(
            "Las dimensiones deben ser positivas."
        )

    if (
        type(bloques_longitudinales) is not int
        or type(bloques_transversales) is not int
        or bloques_longitudinales < 1
        or bloques_transversales < 1
    ):
        raise ValueError(
            "La cantidad de bloques debe ser un entero positivo."
        )

    if separacion_bloques < 0 or margen_perimetral < 0:
        raise ValueError(
            "Las separaciones no pueden ser negativas."
        )

    largo_disponible = (
        largo
        - 2 * margen_perimetral
        - (bloques_longitudinales - 1) * separacion_bloques
    )

    ancho_disponible = (
        ancho
        - 2 * margen_perimetral
        - (bloques_transversales - 1) * separacion_bloques
    )

    largo_bloque = largo_disponible / bloques_longitudinales
    ancho_bloque = ancho_disponible / bloques_transversales

    if largo_bloque <= 0 or ancho_bloque < ANCHO_CAMA:
        raise ValueError(
            "Espacio insuficiente para distribuir los bloques."
        )

    bloques = []

    for fila in range(bloques_longitudinales):
        for columna in range(bloques_transversales):

            x = margen_perimetral + columna * (
                ancho_bloque + separacion_bloques
            )

            y = margen_perimetral + fila * (
                largo_bloque + separacion_bloques
            )

            bloque = {
                "id": f"B{len(bloques) + 1}",
                "x": x,
                "y": y,
                "largo": largo_bloque,
                "ancho": ancho_bloque
            }

            bloques.append(bloque)

    return bloques

def generar_cultivos(
    bloques,
    separacion_surcos,
    separacion_plantas
):
    if not isfinite(separacion_surcos) or not isfinite(separacion_plantas):
        raise ValueError("Las separaciones deben ser finitas.")

    if not (
        MIN_SEPARACION_SURCOS
        <= separacion_surcos
        <= MAX_SEPARACION_SURCOS
    ):
        raise ValueError(
            "Separación entre surcos fuera del rango permitido."
        )

    if not (
        MIN_SEPARACION_PLANTAS
        <= separacion_plantas
        <= MAX_SEPARACION_PLANTAS
    ):
        raise ValueError(
            "Separación entre plantas fuera del rango permitido."
        )

    cultivos = []

    for bloque in bloques:

        cantidad_surcos = floor(
            (bloque["ancho"] - ANCHO_CAMA)
            / separacion_surcos
        ) + 1

        cantidad_plantas = floor(
            bloque["largo"] / separacion_plantas
        )

        if cantidad_surcos < 1 or cantidad_plantas < 1:
            raise ValueError(
                f"Espacio insuficiente en {bloque['id']}."
            )

        ancho_ocupado = (
            (cantidad_surcos - 1) * separacion_surcos
            + ANCHO_CAMA
        )

        largo_ocupado = (
            (cantidad_plantas - 1) * separacion_plantas
        )

        inicio_x = (
            bloque["x"]
            + (bloque["ancho"] - ancho_ocupado) / 2
            + ANCHO_CAMA / 2
        )

        inicio_y = (
            bloque["y"]
            + (bloque["largo"] - largo_ocupado) / 2
        )

        surcos = []

        for s in range(cantidad_surcos):

            id_surco = f"{bloque['id']}-S{s + 1}"

            x = inicio_x + s * separacion_surcos

            plantas = []

            for p in range(cantidad_plantas):

                y = inicio_y + p * separacion_plantas

                plantas.append({
                    "id": f"{id_surco}-P{p + 1}",
                    "x": x,
                    "y": y
                })

            surcos.append({
                "id": id_surco,
                "x": x,
                "plantas": plantas
            })

        cultivos.append({
            **bloque,
            "surcos": surcos
        })

    return cultivos

def coordenadas_a_celda(x, y, resolucion):

    if not all(isfinite(v) for v in (x, y, resolucion)):
        raise ValueError("Los valores deben ser finitos.")

    if resolucion <= 0:
        raise ValueError("Resolución inválida.")

    if x < 0 or y < 0:
        raise ValueError("Coordenadas inválidas.")

    escala = Decimal(str(resolucion))

    fila = floor(Decimal(str(y)) / escala)
    columna = floor(Decimal(str(x)) / escala)

    return fila, columna

def marcar_camas_cultivo(parcela, cultivos):

    matriz = parcela["matriz"]
    resolucion = Decimal(str(parcela["resolucion"]))

    filas = parcela["filas"]
    columnas = parcela["columnas"]

    mitad_cama = Decimal(str(ANCHO_CAMA)) / 2

    for bloque in cultivos:

        y_inicio = Decimal(str(bloque["y"]))

        y_fin = (
            y_inicio
            + Decimal(str(bloque["largo"]))
        )

        for surco in bloque["surcos"]:

            x_centro = Decimal(str(surco["x"]))

            x_inicio = x_centro - mitad_cama
            x_fin = x_centro + mitad_cama

            fila_inicio = floor(y_inicio / resolucion)
            fila_fin = ceil(y_fin / resolucion)

            columna_inicio = floor(x_inicio / resolucion)
            columna_fin = ceil(x_fin / resolucion)

            for fila in range(
                max(0, fila_inicio),
                min(filas, fila_fin)
            ):

                for columna in range(
                    max(0, columna_inicio),
                    min(columnas, columna_fin)
                ):

                    matriz[fila][columna] = HILERA_PLANTAS

    return parcela

def buscar_punto_inspeccion(parcela, planta):

    matriz = parcela["matriz"]
    columnas = parcela["columnas"]
    filas = parcela["filas"]
    resolucion = parcela["resolucion"]

    fila, columna = coordenadas_a_celda(
        planta["x"],
        planta["y"],
        resolucion
    )

    if not (0 <= fila < filas and 0 <= columna < columnas):
        raise ValueError("Planta fuera de la parcela.")

    if matriz[fila][columna] != HILERA_PLANTAS:
        raise ValueError("La planta no está dentro de una cama.")

    candidatos = []

    for direccion in (-1, 1):

        nueva_columna = columna + direccion

        while 0 <= nueva_columna < columnas:

            valor = matriz[fila][nueva_columna]

            if valor in (PASILLO, PUNTO_INTERES):

                distancia = abs(
                    nueva_columna - columna
                )

                candidatos.append((
                    distancia,
                    fila,
                    nueva_columna
                ))

                break

            if valor != HILERA_PLANTAS:
                break

            nueva_columna += direccion

    if not candidatos:
        return None

    _, fila_inspeccion, columna_inspeccion = min(candidatos)

    return fila_inspeccion, columna_inspeccion

def asignar_puntos_inspeccion(parcela, seleccionados):

    matriz = parcela["matriz"]

    puntos = []
    sin_acceso = []

    for planta in seleccionados:

        posicion = buscar_punto_inspeccion(
            parcela,
            planta
        )

        if posicion is None:

            sin_acceso.append(planta["id_planta"])

            continue

        fila, columna = posicion

        matriz[fila][columna] = PUNTO_INTERES

        puntos.append({
            "id": planta["id_planta"],
            "id_bloque": planta["id_bloque"],
            "id_surco": planta["id_surco"],
            "posicion": posicion,
            "prioridad": planta.get("prioridad", "baja")
        })

    return {
        "puntos": puntos,
        "sin_acceso": sin_acceso
    }

inicio = (0, 0)
destino = (4, 4)