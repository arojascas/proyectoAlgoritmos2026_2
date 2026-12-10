# Proyecto de algoritmos 2026-2

Optimización de configuraciones de prompt sobre un simulador de cobertura de reglas. El código consolida la versión de `codigo/referencia/Untitled-1.py` y conserva los códigos iniciales para comparar.

## Estructura

- `codigo/`: simulador, pruebas y script de la celda 4.
- `codigo/referencia/`: versiones iniciales del simulador.
- `informe/`: borrador del informe.
- `resultados/`: CSV de las ejecuciones.
- `resultados/registros/`: salidas de pruebas y verificaciones.
- `resultados/evidencias/`: capturas de la corrida real del oráculo.
- `entrega.json`: archivo de entrega con grupo, configuración ganadora y semana.

## Simulador

`codigo/prompt_opt.py` contiene el generador de instancias, el oráculo de cobertura y cinco métodos de búsqueda:

- Fuerza bruta.
- Backtracking sin poda.
- Backtracking con poda.
- Successive Halving.
- Coordinate Search.

El código usa nombres en español con camelCase y solo necesita la biblioteca estándar de Python. Se probó con Python 3.14.7.

## Ejecutar

Desde la raíz del repositorio:

```powershell
python -B codigo/prompt_opt.py
```

La prueba usa `d=4`, `c=2`, `M=40`, `r=24`, `k=4`, `pRegla=0.6`, semillas de instancia 0, 1 y 2, y semilla de algoritmo 0. Successive Halving usa `m0=1`. Coordinate Search usa `m=8` e `I=20`, con una configuración inicial de ceros.

Los parámetros se cambian directamente en la llamada a `ejecutarPrueba()` dentro de `principal()`. El programa guarda `resultados/pruebaSimplificada.csv`. Si se ejecuta otra vez con la misma ruta, reemplaza ese archivo. Para conservar varias corridas, cambia el nombre del CSV en `principal()` antes de ejecutar.

Para comprobar el código:

```powershell
python -B -m unittest discover -s codigo -p test_prompt_opt.py -v
```

La comparación de regresión necesita que `codigo/referencia/Untitled-1.py` siga en su lugar. Importar `prompt_opt.py` no ejecuta pruebas ni crea archivos.

Se ejecutaron 25 pruebas sin fallos. Incluyen 45 instancias para comparar los métodos exactos y las 256 tablas de opciones de un modelo con dos categorías, dos opciones y dos reglas. También comprueban fórmulas de consultas, semillas, óptimos locales, parámetros inválidos y escritura del CSV sin acumular filas.

## Experimentos A y B

El runner importa el simulador sin cambiar sus algoritmos. A compara los cinco
métodos sobre 30 instancias con óptimo exacto. B varía d, c y r e incluye
d=5, c=8, M=100 con tres semillas. Los resultados siguen siendo sintéticos:
no se ejecuta Colab ni el oráculo real.

```powershell
python -B -X utf8 codigo/experimentos.py
python -B -X utf8 -m unittest discover -s codigo -p "test_*.py" -v
```

El primer comando reemplaza los CSV de A y B y rehace el resumen Markdown.
No modifica los CSV de prueba inicial. Las pruebas incluyen la lectura de los
CSV publicados, la reproducción de las búsquedas y una enumeración independiente
del óptimo, sin usar el oráculo para comprobarlo.

- [Protocolo, semillas y entorno](resultados/protocoloAB.md).
- [Resumen de A y B](resultados/resumenAB.md), con medias y desviaciones muestrales.
- `resultados/experimentoA.csv`: 150 ejecuciones.
- `resultados/experimentoB.csv`: 254 ejecuciones y 41 omisiones justificadas de SH.
- [Registro de las pruebas](resultados/registros/pruebasAB.md).

En los CSV, n=d es el número de categorías, como en la sección 1.3 del informe;
M cuenta instancias y tamanoC=K cuenta configuraciones. Se corrigió el alias
n=M de la corrida anterior sin cambiar los algoritmos. SH se omite cuando
la muestra que pide supera M. Sus omisiones no se contabilizan como costo cero.

## Usar desde Python

