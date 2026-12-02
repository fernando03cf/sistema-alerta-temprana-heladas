"""
APLICACIÓN PRINCIPAL - Sistema de alerta temprana de heladas

Paradigma: multiparadigma (Unidad 3 del curso).
Une en un solo programa:
  - Orientado a objetos: clases Parcela, Cultivo (con herencia) y Lectura.
  - Funcional: los cálculos vienen del módulo funcional/indicadores.py.
  - Estructurado: menú, condicionales, bucles, input() y print().
  - Ciencia de datos: numpy y pandas para las estadísticas generales.

Ejecutar desde la carpeta principal del proyecto:
    python main.py
"""

from funcional import indicadores
from multiparadigma import datos, estadisticas, reglas
from multiparadigma.modelos import Lectura, Parcela, crear_cultivo


class Cancelado(Exception):
    """Se usa cuando el usuario escribe 'cancelar' en medio de un registro."""


# ---------------------------------------------------------------------------
# Funciones para pedir datos al usuario
# ---------------------------------------------------------------------------

def pedir(mensaje, validador):
    """
    Pide un dato por teclado hasta que sea válido.
    `validador` es una función que recibe el texto y devuelve el valor
    o lanza ValueError si el dato no es válido.
    """
    while True:
        texto = input(f"{mensaje} (o 'cancelar'): ").strip()
        if texto.lower() == "cancelar":
            raise Cancelado()
        try:
            return validador(texto)
        except ValueError as error:
            print(f"  ✗ {error}")


def validar_nombre(texto):
    nombre = texto.strip().lower().replace(" ", "_")
    if nombre == "":
        raise ValueError("El nombre no puede estar vacío.")
    return nombre


def pedir_parcela(parcelas):
    """Muestra las parcelas y pide que el usuario elija una por su nombre."""
    if len(parcelas) == 0:
        print("  Todavía no hay parcelas registradas.")
        return None
    print("  Parcelas registradas: " + ", ".join(parcelas.keys()))

    def validar(texto):
        nombre = validar_nombre(texto)
        if nombre not in parcelas:
            raise ValueError("Esa parcela no existe.")
        return nombre

    return parcelas[pedir("  Nombre de la parcela", validar)]


def mostrar_titulo(texto):
    print("\n" + "=" * 60)
    print(texto)
    print("=" * 60)


# ---------------------------------------------------------------------------
# Opciones del menú
# ---------------------------------------------------------------------------

def registrar_parcela(parcelas, previsiones):
    """RF01: registrar una parcela con su cultivo y etapa."""
    mostrar_titulo("REGISTRAR PARCELA")

    def validar_nombre_nuevo(texto):
        nombre = validar_nombre(texto)
        if nombre in parcelas:
            raise ValueError("Ya existe una parcela con ese nombre.")
        return nombre

    nombre = pedir("  Nombre de la parcela (ejemplo: papa norte)", validar_nombre_nuevo)
    cultivo = pedir(f"  Cultivo ({', '.join(reglas.CULTIVOS_VALIDOS)})",
                    lambda t: reglas.validar_opcion(t, reglas.CULTIVOS_VALIDOS, "Cultivo"))
    etapa = pedir(f"  Etapa ({', '.join(reglas.ETAPAS_VALIDAS)})",
                  lambda t: reglas.validar_opcion(t, reglas.ETAPAS_VALIDAS, "Etapa"))

    parcelas[nombre] = Parcela(nombre, crear_cultivo(cultivo, etapa))
    datos.guardar_datos(parcelas, previsiones)
    print(f"  ✓ Parcela '{nombre}' registrada: {parcelas[nombre].cultivo}.")


