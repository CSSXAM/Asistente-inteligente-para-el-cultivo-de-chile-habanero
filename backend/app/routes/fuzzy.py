import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from mysql.connector import Error as MySQLError

from ..modules.fuzzy.controller import calcular_riego
from ..modules.fuzzy.variables import RANGOS_ETAPAS, RANGOS_RECOMENDADOS
from ..modules.fuzzy.repository import (
    guardar_recomendacion,
    obtener_historial
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/fuzzy",
    tags=["Lógica difusa"]
)


class SolicitudRiego(BaseModel):
    humedad: float = Field(ge=0, le=100)
    temperatura: float = Field(ge=0, le=40)
    etapa: int = Field(ge=1, le=6, strict=True)


@router.get("/rangos")
def consultar_rangos():
    return {
        etapa: {**rango, "recomendado": RANGOS_RECOMENDADOS[etapa]}
        for etapa, rango in RANGOS_ETAPAS.items()
    }


@router.post("/riego")
def recomendar_riego(datos: SolicitudRiego):
    try:
        resultado = calcular_riego(
            humedad_actual=datos.humedad,
            temperatura_actual=datos.temperatura,
            etapa_actual=datos.etapa
        )

        guardar_recomendacion(resultado)

        return resultado

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except MySQLError:
        logger.exception("Error al guardar la recomendación de riego")

        raise HTTPException(
            status_code=500,
            detail="No fue posible guardar la recomendación de riego."
        )

@router.get("/historial")
def consultar_historial():
    try:
        registros = obtener_historial()

        return registros

    except MySQLError:
        logger.exception("Error al consultar el historial de riego")

        raise HTTPException(
            status_code=500,
            detail="No fue posible consultar el historial de riego."
        )