"""
Reglas de validación y de riesgo de helada (versión en Python).

Estas son las mismas reglas que se escriben de forma declarativa en
logico/heladas.pl. Aquí se programan con if / elif (estilo imperativo)
para poder usarlas dentro de la aplicación y comparar ambos paradigmas.
"""

from datetime import datetime

CULTIVOS_VALIDOS = ("papa", "haba", "quinua", "cebada")
ETAPAS_VALIDAS = ("siembra", "crecimiento", "floracion")
NUBOSIDAD_VALIDA = ("despejado", "parcial", "nublado")
VIENTO_VALIDO = ("calma", "ligero", "fuerte")

TEMP_MINIMA_PERMITIDA = -20
TEMP_MAXIMA_PERMITIDA = 40

RECOMENDACIONES = {
    "alto": [
        "Cubrir el cultivo con paja o plástico antes del anochecer",
        "Regar ligeramente por la tarde",
        "Vigilar la parcela durante la madrugada",
    ],
    "medio": [
        "Tener listo el material para cubrir el cultivo",
        "Revisar la temperatura al atardecer",
    ],
    "bajo": [
        "No se requiere protección; seguir monitoreando",
    ],
}

AVISO_FLORACION = "Prioridad: la floración es la etapa más sensible al frío"


# ---------------------------------------------------------------------------
# Validaciones (RF03)
# ---------------------------------------------------------------------------

def validar_fecha(texto):
    """Devuelve la fecha como texto AAAA-MM-DD o lanza ValueError."""
    try:
        return datetime.strptime(texto.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError("La fecha debe tener el formato AAAA-MM-DD (ejemplo: 2026-11-15).")


def validar_temperatura(texto):
    """Convierte el texto a número y verifica el rango permitido."""
    try:
        valor = float(texto.replace(",", "."))
    except ValueError:
        raise ValueError("La temperatura debe ser un número (ejemplo: -1.5).")
    if valor < TEMP_MINIMA_PERMITIDA or valor > TEMP_MAXIMA_PERMITIDA:
        raise ValueError(
            f"La temperatura debe estar entre {TEMP_MINIMA_PERMITIDA} y "
            f"{TEMP_MAXIMA_PERMITIDA} °C."
        )
    return valor


def validar_opcion(texto, opciones, nombre):
    """Verifica que el texto sea una de las opciones permitidas."""
    valor = texto.strip().lower()
    if valor not in opciones:
        raise ValueError(f"{nombre} no válido. Opciones: {', '.join(opciones)}.")
    return valor


def validar_minima_maxima(minima, maxima):
    """La mínima no puede ser mayor que la máxima."""
    if minima > maxima:
        raise ValueError("La temperatura mínima no puede ser mayor que la máxima.")


# ---------------------------------------------------------------------------
# Reglas de riesgo (RF06)
# ---------------------------------------------------------------------------

def riesgo_base(minima_prevista, nubosidad, viento):
    """Riesgo según la mínima prevista, la nubosidad y el viento."""
    despejado_y_calma = nubosidad == "despejado" and viento == "calma"

    if minima_prevista <= 0:
        return "alto"
    elif minima_prevista <= 2 and despejado_y_calma:
        return "alto"
    elif minima_prevista <= 2:
        return "medio"
    elif minima_prevista <= 4 and despejado_y_calma:
        return "medio"
    else:
        return "bajo"


def calcular_riesgo(minima_prevista, nubosidad, viento, etapa):
    """Riesgo final: en floración, un riesgo medio sube a alto."""
    riesgo = riesgo_base(minima_prevista, nubosidad, viento)
    if etapa == "floracion" and riesgo == "medio":
        riesgo = "alto"
    return riesgo


# ---------------------------------------------------------------------------
# Recomendaciones (RF07)
# ---------------------------------------------------------------------------

def recomendar(riesgo, etapa):
    """Lista de acciones según el riesgo y la etapa del cultivo."""
    acciones = list(RECOMENDACIONES[riesgo])
    if etapa == "floracion" and riesgo != "bajo":
        acciones.append(AVISO_FLORACION)
    return acciones