```python
from codigo.prompt_opt import ejecutarAlgoritmo, generarInstancia, guardarResultados

instancia = generarInstancia(d=5, c=2, M=80, semilla=12)
resultado = ejecutarAlgoritmo(instancia, "coordinateSearch", m=20, I=10, semilla=7)
guardarResultados([resultado], "resultados/ejemplo.csv")
```

Los nombres admitidos son `fuerzaBruta`, `backtrackingSinPoda`, `backtrackingConPoda`, `successiveHalving` y `coordinateSearch`. `inicio` permite pasar otra configuración inicial a Coordinate Search. Los índices de opción empiezan en cero.

Se conservaron las funciones auxiliares porque validan dimensiones, máscaras, configuraciones y semillas. `costoSuccessiveHalving()` calcula la muestra máxima para rechazar parámetros que pidan más preguntas de las disponibles antes de buscar.

## Oráculo real

`codigo/celda4_coordenadas.py` es el script para la celda 4 del notebook del curso. El notebook no se incluye en el repositorio. La corrida usa Qwen3-1.7B en una T4, con 100 instancias de búsqueda y 87 de validación. El script implementa ascenso por coordenadas con 8 opciones por ranura, 3 pasadas y una semilla fija.

La corrida final en Colab terminó con 92 evaluaciones (9 200 consultas) y una precisión de búsqueda de 18.0%. La configuración ganadora es `rol=1, estrategia=6, formato=0, estilo=3, cierre=3, temperatura=0.0`. El caché del oráculo quedó en `Mi unidad/oraculo_cache.json`.

- [Resumen de la corrida 4](resultados/corridaOraculo.md).
- [Evidencias de Colab](resultados/evidencias/LEEME.md).
- [Historial de los 92 puntos](resultados/historialOraculo.csv).

## Entrega

`entrega.json`, en la raíz del repositorio, es el archivo que se sube al curso. Contiene:

| Campo | Valor |
| --- | --- |
| `grupo` | `G07` (valor por defecto, no había grupo asignado) |
| `semana` | `3` (valor por defecto) |
| `config` | `rol=1, estrategia=6, formato=0, estilo=3, cierre=3, temperatura=0.0` |

Antes de entregar, confirmar el grupo y la semana con el curso. Para regenerarlo, la celda 5 del notebook llama `entrega(grupo=..., config=mejor[1], semana=...)`.

La validación con la muestra fija de 30 instancias dio 26.7 %. Para medir las 87 hay que correr la celda «Validar la config elegida» con `n=None`; ese número todavía no está en el repositorio.

## Resultados

- `resultados/pruebaSimplificada.csv`: 15 ejecuciones del simulador.
- `resultados/pruebaInicial.csv`: ejecuciones de la primera versión, conservadas como historial.
- `resultados/registros/pruebasSimplificacion.txt`: salida de las 25 pruebas.
- `resultados/registros/verificacionSimplificacion.json`: comprobación de los algoritmos y los archivos originales.
- `resultados/registros/verificacion.json`: hashes de los archivos iniciales.

## Qué se registra

Todos los algoritmos devuelven los mismos campos. Los datos que no aplican quedan como `None` en Python y vacíos en el CSV. Las configuraciones se guardan como listas JSON, por ejemplo `[0, 1, 0, 1]`.

| Campos | Significado |
| --- | --- |
| `d`, `c`, `K`, `M`, `r`, `k`, `pRegla` | Parámetros del generador, con `K=c**d`. |
| `semillaInstancia`, `semillaAlgoritmo` | Semillas separadas para datos y búsqueda. Los exactos no usan semilla de algoritmo. |
| `m0`, `m`, `I`, `inicio` | Parámetros usados por el heurístico correspondiente. |
| `configuracion`, `aciertos`, `precision` | Solución encontrada y calidad sobre las `M` instancias completas. |
| `consultasBusqueda` | Llamadas al oráculo realizadas para buscar. Cada llamada cuenta, aunque repita una pregunta. |
| `consultasValidacion` | `M` llamadas adicionales para medir la solución después de buscar. |
| `consultasTotales` | Suma de búsqueda y validación. |
| `tiempoBusquedaSeg`, `tiempoValidacionSeg` | Tiempos separados, medidos con `time.perf_counter()`. |
| `tiempoTotalSeg` | Suma de los dos tiempos. Excluye generar datos, validar parámetros y escribir el CSV. |
| `nodos`, `podados` | Nodos visitados, incluida la raíz, y ramas cortadas en backtracking. Un nodo podado cuenta como visitado. |
| `cotasCalculadas`, `comprobacionesCota` | Número de cotas y revisiones de requisitos realizadas para calcularlas. |
| `rondas`, `pasadas`, `convergio` | Rondas de Halving o pasadas de Coordinate Search. `convergio=True` exige una pasada completa sin cambios. |

