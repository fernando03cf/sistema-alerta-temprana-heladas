"""
Clases del sistema (programación orientada a objetos).

Se usa herencia: Papa, Haba, Quinua y Cebada heredan de Cultivo.
"""


class Cultivo:
    """Clase base de los cultivos."""

    nombre = "cultivo"
    etapa_sensible = "floracion"

    def __init__(self, etapa):
        self.etapa = etapa

    def es_sensible(self):
        """True si el cultivo está en su etapa más sensible al frío."""
        return self.etapa == self.etapa_sensible

    def __str__(self):
        return f"{self.nombre} ({self.etapa})"


class Papa(Cultivo):
    nombre = "papa"


class Haba(Cultivo):
    nombre = "haba"


class Quinua(Cultivo):
    nombre = "quinua"


class Cebada(Cultivo):
    nombre = "cebada"


# Diccionario para crear el cultivo correcto a partir de su nombre.
TIPOS_DE_CULTIVO = {
    "papa": Papa,
    "haba": Haba,
    "quinua": Quinua,
    "cebada": Cebada,
}


def crear_cultivo(nombre, etapa):
    """Devuelve un objeto Papa, Haba, Quinua o Cebada según el nombre."""
    return TIPOS_DE_CULTIVO[nombre](etapa)


class Lectura:
    """Lectura diaria de una parcela."""

    def __init__(self, fecha, minima, maxima, nubosidad, viento):
        self.fecha = fecha
        self.minima = minima
        self.maxima = maxima
        self.nubosidad = nubosidad
        self.viento = viento

    def como_diccionario(self):
        """Formato que usa el módulo funcional."""
        return {
            "fecha": self.fecha,
            "minima": self.minima,
            "maxima": self.maxima,
            "nubosidad": self.nubosidad,
            "viento": self.viento,
        }


class Parcela:
    """Parcela de un agricultor: tiene un cultivo y su historial de lecturas."""

    def __init__(self, nombre, cultivo):
        self.nombre = nombre
        self.cultivo = cultivo
        self.lecturas = []

    def tiene_fecha(self, fecha):
        return any(lectura.fecha == fecha for lectura in self.lecturas)

    def agregar_lectura(self, lectura):
        if self.tiene_fecha(lectura.fecha):
            raise ValueError(f"La parcela {self.nombre} ya tiene una lectura el {lectura.fecha}.")
        self.lecturas.append(lectura)

    def lecturas_como_diccionarios(self):
        return [lectura.como_diccionario() for lectura in self.lecturas]

    def __str__(self):
        return f"{self.nombre}: {self.cultivo}"
