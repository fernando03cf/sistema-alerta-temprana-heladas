"""
Lectura y escritura de los datos en archivos CSV (con pandas).

Archivos (carpeta datos/):
  parcelas.csv     -> nombre, cultivo, etapa
  lecturas.csv     -> parcela, fecha, minima, maxima, nubosidad, viento
  previsiones.csv  -> parcela, minima_prevista, nubosidad, viento
"""

from pathlib import Path

import pandas as pd

from multiparadigma.modelos import Lectura, Parcela, crear_cultivo

CARPETA_DATOS = Path(__file__).resolve().parent.parent / "datos"

COLUMNAS_PARCELAS = ["nombre", "cultivo", "etapa"]
COLUMNAS_LECTURAS = ["parcela", "fecha", "minima", "maxima", "nubosidad", "viento"]
COLUMNAS_PREVISIONES = ["parcela", "minima_prevista", "nubosidad", "viento"]


def _leer_csv(nombre_archivo, columnas):
    """Lee un CSV; si no existe, devuelve una tabla vacía con esas columnas."""
    ruta = CARPETA_DATOS / nombre_archivo
    if not ruta.exists():
        return pd.DataFrame(columns=columnas)
    return pd.read_csv(ruta)


def cargar_datos():
    """
    Carga los tres archivos y devuelve:
      parcelas    -> diccionario {nombre: Parcela}
      previsiones -> diccionario {nombre: {"minima", "nubosidad", "viento"}}
    """
    tabla_parcelas = _leer_csv("parcelas.csv", COLUMNAS_PARCELAS)
    tabla_lecturas = _leer_csv("lecturas.csv", COLUMNAS_LECTURAS)
    tabla_previsiones = _leer_csv("previsiones.csv", COLUMNAS_PREVISIONES)

    parcelas = {}
    for _, fila in tabla_parcelas.iterrows():
        cultivo = crear_cultivo(fila["cultivo"], fila["etapa"])
        parcelas[fila["nombre"]] = Parcela(fila["nombre"], cultivo)

    for _, fila in tabla_lecturas.iterrows():
        if fila["parcela"] in parcelas:
            lectura = Lectura(
                fila["fecha"],
                float(fila["minima"]),
                float(fila["maxima"]),
                fila["nubosidad"],
                fila["viento"],
            )
            parcelas[fila["parcela"]].lecturas.append(lectura)

    previsiones = {}
    for _, fila in tabla_previsiones.iterrows():
        if fila["parcela"] in parcelas:
            previsiones[fila["parcela"]] = {
                "minima": float(fila["minima_prevista"]),
                "nubosidad": fila["nubosidad"],
                "viento": fila["viento"],
            }

    return parcelas, previsiones


def guardar_datos(parcelas, previsiones):
    """Guarda todo en los archivos CSV."""
    CARPETA_DATOS.mkdir(exist_ok=True)

    filas_parcelas = []
    filas_lecturas = []
    for parcela in parcelas.values():
        filas_parcelas.append([parcela.nombre, parcela.cultivo.nombre, parcela.cultivo.etapa])
        for lectura in parcela.lecturas:
            filas_lecturas.append([parcela.nombre, lectura.fecha, lectura.minima,
                                   lectura.maxima, lectura.nubosidad, lectura.viento])

    filas_previsiones = []
    for nombre, prevision in previsiones.items():
        filas_previsiones.append([nombre, prevision["minima"],
                                  prevision["nubosidad"], prevision["viento"]])

    pd.DataFrame(filas_parcelas, columns=COLUMNAS_PARCELAS).to_csv(
        CARPETA_DATOS / "parcelas.csv", index=False)
    pd.DataFrame(filas_lecturas, columns=COLUMNAS_LECTURAS).to_csv(
        CARPETA_DATOS / "lecturas.csv", index=False)
    pd.DataFrame(filas_previsiones, columns=COLUMNAS_PREVISIONES).to_csv(
        CARPETA_DATOS / "previsiones.csv", index=False)
