# Sistema de alerta temprana de heladas para pequeños agricultores altoandinos

Proyecto final del curso **Lenguajes de Programación** (UTP, 2026 - Ciclo 2 Agosto).

Las heladas (temperaturas de 0 °C o menos) destruyen cultivos como la papa, la haba, la quinua y la cebada.
Este sistema registra las temperaturas de cada parcela, calcula indicadores, determina el **riesgo de helada
para la próxima noche** (bajo, medio o alto) y **recomienda acciones de protección** según el cultivo y su etapa.

El mismo problema se resuelve con **tres paradigmas** para comparar sus ventajas y limitaciones:

| Paradigma | Lenguaje | Carpeta | Qué resuelve |
| --- | --- | --- | --- |
| Funcional | Python | `funcional/` | Indicadores: promedio de 7 días, mínima absoluta, amplitud térmica, días de helada |
| Lógico | Prolog (SWI-Prolog) | `logico/` | Reglas de riesgo y recomendaciones, con consultas |
| Multiparadigma | Python | `multiparadigma/` | Aplicación completa con menú, clases, validación, CSV, numpy y pandas |

## Estructura

```
alerta-heladas/
├── main.py                      # Punto de entrada de la aplicación
├── pruebas.py                   # Pruebas automáticas
├── requirements.txt             # numpy y pandas
├── datos/                       # Datos de ejemplo (CSV)
│   ├── parcelas.csv
│   ├── lecturas.csv
│   └── previsiones.csv
├── funcional/
│   └── indicadores.py           # Funciones puras, lambda, map, filter, reduce
├── logico/
│   └── heladas.pl               # Hechos, reglas, corte, listas, consultas
└── multiparadigma/
    ├── app.py                   # Menú y programa principal
    ├── modelos.py               # Clases Parcela, Lectura, Cultivo (+ herencia)
    ├── reglas.py                # Validaciones, riesgo, recomendaciones
    ├── datos.py                 # Lectura y escritura de CSV con pandas
    └── estadisticas.py          # Estadísticas con numpy y pandas
```

## Cómo ejecutarlo

### 1. Aplicación en Python (módulos funcional y multiparadigma)

Requiere Python 3.9 o superior.

```bash
pip install -r requirements.txt
python main.py
```

Se abre un menú. Los datos de ejemplo ya incluyen 4 parcelas con 10 días de lecturas cada una:

```
1. Registrar parcela
2. Registrar lectura diaria
3. Ver indicadores de una parcela
4. Evaluar riesgo de helada para esta noche
5. Listar parcelas con riesgo alto
6. Estadísticas generales
7. Consultar una parcela
0. Salir
```

Prueba rápida: elige la opción `3` y escribe `papa_norte`; luego la opción `5` para ver las parcelas con riesgo alto.
En cualquier pregunta puedes escribir `cancelar` para volver al menú.

### 2. Módulo lógico (Prolog)

Instala [SWI-Prolog](https://www.swi-prolog.org/Download.html) y, desde la carpeta del proyecto:

```bash
swipl logico/heladas.pl
```

Consultas de ejemplo (escríbelas con el punto final; con `;` se piden más respuestas):

```prolog
?- riesgo(papa_norte, R).                  % R = alto
?- riesgo(haba_sur, R).                    % R = medio
?- riesgo(P, alto).                        % P = papa_norte ; P = quinua_alta
?- recomendacion_parcela(papa_norte, A).   % varias recomendaciones
?- reporte(R).                             % riesgo de todas las parcelas
```

Para salir de Prolog: `halt.`

### 3. Pruebas

```bash
python pruebas.py
```

## Reglas de riesgo

Se evalúan en este orden, con la **temperatura mínima prevista** para la noche:

1. **Alto:** mínima de 0 °C o menos, o de 2 °C o menos con cielo despejado y viento en calma.
2. **Medio:** mínima de 2 °C o menos, o de 4 °C o menos con cielo despejado y viento en calma.
3. **Bajo:** cualquier otro caso.
4. Si el cultivo está en **floración**, un riesgo medio sube a alto.

Las mismas reglas están escritas en `multiparadigma/reglas.py` (con `if/elif`) y en `logico/heladas.pl`
(con reglas y corte), lo que permite comparar ambos estilos. Los umbrales son una propuesta y pueden
ajustarse con ayuda de un técnico agropecuario. Las recomendaciones son referenciales.

## Cómo se aplica cada paradigma

**Funcional** (`funcional/indicadores.py`): cada cálculo es una función pura que recibe una lista de lecturas
y devuelve un resultado nuevo sin modificarla. Se usan `lambda`, funciones como parámetros
(`seleccionar(lecturas, criterio)`) y las funciones de orden superior `map`, `filter` y `reduce`.

**Lógico** (`logico/heladas.pl`): los datos son hechos (`parcela/3`, `prevision/4`), las reglas expresan el
conocimiento ("si la mínima es 2 °C o menos y el cielo está despejado... entonces el riesgo es alto") y las
consultas con variables usan unificación y resolución. El corte `!` controla la ejecución, `riesgos_de/2`
recorre una lista con recursión, y `recomendacion_parcela/2` muestra el indeterminismo (varias respuestas).

**Multiparadigma** (`multiparadigma/`): un solo programa que combina estilos. Usa variables, `input()`,
`print()`, condicionales y bucles, listas, tuplas y diccionarios, funciones, módulos, clases con herencia
(`Papa`, `Haba`, `Quinua` y `Cebada` heredan de `Cultivo`), el módulo funcional para calcular, y `numpy` y
`pandas` para leer los CSV y calcular estadísticas.

## Requerimientos funcionales cubiertos

| Código | Dónde se cumple |
| --- | --- |
| RF01 Registrar parcelas | Menú 1 |
| RF02 y RF03 Registrar y validar lecturas | Menú 2, `reglas.py` |
| RF04 y RF05 Indicadores y días de helada | Menú 3, `funcional/indicadores.py` |
| RF06 y RF07 Riesgo y recomendaciones | Menú 4, `reglas.py`, `logico/heladas.pl` |
| RF08 Parcelas con riesgo alto | Menú 5, consulta `riesgo(P, alto)` en Prolog |
| RF09 Estadísticas generales | Menú 6, `estadisticas.py` |
| RF10 Consultar una parcela | Menú 7 |

## Integrante
Fernando Carrasco

Modalidad: Trabajo individual.
Curso: Lenguajes de Programación.