def registrar_lectura(parcelas, previsiones):
    """RF02 y RF03: registrar una lectura diaria validando los datos."""
    mostrar_titulo("REGISTRAR LECTURA DIARIA")
    parcela = pedir_parcela(parcelas)
    if parcela is None:
        return

    def validar_fecha_nueva(texto):
        fecha = reglas.validar_fecha(texto)
        if parcela.tiene_fecha(fecha):
            raise ValueError("Ya hay una lectura de esa fecha en esta parcela.")
        return fecha

    fecha = pedir("  Fecha (AAAA-MM-DD)", validar_fecha_nueva)
    minima = pedir("  Temperatura mínima (°C)", reglas.validar_temperatura)

    def validar_maxima(texto):
        maxima = reglas.validar_temperatura(texto)
        reglas.validar_minima_maxima(minima, maxima)
        return maxima

    maxima = pedir("  Temperatura máxima (°C)", validar_maxima)
    nubosidad = pedir(f"  Nubosidad ({', '.join(reglas.NUBOSIDAD_VALIDA)})",
                      lambda t: reglas.validar_opcion(t, reglas.NUBOSIDAD_VALIDA, "Nubosidad"))
    viento = pedir(f"  Viento ({', '.join(reglas.VIENTO_VALIDO)})",
                   lambda t: reglas.validar_opcion(t, reglas.VIENTO_VALIDO, "Viento"))

    parcela.agregar_lectura(Lectura(fecha, minima, maxima, nubosidad, viento))
    datos.guardar_datos(parcelas, previsiones)
    print("  ✓ Lectura registrada.")
    if minima <= 0:
        print("  ❄ Ese día hubo helada (mínima de 0 °C o menos).")


def ver_indicadores(parcelas):
    """RF04 y RF05: indicadores de temperatura y días de helada (módulo funcional)."""
    mostrar_titulo("INDICADORES DE TEMPERATURA")
    parcela = pedir_parcela(parcelas)
    if parcela is None:
        return

    resumen = indicadores.resumen(parcela.lecturas_como_diccionarios())
    if resumen is None:
        print("  Esta parcela todavía no tiene lecturas.")
        return

    print(f"\n  Parcela: {parcela}")
    print(f"  Lecturas registradas:           {resumen['cantidad_lecturas']}")
    print(f"  Promedio de mínimas (7 días):   {resumen['promedio_minimas_7_dias']:.1f} °C")
    print(f"  Mínima absoluta:                {resumen['minima_absoluta']:.1f} °C")
    print(f"  Días de helada:                 {resumen['dias_de_helada']}")
    if resumen["fechas_de_helada"]:
        print("  Fechas de helada:               " + ", ".join(resumen["fechas_de_helada"]))
    amplitudes = ", ".join(f"{a:.1f}" for a in resumen["amplitudes"])
    print(f"  Amplitud térmica diaria (°C):   {amplitudes}")


def mostrar_riesgo(parcela, prevision):
    """Calcula y muestra el riesgo y las recomendaciones de una parcela."""
    riesgo = reglas.calcular_riesgo(prevision["minima"], prevision["nubosidad"],
                                    prevision["viento"], parcela.cultivo.etapa)
    print(f"\n  Parcela: {parcela}")
    print(f"  Previsión: mínima {prevision['minima']:.1f} °C, "
          f"cielo {prevision['nubosidad']}, viento {prevision['viento']}")
    print(f"  RIESGO DE HELADA: {riesgo.upper()}")
    print("  Recomendaciones:")
    for accion in reglas.recomendar(riesgo, parcela.cultivo.etapa):
        print(f"    - {accion}")
    return riesgo


def evaluar_riesgo(parcelas, previsiones):
    """RF06 y RF07: evaluar el riesgo de la próxima noche y recomendar."""
    mostrar_titulo("EVALUAR RIESGO DE HELADA PARA ESTA NOCHE")
    parcela = pedir_parcela(parcelas)
    if parcela is None:
        return

    minima = pedir("  Temperatura mínima prevista para la noche (°C)", reglas.validar_temperatura)
    nubosidad = pedir(f"  Nubosidad ({', '.join(reglas.NUBOSIDAD_VALIDA)})",
                      lambda t: reglas.validar_opcion(t, reglas.NUBOSIDAD_VALIDA, "Nubosidad"))
    viento = pedir(f"  Viento ({', '.join(reglas.VIENTO_VALIDO)})",
                   lambda t: reglas.validar_opcion(t, reglas.VIENTO_VALIDO, "Viento"))

    previsiones[parcela.nombre] = {"minima": minima, "nubosidad": nubosidad, "viento": viento}
    datos.guardar_datos(parcelas, previsiones)
    mostrar_riesgo(parcela, previsiones[parcela.nombre])


