# Resultados del experimento C

Se usa el simulador, no el LLM. Media +/- desviación estándar muestral (ddof=1).
Las referencias exactas se ejecutan una vez por instancia, no una vez por presupuesto.

## C1: Successive Halving con M=600

Cinco tamaños, c=2, r=24, k=4, pRegla=0.6; semillas 100 a 119 por tamaño.

| n=d | m0 | Corridas / previstas | Consultas | Razón / óptimo | Óptimos encontrados | Tiempo (s) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 1 | 20/20 | 384 +/- 0 | 0.857 +/- 0.172 | 10/20 | 0.000437 +/- 0.000060 |
| 6 | 2 | 20/20 | 768 +/- 0 | 0.946 +/- 0.130 | 15/20 | 0.000770 +/- 0.000177 |
| 6 | 4 | 20/20 | 1536 +/- 0 | 0.951 +/- 0.083 | 13/20 | 0.001313 +/- 0.000047 |
| 7 | 1 | 20/20 | 896 +/- 0 | 0.914 +/- 0.152 | 12/20 | 0.000959 +/- 0.000065 |
| 7 | 2 | 20/20 | 1792 +/- 0 | 0.965 +/- 0.073 | 10/20 | 0.001797 +/- 0.000169 |
| 7 | 4 | 20/20 | 3584 +/- 0 | 0.968 +/- 0.062 | 11/20 | 0.003356 +/- 0.000165 |
| 8 | 1 | 20/20 | 2048 +/- 0 | 0.913 +/- 0.094 | 9/20 | 0.002231 +/- 0.000101 |
| 8 | 2 | 20/20 | 4096 +/- 0 | 0.949 +/- 0.084 | 12/20 | 0.004312 +/- 0.000567 |
| 8 | 4 | 20/20 | 8192 +/- 0 | 0.960 +/- 0.095 | 13/20 | 0.008083 +/- 0.000539 |
| 9 | 1 | 20/20 | 4608 +/- 0 | 0.935 +/- 0.113 | 12/20 | 0.005408 +/- 0.000329 |
| 9 | 2 | 20/20 | 9216 +/- 0 | 0.962 +/- 0.079 | 13/20 | 0.009967 +/- 0.000518 |
| 9 | 4 | 0/20 | no aplica | no aplica | no aplica | no aplica |
| 10 | 1 | 20/20 | 10240 +/- 0 | 0.961 +/- 0.082 | 14/20 | 0.012583 +/- 0.000538 |
| 10 | 2 | 0/20 | no aplica | no aplica | no aplica | no aplica |
| 10 | 4 | 0/20 | no aplica | no aplica | no aplica | no aplica |

Con m0=1 caben los cinco tamaños. Con m0=2 no cabe n=10; con m0=4 no caben n=9 ni n=10.
La última ronda requiere m0*K/2 instancias; no se reemplazan las omisiones por ceros.
Un presupuesto mayor no garantiza una mejora en cada semilla: cambian las muestras y las eliminaciones.

## C2: óptimos locales de Coordinate Search

d=8, c=3, M=600, I=20; 30 semillas, 200 a 229. Mismo inicio para m=50 y m=600 en cada par.

| m | Corridas | Óptimo global | Convergieron | Local subóptimo en Q | Subóptimo con vecino mejor en Q | Razón / óptimo | Consultas de búsqueda |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 30 | 7 | 30 | 8 | 15 | 0.867 +/- 0.149 | 3280.0 +/- 1088.6 |
| 600 | 30 | 12 | 30 | 18 | 0 | 0.905 +/- 0.107 | 39840.0 +/- 8183.8 |

Local significa que ningún cambio de una sola categoría mejora estrictamente el puntaje.
Se comprobó el vecindario completo tanto en la muestra fija como sobre las 600 instancias.
Con m=50, converger en la muestra no implica ser un óptimo local sobre Q.
Las consultas y el tiempo del diagnóstico quedan fuera de la búsqueda, en columnas separadas.

Registros totales: 490. Ejecutados: 430.
Omitidos: 60. No hay razones 0/0 convertidas en unos.

El protocolo está en `protocoloC.md`. Este archivo puede regenerarse leyendo solo el CSV.
