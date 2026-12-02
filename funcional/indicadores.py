"""
MÓDULO FUNCIONAL - Indicadores de temperatura

Paradigma: programación funcional (Unidad 1 del curso).
Características que se aplican:
  - Programas como funciones: cada cálculo es una función.
  - Funciones puras: reciben datos y devuelven un resultado, sin modificar
    la lista original (valores inmutables).
  - Funciones anónimas (lambda).
  - Funciones como parámetros y funciones de orden superior (map, filter, reduce).

Una "lectura" es un diccionario con estas claves:
    {"fecha": "2026-11-01", "minima": -1.5, "maxima": 16.0,
     "nubosidad": "despejado", "viento": "calma"}
"""

from functools import reduce


# ---------------------------------------------------------------------------
# Funciones sobre listas de números
# ---------------------------------------------------------------------------

def suma(valores):
    """Suma una lista de números usando reduce."""
    return reduce(lambda acumulado, x: acumulado + x, valores, 0)


def promedio(valores):
    """Promedio de una lista. Devuelve None si la lista está vacía."""
    if len(valores) == 0:
        return None
    return suma(valores) / len(valores)


def minima_absoluta(valores):
    """Menor valor de la lista, o None si está vacía."""
    if len(valores) == 0:
        return None
    return reduce(lambda menor, x: x if x < menor else menor, valores)


# ---------------------------------------------------------------------------
# Funciones sobre listas de lecturas
# ---------------------------------------------------------------------------

def ordenar_por_fecha(lecturas):
    """Devuelve una lista NUEVA ordenada por fecha (no modifica la original)."""
    return sorted(lecturas, key=lambda lectura: lectura["fecha"])


def minimas(lecturas):
    """Lista de temperaturas mínimas de las lecturas."""
    return list(map(lambda lectura: lectura["minima"], lecturas))


def promedio_minimas_ultimos_dias(lecturas, dias=7):
    """Promedio de las temperaturas mínimas de los últimos `dias` días."""
    recientes = ordenar_por_fecha(lecturas)[-dias:]
    return promedio(minimas(recientes))


def amplitudes(lecturas):
    """Amplitud térmica de cada día (máxima - mínima), usando map."""
    return list(map(lambda lectura: lectura["maxima"] - lectura["minima"], lecturas))


def seleccionar(lecturas, criterio):
    """
    Función de orden superior: recibe OTRA función (criterio) como parámetro
    y devuelve las lecturas que la cumplen.
    """
    return list(filter(criterio, lecturas))


def dias_de_helada(lecturas, umbral=0):
    """Lecturas donde la mínima fue igual o menor al umbral (0 °C por defecto)."""
    return seleccionar(lecturas, lambda lectura: lectura["minima"] <= umbral)


def fechas_de_helada(lecturas, umbral=0):
    """Solo las fechas de los días de helada, ordenadas."""
    return list(map(lambda lectura: lectura["fecha"],
                    ordenar_por_fecha(dias_de_helada(lecturas, umbral))))


def cantidad_dias_de_helada(lecturas, umbral=0):
    """Cantidad de días de helada."""
    return len(dias_de_helada(lecturas, umbral))


def resumen(lecturas):
    """
    Junta todos los indicadores en un diccionario nuevo.
    Devuelve None si no hay lecturas.
    """
    if len(lecturas) == 0:
        return None
    return {
        "cantidad_lecturas": len(lecturas),
        "promedio_minimas_7_dias": promedio_minimas_ultimos_dias(lecturas, 7),
        "minima_absoluta": minima_absoluta(minimas(lecturas)),
        "amplitudes": amplitudes(ordenar_por_fecha(lecturas)),
        "fechas_de_helada": fechas_de_helada(lecturas),
        "dias_de_helada": cantidad_dias_de_helada(lecturas),
    }
