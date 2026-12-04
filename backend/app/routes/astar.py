from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.modules.astar.grid import (
    PASILLO,
    OBSTACULO_FIJO,
    OBSTACULO_TEMPORAL,
    generar_parcela,
    distribuir_bloques,
    generar_cultivos,
    marcar_camas_cultivo,
    asignar_puntos_inspeccion
)

from app.modules.astar.sampling import (
    seleccionar_cultivos
)

from app.modules.astar.metric_closure import (
    planificar_inspeccion
)


router = APIRouter(
    prefix="/api/astar",
    tags=["A*"]
)


MAX_OBJETIVOS = 18
FACTOR_PRIORIDAD = 0.1


# ==========================================
# MODELOS DE SOLICITUD
# ==========================================

class SolicitudParcela(BaseModel):

    largo: float = Field(gt=0)
    ancho: float = Field(gt=0)

    separacion_surcos: float = Field(
        default=1.5, ge=1.2, le=1.5
    )

    separacion_plantas: float = Field(
        default=0.5, ge=0.2, le=0.55
    )

    separacion_bloques: float = Field(
        default=1.5, ge=0
    )

    margen_perimetral: float = Field(
        default=1.5, ge=0
    )

    bloques_longitudinales: int = Field(
        default=3, ge=1
    )

    bloques_transversales: int = Field(
        default=3, ge=1
    )


class Obstaculo(BaseModel):

    posicion: tuple[int, int]

    tipo: Literal["fijo", "temporal"]


class SolicitudRuta(SolicitudParcela):

    inicio: tuple[int, int] = (0, 0)

    plantas_por_surco: int = Field(
        default=2, ge=1
    )

    prioridades: dict[
        str,
        Literal["alta", "media", "baja"]
    ] = Field(default_factory=dict)

    obstaculos: list[Obstaculo] = Field(
        default_factory=list
    )


# ==========================================
# GENERACIÓN DE PARCELA
# ==========================================

def construir_parcela(datos):

    parcela = generar_parcela(
        datos.largo,
        datos.ancho,
        datos.separacion_surcos,
        datos.separacion_plantas,
        datos.separacion_bloques,
        datos.margen_perimetral
    )

    bloques = distribuir_bloques(
        datos.largo,
        datos.ancho,
        datos.bloques_longitudinales,
        datos.bloques_transversales,
        datos.separacion_bloques,
        datos.margen_perimetral
    )

    cultivos = generar_cultivos(
        bloques,
        datos.separacion_surcos,
        datos.separacion_plantas
    )

    parcela = marcar_camas_cultivo(
        parcela,
        cultivos
    )

    return parcela, cultivos


# ==========================================
# VALIDACIÓN DE POSICIONES
# ==========================================

def validar_posicion(parcela, posicion):

    fila, columna = posicion

    if not (
        0 <= fila < parcela["filas"]
        and 0 <= columna < parcela["columnas"]
    ):

        raise ValueError(
            f"Posición fuera de la parcela: {posicion}"
        )


# ==========================================
# ASIGNACIÓN DE OBSTÁCULOS
# ==========================================

def asignar_obstaculos(parcela, obstaculos):

    matriz = parcela["matriz"]

    for obstaculo in obstaculos:

        validar_posicion(
            parcela,
            obstaculo.posicion
        )

        fila, columna = obstaculo.posicion

        if matriz[fila][columna] != PASILLO:

            raise ValueError(
                "Los obstáculos deben colocarse "
                "sobre pasillos disponibles."
            )

        matriz[fila][columna] = (
            OBSTACULO_FIJO
            if obstaculo.tipo == "fijo"
            else OBSTACULO_TEMPORAL
        )


# ==========================================
# INFORMACIÓN DE CULTIVOS
# ==========================================

def obtener_totales(cultivos):

    total_surcos = sum(
        len(bloque["surcos"])
        for bloque in cultivos
    )

    total_plantas = sum(
        len(surco["plantas"])
        for bloque in cultivos
        for surco in bloque["surcos"]
    )

    return {
        "total_bloques": len(cultivos),
        "total_surcos": total_surcos,
        "total_plantas": total_plantas
    }


# ==========================================
# ENDPOINT: GENERAR PARCELA
# ==========================================

