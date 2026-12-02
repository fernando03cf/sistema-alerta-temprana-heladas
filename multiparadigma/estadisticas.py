"""
Estadísticas del historial de todas las parcelas con numpy y pandas.
"""

import numpy as np
import pandas as pd


def tabla_de_lecturas(parcelas):
    """Une las lecturas de todas las parcelas en una sola tabla de pandas."""
    filas = []
    for parcela in parcelas.values():
        for lectura in parcela.lecturas:
            filas.append([parcela.nombre, lectura.fecha, lectura.minima, lectura.maxima])
    return pd.DataFrame(filas, columns=["parcela", "fecha", "minima", "maxima"])


def estadisticas_generales(parcelas):
    """
    Devuelve un diccionario con la mínima general, el promedio de mínimas
    y la cantidad de días de helada. Devuelve None si no hay lecturas.
    """
    tabla = tabla_de_lecturas(parcelas)
    if tabla.empty:
        return None
    return {
        "lecturas": int(len(tabla)),
        "minima_general": float(np.min(tabla["minima"])),
        "promedio_minimas": float(np.mean(tabla["minima"])),
        "dias_de_helada": int((tabla["minima"] <= 0).sum()),
    }


def resumen_por_parcela(parcelas):
    """Tabla con la mínima absoluta, el promedio y los días de helada de cada parcela."""
    tabla = tabla_de_lecturas(parcelas)
    if tabla.empty:
        return None
    tabla["helada"] = tabla["minima"] <= 0
    resumen = tabla.groupby("parcela").agg(
        minima_absoluta=("minima", "min"),
        promedio_minimas=("minima", "mean"),
        dias_de_helada=("helada", "sum"),
    )
    resumen["promedio_minimas"] = resumen["promedio_minimas"].round(1)
    resumen["dias_de_helada"] = resumen["dias_de_helada"].astype(int)
    return resumen