def listar_riesgo_alto(parcelas, previsiones):
    """RF08: listar las parcelas con riesgo alto."""
    mostrar_titulo("PARCELAS CON RIESGO ALTO")
    evaluadas = [p for p in parcelas.values() if p.nombre in previsiones]
    if len(evaluadas) == 0:
        print("  Aún no se evaluó el riesgo de ninguna parcela (opción 4).")
        return

    en_alto = []
    for parcela in evaluadas:
        prevision = previsiones[parcela.nombre]
        riesgo = reglas.calcular_riesgo(prevision["minima"], prevision["nubosidad"],
                                        prevision["viento"], parcela.cultivo.etapa)
        if riesgo == "alto":
            en_alto.append(parcela)

    if len(en_alto) == 0:
        print("  Ninguna parcela tiene riesgo alto.")
    else:
        for parcela in en_alto:
            print(f"  ⚠ {parcela}")
    sin_evaluar = len(parcelas) - len(evaluadas)
    if sin_evaluar > 0:
        print(f"\n  ({sin_evaluar} parcela(s) sin previsión evaluada.)")


def ver_estadisticas(parcelas):
    """RF09: estadísticas de todas las parcelas con numpy y pandas."""
    mostrar_titulo("ESTADÍSTICAS GENERALES")
    general = estadisticas.estadisticas_generales(parcelas)
    if general is None:
        print("  Todavía no hay lecturas registradas.")
        return

    print(f"  Lecturas en total:           {general['lecturas']}")
    print(f"  Mínima general:              {general['minima_general']:.1f} °C")
    print(f"  Promedio de mínimas:         {general['promedio_minimas']:.1f} °C")
    print(f"  Días de helada (total):      {general['dias_de_helada']}")
    print("\n  Resumen por parcela:\n")
    tabla = estadisticas.resumen_por_parcela(parcelas)
    print("    " + tabla.to_string().replace("\n", "\n    "))


def consultar_parcela(parcelas, previsiones):
    """RF10: situación completa de una parcela."""
    mostrar_titulo("CONSULTAR PARCELA")
    parcela = pedir_parcela(parcelas)
    if parcela is None:
        return

    print(f"\n  Parcela: {parcela}")
    ultimas = indicadores.ordenar_por_fecha(parcela.lecturas_como_diccionarios())[-3:]
    if len(ultimas) == 0:
        print("  Sin lecturas registradas.")
    else:
        print("  Últimas lecturas:")
        for lectura in ultimas:
            print(f"    {lectura['fecha']}: mín {lectura['minima']:.1f} °C, "
                  f"máx {lectura['maxima']:.1f} °C, {lectura['nubosidad']}, "
                  f"viento {lectura['viento']}")
    if parcela.nombre in previsiones:
        mostrar_riesgo(parcela, previsiones[parcela.nombre])
    else:
        print("  Aún no se evaluó el riesgo de esta noche (opción 4).")


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------

MENU = """
============================================================
  SISTEMA DE ALERTA TEMPRANA DE HELADAS
============================================================
  1. Registrar parcela
  2. Registrar lectura diaria
  3. Ver indicadores de una parcela
  4. Evaluar riesgo de helada para esta noche
  5. Listar parcelas con riesgo alto
  6. Estadísticas generales
  7. Consultar una parcela
  0. Salir
"""


def main():
    parcelas, previsiones = datos.cargar_datos()
    print(f"Datos cargados: {len(parcelas)} parcela(s).")

    while True:
        print(MENU)
        opcion = input("Elige una opción: ").strip()
        try:
            if opcion == "1":
                registrar_parcela(parcelas, previsiones)
            elif opcion == "2":
                registrar_lectura(parcelas, previsiones)
            elif opcion == "3":
                ver_indicadores(parcelas)
            elif opcion == "4":
                evaluar_riesgo(parcelas, previsiones)
            elif opcion == "5":
                listar_riesgo_alto(parcelas, previsiones)
            elif opcion == "6":
                ver_estadisticas(parcelas)
            elif opcion == "7":
                consultar_parcela(parcelas, previsiones)
            elif opcion == "0":
                print("Hasta pronto. ¡Que no hiele esta noche!")
                break
            else:
                print("Opción no válida. Elige un número del menú.")
        except Cancelado:
            print("  Operación cancelada.")
        except ValueError as error:
            print(f"  ✗ {error}")


if __name__ == "__main__":
    main()
