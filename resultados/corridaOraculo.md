# Corrida del oráculo real

Notebook del curso en Colab. El cuaderno no se incluye en el repositorio.
Modelo `Qwen/Qwen3-1.7B` en una T4, fp16 y decodificación greedy
(`temperatura = 0.0`).

## Configuración

- Búsqueda: Coordinate Search con 8 opciones por ranura.
- `MAX_PASADAS = 3`.
- `MAX_EVALS = 106` (el de la celda que se ejecutó); la corrida se detuvo
  a las 92 evaluaciones por convergencia, antes del tope.
- Semilla `random.seed(0)`; inicio aleatorio `(6, 6, 0, 4, 7)`.
- Instancias de búsqueda: 100.
- Instancias de validación: 87; se midió una muestra fija de 30.
- Configuraciones posibles con temperatura 0.0: 32 768.

## Salida de la celda 3

```text
búsqueda: 100 inst, 2.5 restr/inst
validación: 87 inst, 2.4 restr/inst
(263 instancias descartadas: no medían nada — ver `dividir`)
32768 configuraciones posibles
```

El caché se cargó desde `Mi unidad/oraculo_cache.json` con las 2 700
respuestas de la corrida anterior.

## Salida de la celda 4

```text
mejor configuración: {'rol': 1, 'estrategia': 6, 'formato': 0, 'estilo': 3, 'cierre': 3, 'temperatura': 0.0}
evaluaciones nuevas: 92  |  consultas (config x instancia): 9200
```

- Mejor precisión de búsqueda: **18.0 %** (18/100).
- Curva y salida completa: [Evidencia1](evidencias/Evidencia1.png).
- Datos de los 92 puntos: [historialOraculo.csv](historialOraculo.csv).
- El caché conserva 9 287 respuestas: 92 configuraciones por 100 instancias de
  búsqueda, más las 87 de validación.

## Validación

```text
validación: 24.1%  (87 inst)
búsqueda (mejor): 18.0%
validación:       24.1%
```

Restricciones que más fallaron:

```text
7  punctuation:punctuation_dot
6  last_word:last_word_sent
5  copy:repeat_phrase
4  first_word:first_word_sent
4  letters:letter_counting
3  keywords:no_adjacent_consecutive
3  detectable_format:multiple_sections
3  new:copy_span_idx
```

[Evidencia3](evidencias/Evidencia3.png) es la muestra de 30, que daba 26.7 %.
[Evidencia4](evidencias/Evidencia4.png) es la corrida completa con `n=None`:
87 instancias y 24.1 %.

## Fallos del mejor prompt

[Evidencia2](evidencias/Evidencia2.png) muestra las tres primeras trazas que
imprime la celda de fallos.

## Tiempo

La captura de la celda 4 corresponde a una **repetición desde el caché**: las
92 evaluaciones muestran `0 s`. La ejecución que llenó el caché fue la que
calculó las 65 evaluaciones nuevas.

- Una evaluación nueva tardó entre 171 y 183 s (medido en las corridas previas).
- 65 × ~178 s ≈ 3 h 13 min.
- Validación de 87 instancias: ~2–3 min.
- Cálculo total estimado: ~3 h 15 min, sin contar la carga del modelo.
- La repetición posterior fue instantánea y no aporta tiempo de cómputo.

La captura no conserva los segundos de la ejecución que llenó el caché; el
resumen usa el rango medido en las evaluaciones nuevas de las corridas previas.

## Entrega

[entrega.json](../entrega.json) está en la raíz del repositorio. `G07` y
`semana = 3` son los valores por defecto; hay que confirmarlos con el curso.

## Reproducir

1. Celda 3: crear el oráculo con `lote=16` y `presupuesto=32_000_000`.
2. Celda 4: usar `codigo/celda4_coordenadas.py` con `MAX_PASADAS=3` y
   `MAX_EVALS=106`.
3. Validación: `oraculo.validar(mejor[1], n=None)` para medir las 87.
