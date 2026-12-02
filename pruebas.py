"""
Pruebas sencillas del sistema. Ejecutar con:  python pruebas.py
Si todo está bien, al final se imprime "Todas las pruebas pasaron".
"""

from funcional import indicadores
from multiparadigma import datos, estadisticas, reglas
from multiparadigma.modelos import Haba, Papa, crear_cultivo


def casi_igual(a, b, tolerancia=0.001):
    return abs(a - b) < tolerancia


def prueba_funcional():
    lecturas = [
        {"fecha": "2026-11-03", "minima": -1.5, "maxima": 10.0, "nubosidad": "despejado", "viento": "calma"},
        {"fecha": "2026-11-01", "minima": 2.0, "maxima": 14.0, "nubosidad": "parcial", "viento": "ligero"},
        {"fecha": "2026-11-02", "minima": 0.0, "maxima": 12.0, "nubosidad": "despejado", "viento": "calma"},
    ]
    copia = list(lecturas)

    assert indicadores.suma([1, 2, 3]) == 6
    assert indicadores.promedio([2, 4]) == 3
    assert indicadores.promedio([]) is None
    assert indicadores.minima_absoluta([3, -1, 2]) == -1
    assert indicadores.minima_absoluta([]) is None
    assert indicadores.amplitudes(indicadores.ordenar_por_fecha(lecturas)) == [12.0, 12.0, 11.5]
    assert indicadores.cantidad_dias_de_helada(lecturas) == 2
    assert indicadores.fechas_de_helada(lecturas) == ["2026-11-02", "2026-11-03"]
    assert casi_igual(indicadores.promedio_minimas_ultimos_dias(lecturas, 2), -0.75)
    assert indicadores.seleccionar(lecturas, lambda l: l["viento"] == "ligero") == [lecturas[1]]
    assert indicadores.resumen([]) is None
    # Valores inmutables: las funciones no modifican la lista original
    assert lecturas == copia
    print("  ✓ módulo funcional")


def prueba_reglas():
    # (mínima, nubosidad, viento, etapa, riesgo esperado)
    casos = [
        (-1, "nublado", "fuerte", "crecimiento", "alto"),
        (0, "nublado", "ligero", "siembra", "alto"),
        (2, "despejado", "calma", "siembra", "alto"),
        (2, "parcial", "ligero", "crecimiento", "medio"),
        (3, "despejado", "calma", "crecimiento", "medio"),
        (4, "despejado", "calma", "siembra", "medio"),
        (3, "parcial", "ligero", "crecimiento", "bajo"),
        (5, "despejado", "calma", "crecimiento", "bajo"),
        (3, "despejado", "calma", "floracion", "alto"),   # medio sube a alto
        (2, "parcial", "ligero", "floracion", "alto"),    # medio sube a alto
        (6, "nublado", "ligero", "floracion", "bajo"),    # bajo no sube
    ]
    for minima, nubosidad, viento, etapa, esperado in casos:
        obtenido = reglas.calcular_riesgo(minima, nubosidad, viento, etapa)
        assert obtenido == esperado, (minima, nubosidad, viento, etapa, obtenido, esperado)

    assert reglas.AVISO_FLORACION in reglas.recomendar("alto", "floracion")
    assert reglas.AVISO_FLORACION not in reglas.recomendar("alto", "siembra")
    assert reglas.AVISO_FLORACION not in reglas.recomendar("bajo", "floracion")
    print("  ✓ reglas de riesgo")


def prueba_validaciones():
    assert reglas.validar_fecha("2026-11-15") == "2026-11-15"
    assert reglas.validar_temperatura("-1,5") == -1.5
    assert reglas.validar_opcion("  Despejado ", reglas.NUBOSIDAD_VALIDA, "Nubosidad") == "despejado"

    def falla(funcion, *argumentos):
        try:
            funcion(*argumentos)
        except ValueError:
            return True
        return False

    assert falla(reglas.validar_fecha, "15/11/2026")
    assert falla(reglas.validar_fecha, "2026-13-40")
    assert falla(reglas.validar_temperatura, "abc")
    assert falla(reglas.validar_temperatura, "-50")
    assert falla(reglas.validar_temperatura, "45")
    assert falla(reglas.validar_opcion, "lluvia", reglas.NUBOSIDAD_VALIDA, "Nubosidad")
    assert falla(reglas.validar_minima_maxima, 10, 5)
    print("  ✓ validaciones")


def prueba_modelos():
    cultivo = crear_cultivo("papa", "floracion")
    assert isinstance(cultivo, Papa)
    assert cultivo.es_sensible()
    assert not crear_cultivo("haba", "siembra").es_sensible()
    assert isinstance(crear_cultivo("haba", "siembra"), Haba)
    print("  ✓ clases y herencia")


def prueba_datos_y_estadisticas():
    parcelas, previsiones = datos.cargar_datos()
    assert len(parcelas) == 4
    papa = parcelas["papa_norte"]
    assert len(papa.lecturas) == 10

    resumen = indicadores.resumen(papa.lecturas_como_diccionarios())
    assert resumen["dias_de_helada"] == 4
    assert resumen["fechas_de_helada"] == ["2026-11-03", "2026-11-04", "2026-11-07", "2026-11-10"]
    assert resumen["minima_absoluta"] == -2.0
    assert casi_igual(resumen["promedio_minimas_7_dias"], 4.5 / 7)

    general = estadisticas.estadisticas_generales(parcelas)
    assert general["lecturas"] == 40
    assert general["minima_general"] == -3.0
    tabla = estadisticas.resumen_por_parcela(parcelas)
    assert tabla.loc["papa_norte", "dias_de_helada"] == 4
    assert tabla.loc["quinua_alta", "dias_de_helada"] == 7
    assert tabla.loc["cebada_este", "dias_de_helada"] == 0

    # Riesgos de los datos de ejemplo (iguales a los de logico/heladas.pl)
    esperados = {"papa_norte": "alto", "haba_sur": "medio",
                 "quinua_alta": "alto", "cebada_este": "bajo"}
    for nombre, esperado in esperados.items():
        p = previsiones[nombre]
        obtenido = reglas.calcular_riesgo(p["minima"], p["nubosidad"], p["viento"],
                                          parcelas[nombre].cultivo.etapa)
        assert obtenido == esperado, (nombre, obtenido, esperado)
    print("  ✓ datos CSV y estadísticas")


if __name__ == "__main__":
    print("Ejecutando pruebas...")
    prueba_funcional()
    prueba_reglas()
    prueba_validaciones()
    prueba_modelos()
    prueba_datos_y_estadisticas()
    print("Todas las pruebas pasaron")
