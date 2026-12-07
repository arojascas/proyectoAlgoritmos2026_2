# Protocolo de los experimentos A y B

Solo se usa el simulador de cobertura de `codigo/prompt_opt.py`. Los algoritmos
y el generador del primer commit no se modifican.

## Parámetros

| Experimento | Barrido | d | c | M | r | Semillas de instancia |
| --- | --- | --- | --- | --- | --- | --- |
| A | Calidad | 6 | 2 | 40 | 24 | 0 a 29 |
| B | Categorías d | 4 a 10 | 2 | 40 | 24 | 0 a 4 |
| B | Opciones c | 5 | 2, 3, 4, 8 | 100 | 24 | 0 a 2 |
| B | Reglas r | 5 | 3 | 100 | 8, 16, 24, 32 | 0 a 2 |

En todos los casos k=4 y pRegla=0.6. Cada semilla genera una instancia compartida
por los cinco métodos. Se conservan d, K y M del código y se añaden n=d y
tamanoC=K, conforme a la sección 1.3 del informe. M cuenta las instancias.
La versión anterior de los CSV usaba n=M. Esta corrida corrige esa columna,
sin cambiar parámetros ni algoritmos, y vuelve a medir los tiempos.

A compara calidad y costo, no algoritmos con el mismo presupuesto. Fuerza bruta
calcula el óptimo en cada caso. Backtracking se ejecuta sin poda y con poda.
SH usa m0=1. CS usa m=40, I=10 e inicio aleatorio con
semillaInicio=10000+semillaInstancia. Su semilla de muestreo es semillaInstancia.
Los métodos exactos no usan semilla de búsqueda.

En B, CS usa m=min(50,M), I=10 e inicio de ceros. Este ajuste evita pedir 50
preguntas en el barrido que solo tiene M=40. SH mantiene m0=1 y se ejecuta
únicamente si su muestra máxima cabe en M. El cálculo incluye los redondeos
cuando K no es potencia de dos. No se cambia SH ni se repiten instancias para
hacerlo caber.

El piloto de fuerza bruta en d=5, c=8, M=100, semilla=0 tardó 2.331 segundos
y realizó 3276800 consultas. Fue una calibración, fuera de los CSV. Por eso
se mantienen las tres semillas previstas para el punto grande.

## Mediciones y comprobaciones

Cada par algoritmo e instancia se ejecuta una vez. Hay 30 instancias en A y
59 en B, con cinco registros por instancia. Se esperan 150 filas en A y
295 en B. Las 41 omisiones de B corresponden a SH. Cada una guarda su motivo
y deja vacíos tiempo, precisión y consultas medidas. No se sustituyen por cero.

Se registra la configuración, los aciertos, la precisión, las consultas de
búsqueda, las M consultas finales de calidad, los tiempos separados y los
parámetros y semillas. Los métodos de árbol conservan nodos y podas. La cota
de backtracking lee las reglas directamente y se registra su trabajo adicional.
La evaluación final de calidad es sobre el mismo Q del simulador, no sobre
una partición independiente de validación.

La razón frente al óptimo es aciertos/aciertosOptimos. Si el óptimo es cero,
la razón queda vacía porque sería 0/0. La brecha aditiva sí vale cero y se
registra que se encontró el óptimo. Las medias de razones excluyen esos vacíos
sin convertirlos en unos.

El ahorro de nodos de la poda es 1-nodosConPoda/nodosSinPoda. El de consultas
es 1-consultasConPoda/consultasSinPoda. Son fracciones entre 0 y 1. No se
confunde el número de ramas cortadas con todos los nodos evitados.

Las comprobaciones detienen la corrida si los métodos exactos discrepan,
un heurístico supera al óptimo, la poda visita más nodos o los conteos no
coinciden con:

- FB y BT sin poda: M*K consultas.
- BT sin poda: suma de c**j, para j entre 0 y d, nodos.
- SH: suma del costo de cada ronda, con redondeos. Para K potencia de dos,
  K*m0*log2(K) consultas.
- CS: pasadas*d*c*m consultas, con pasadas<=I.

Los tiempos usan `time.perf_counter()` del módulo original y excluyen generar
la instancia, validar parámetros, escribir CSV y medir la calidad final.
Cada método se calienta en un caso pequeño antes de las mediciones. Los
algoritmos se ejecutan secuencialmente y en un orden mezclado reproducible
por instancia, para no medirlos siempre en la misma posición.

Estas fórmulas cuentan consultas, no todo el tiempo de Python. Cada consulta
reconstruye la cobertura de d opciones. SH también ordena candidatos y la
poda calcula cotas. No se ajusta T(n) con los tiempos de una GPU. No se
promete que cada tiempo medido aumente de forma monótona.

Las medias, medianas y desviaciones pueden reconstruirse con `estadisticas()`.
El resumen Markdown muestra media y desviación estándar muestral (ddof=1).
Las diferencias entre semillas incluyen dificultad de instancia y ruido
temporal del equipo. No son intervalos de confianza.

## Reproducción

Desde la raíz del repositorio, con la biblioteca estándar de Python:

```powershell
python -B -X utf8 codigo/experimentos.py
```

Esto reemplaza solo `experimentoA.csv`, `experimentoB.csv` y `resumenAB.md`, y
actualiza el entorno al final de este protocolo. No altera los CSV de prueba
inicial ni el borrador del informe.

Para rehacer el resumen sin repetir las mediciones:

```powershell
python -B -X utf8 -c "import sys; sys.path.insert(0, 'codigo'); from experimentos import generarResumen; generarResumen('resultados')"
```

Este protocolo describe solo A y B. C se documenta en protocoloC.md.
No se crea ningún notebook ni se usa el oráculo real.

## Entorno de la última corrida

- Inicio UTC: 2026-12-07T22:41:19.779602+00:00
- Python: 3.14.7 (CPython)
- Sistema: Windows-11-10.0.26200-SP0
- Procesador: Intel64 Family 6 Model 140 Stepping 1, GenuineIntel
- Arquitectura: AMD64. Procesadores lógicos: 8.
- Ejecución secuencial en CPU, sin GPU ni dependencias externas.
- Una pasada de calentamiento pequeña por algoritmo queda fuera de los CSV.
- Orden de métodos mezclado con semillaOrden=20000+semillaInstancia.
- Se conserva ordenEjecucion para identificar el orden real de las mediciones.

- SHA-256 `prompt_opt.py`: `5ebb0f62982055bfad0815f833a47abee5884c9fe56cdcffc8e591ad0e0b65d7`
- SHA-256 `experimentos.py`: `43173824cc3f834a5207c7a3309c98c2da2b1681ef6fdf41b5723e4c5151b7c9`