La validación final se hace para todos los métodos, incluso para los exactos, para mantener el mismo protocolo. Esa medición no participa en la selección. Usa `consultasBusqueda` y `tiempoBusquedaSeg` para comparar el costo de búsqueda. Las semillas reproducen configuraciones y conteos, pero no tiempos idénticos.

## Conteos y límites

- Fuerza bruta y backtracking sin poda hacen `M*K` consultas de búsqueda.
- Backtracking sin poda visita `sum(c**j for j in range(d+1))` nodos.
- La poda usa la unión de todas las opciones restantes como cota optimista. Lee las reglas del simulador directamente. Cada cota revisa `M` requisitos. Ese trabajo aparece en `comprobacionesCota` y en el tiempo, pero no se cuenta como una llamada al oráculo. Este acceso estructural no existe en un LLM de caja negra.
- Successive Halving conserva `ceil(candidatos/2)` por ronda. Para `K` potencia de dos, sus consultas son `K*m0*log2(K)` y necesita `M >= m0*K/2` si `K>1`. Para otros valores de `K`, `costoSuccessiveHalving(K, m0)` calcula el conteo con redondeos y la muestra máxima. Se revisa esa muestra antes de buscar. Con `K=1` no necesita rondas ni consultas de búsqueda.
- Coordinate Search fija una muestra de `m` preguntas y solo acepta mejoras estrictas. Hace `pasadas*d*c*m` consultas, con `pasadas <= I`. Llegar al límite `I` no demuestra convergencia. Converger en la muestra tampoco demuestra optimalidad global ni optimalidad local sobre todo `Q`.

Estas fórmulas cuentan consultas, no instrucciones de Python. Cada consulta reconstruye una cobertura con `d` opciones, Halving también ordena candidatos y backtracking calcula cotas. Los tiempos no tienen por qué seguir exactamente los conteos de consultas.

El código mide costos, pero todavía no impone un presupuesto global `B`. Los parámetros `m0`, `m` e `I` controlan el trabajo de los heurísticos. Los archivos `pruebaInicial.csv` y `pruebaSimplificada.csv` se conservan como pruebas de funcionamiento.

## Experimento C, figuras y sección 6

C1 completa Successive Halving con M=600 y cinco tamaños (n=d de 6 a 10),
20 semillas por tamaño y m0=1,2,4 donde la muestra cabe. C2 compara CS con
m=50 y m=600 sobre 30 instancias pareadas. Se comprueba el vecindario completo
para distinguir un atasco local real de convergencia solo en la muestra.
La referencia exacta se mide con fuerza bruta en cada instancia.

```powershell
python -B -X utf8 codigo/experimentoC.py
python -m pip install -r requirements.txt
python -B -X utf8 codigo/graficas.py
python -B -X utf8 -m unittest discover -s codigo -p "test_*.py" -v
```

La generación de datos solo necesita la biblioteca estándar. Matplotlib y sus
dependencias se usan para las figuras y sus pruebas. No hay que repetir los
experimentos para rehacer las gráficas: se leen los CSV publicados.
Los comandos reemplazan sus propios resultados, no los CSV de prueba inicial.

- [Protocolo de C](resultados/protocoloC.md).
- [Resumen de C](resultados/resumenC.md).
- [Figuras y explicación de las curvas](resultados/figuras/LEEME.md).
- [Sección 6 para integrar al informe](informe/seccion6.md).
- [Registro de las pruebas locales](resultados/registros/pruebasLocales.md).

La corrida de Colab, sus evidencias y `entrega.json` ya están en el repositorio.
Quedan pendientes la validación con las 87 instancias y la integración del
Markdown al informe final.
El DOCX original y las secciones de los compañeros no se modificaron.
