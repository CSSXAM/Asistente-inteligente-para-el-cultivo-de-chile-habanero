PESOS_PRIORIDAD = {
    "alta": 3,
    "media": 2,
    "baja": 1
}


def seleccionar_indices(total, cantidad):

    if type(total) is not int or type(cantidad) is not int:
        raise ValueError(
            "Los valores deben ser números enteros."
        )

    if total < 1:
        raise ValueError(
            "Debe existir al menos un elemento."
        )

    if cantidad < 1 or cantidad > total:
        raise ValueError(
            "Cantidad de elementos a seleccionar inválida."
        )

    if cantidad == 1:
        return [(total - 1) // 2]

    indices = []

    for i in range(cantidad):

        indice = round(
            i * (total - 1) / (cantidad - 1)
        )

        indices.append(indice)

    return indices


def seleccionar_cultivos(
    cultivos,
    plantas_por_surco,
    prioridades=None
):

    if not cultivos:
        raise ValueError(
            "No existen bloques de cultivo."
        )

    prioridades = prioridades or {}

    if not prioridades:
        raise ValueError(
            "Debes priorizar al menos un surco."
        )

    if type(plantas_por_surco) is not int or plantas_por_surco < 1:
        raise ValueError(
            "La cantidad de plantas debe ser un entero positivo."
        )

    ids_surcos = {
        surco["id"]
        for bloque in cultivos
        for surco in bloque["surcos"]
    }

    for id_surco, prioridad in prioridades.items():

        if id_surco not in ids_surcos:
            raise ValueError(
                f"Surco inexistente: {id_surco}"
            )

        if prioridad not in PESOS_PRIORIDAD:
            raise ValueError(
                f"Prioridad inválida en {id_surco}."
            )

    seleccionados = []

    for bloque in cultivos:

        for surco in bloque["surcos"]:

            id_surco = surco["id"]

            # Ignorar surcos sin prioridad.
            if id_surco not in prioridades:
                continue

            prioridad = prioridades[id_surco]

            plantas = surco["plantas"]

            if plantas_por_surco > len(plantas):
                raise ValueError(
                    f"El surco {id_surco} solamente "
                    f"contiene {len(plantas)} plantas."
                )

            indices_plantas = seleccionar_indices(
                len(plantas),
                plantas_por_surco
            )

            for indice in indices_plantas:

                planta = plantas[indice]

                seleccionados.append({
                    "id_bloque": bloque["id"],
                    "id_surco": id_surco,
                    "id_planta": planta["id"],
                    "x": planta["x"],
                    "y": planta["y"],
                    "prioridad": prioridad
                })

    return seleccionados