@router.post("/parcela")
def crear_parcela(datos: SolicitudParcela):

    try:

        parcela, cultivos = construir_parcela(
            datos
        )

        return {
            "mensaje": "Parcela generada correctamente",
            "parcela": parcela,
            "cultivos": cultivos,
            **obtener_totales(cultivos)
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ==========================================
# ENDPOINT: CALCULAR RUTA
# ==========================================

@router.post("/ruta")
def calcular_ruta(datos: SolicitudRuta):

    try:

        # Comprobar que existan surcos priorizados.

        if not datos.prioridades:

            raise ValueError(
                "Debes priorizar al menos un surco."
            )

        # Calcular objetivos únicamente a partir
        # de los surcos seleccionados.

        cantidad_surcos = len(datos.prioridades)

        cantidad_objetivos = (
            cantidad_surcos
            * datos.plantas_por_surco
        )

        if cantidad_objetivos > MAX_OBJETIVOS:

            raise ValueError(
                f"Seleccionaste {cantidad_objetivos} plantas. "
                f"El máximo permitido es de "
                f"{MAX_OBJETIVOS} objetivos."
            )

        # Construir la parcela.

        parcela, cultivos = construir_parcela(
            datos
        )

        matriz = parcela["matriz"]

        # Colocar obstáculos adicionales, si existen.

        asignar_obstaculos(
            parcela,
            datos.obstaculos
        )

        # Validar punto de inicio.

        validar_posicion(
            parcela,
            datos.inicio
        )

        fila, columna = datos.inicio

        if matriz[fila][columna] != PASILLO:

            raise ValueError(
                "El inicio debe estar sobre un pasillo."
            )

        # Seleccionar exclusivamente las plantas
        # de los surcos priorizados.

        seleccionados = seleccionar_cultivos(
            cultivos,
            datos.plantas_por_surco,
            datos.prioridades
        )

        # Asignar puntos de inspección.

        asignacion = asignar_puntos_inspeccion(
            parcela,
            seleccionados
        )

        if asignacion["sin_acceso"]:

            raise ValueError(
                "Existen plantas sin acceso: "
                f"{asignacion['sin_acceso']}"
            )

        puntos = asignacion["puntos"]

        objetivos = [
            punto["posicion"]
            for punto in puntos
        ]

        if len(set(objetivos)) != len(objetivos):

            raise ValueError(
                "Existen plantas cuyos puntos de inspección "
                "coinciden en una misma celda. "
                "Reduce la cantidad de plantas seleccionadas."
            )

        # Obtener prioridades de los puntos.

        prioridades_puntos = {
            punto["posicion"]: punto["prioridad"]
            for punto in puntos
        }

        # Ejecutar planificador A*.

        resultado = planificar_inspeccion(
            matriz,
            datos.inicio,
            objetivos,
            prioridades=prioridades_puntos,
            factor_prioridad=FACTOR_PRIORIDAD
        )

        if resultado is None:

            raise ValueError(
                "No existe una ruta de inspección."
            )

        # Ordenar puntos según su visita.

        puntos_por_posicion = {
            punto["posicion"]: punto
            for punto in puntos
        }

        puntos_visitados = [
            puntos_por_posicion[posicion]
            for posicion
            in resultado["objetivos_visitados"]
        ]

        # Calcular distancia física.

        distancia_metros = round(
            resultado["movimientos"]
            * parcela["resolucion"],
            2
        )

        # Información sobre las prioridades.

        resumen_prioridades = {
            prioridad: sum(
                valor == prioridad
                for valor in datos.prioridades.values()
            )
            for prioridad in ("alta", "media", "baja")
        }

        return {
            "mensaje": "Ruta calculada correctamente",
            "parcela": parcela,
            "cultivos": cultivos,
            "plantas_seleccionadas": seleccionados,
            "puntos_inspeccion": puntos,
            "puntos_visitados": puntos_visitados,
            "puntos_inaccesibles": [],
            "surcos_priorizados": cantidad_surcos,
            "cantidad_objetivos": cantidad_objetivos,
            "resumen_prioridades": resumen_prioridades,
            "distancia_metros": distancia_metros,
            "costo": resultado["costo_ponderado"],
            **obtener_totales(cultivos),
            **resultado
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )