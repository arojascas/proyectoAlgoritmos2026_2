# Resultados de los experimentos A y B

Las tablas se calcularon leyendo los CSV, no a partir de valores escritos a mano.
Cada valor con +/- muestra media y desviación estándar muestral (ddof=1).
Las repeticiones son instancias con semillas diferentes, no varias medidas de la misma instancia.

## A: calidad frente al óptimo

Se ejecutaron 30 instancias y 150 búsquedas: d=6, c=2, M=40, r=24, k=4, pRegla=0.6.
SH usa m0=1. CS usa m=40, I=10 e inicio aleatorio con semillaInicio=10000+semillaInstancia.

| Algoritmo | Repeticiones | Precisión | Razón / óptimo | Óptimos encontrados | Consultas | Tiempo (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fuerzaBruta | 30 | 0.364 +/- 0.168 | 1.000 +/- 0.000 | 30/30 | 2560.0 +/- 0.0 | 0.001961 +/- 0.000207 |
| backtrackingSinPoda | 30 | 0.364 +/- 0.168 | 1.000 +/- 0.000 | 30/30 | 2560.0 +/- 0.0 | 0.001992 +/- 0.000240 |
| backtrackingConPoda | 30 | 0.364 +/- 0.168 | 1.000 +/- 0.000 | 30/30 | 461.3 +/- 276.1 | 0.000445 +/- 0.000228 |
| successiveHalving | 30 | 0.326 +/- 0.188 | 0.857 +/- 0.184 | 13/30 | 384.0 +/- 0.0 | 0.000406 +/- 0.000053 |
| coordinateSearch | 30 | 0.342 +/- 0.189 | 0.898 +/- 0.216 | 22/30 | 1104.0 +/- 312.6 | 0.000906 +/- 0.000259 |

Ahorro de nodos de la poda: 64.46 +/- 13.25 %.
Ahorro de consultas de la poda: 81.98 +/- 10.78 %.
Instancias con óptimo cero: 0. Su razón 0/0 queda vacía y no entra en la media de razones.
Los tres métodos exactos coincidieron en aciertos en cada instancia.
La razón media frente al óptimo fue 85.65 +/- 18.36 % para SH y 89.85 +/- 21.64 % para CS. Son resultados empíricos de estas instancias, no garantías de aproximación.

## B: escalabilidad

El barrido de d usa semillas 0 a 4. Los de c y r usan semillas 0 a 2.
CS usa m=min(50,M), I=10 e inicio de ceros. SH conserva m0=1.
El punto d=5, c=8, M=100 tiene 32768 configuraciones y aparece con 3 semillas.

### Barrido de d

| Valor | Algoritmo | Ejecutadas / previstas | Precisión | Consultas | Tiempo (s) | Nodos |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 4 | fuerzaBruta | 5/5 | 0.250 +/- 0.129 | 640.0 +/- 0.0 | 0.000381 +/- 0.000008 | no aplica |
| 4 | backtrackingSinPoda | 5/5 | 0.250 +/- 0.129 | 640.0 +/- 0.0 | 0.000389 +/- 0.000012 | 31.0 +/- 0.0 |
| 4 | backtrackingConPoda | 5/5 | 0.250 +/- 0.129 | 400.0 +/- 126.5 | 0.000282 +/- 0.000074 | 24.6 +/- 3.8 |
| 4 | successiveHalving | 5/5 | 0.110 +/- 0.052 | 64.0 +/- 0.0 | 0.000079 +/- 0.000003 | no aplica |
| 4 | coordinateSearch | 5/5 | 0.235 +/- 0.146 | 768.0 +/- 286.2 | 0.000484 +/- 0.000177 | no aplica |
| 5 | fuerzaBruta | 5/5 | 0.215 +/- 0.161 | 1280.0 +/- 0.0 | 0.000844 +/- 0.000026 | no aplica |
| 5 | backtrackingSinPoda | 5/5 | 0.215 +/- 0.161 | 1280.0 +/- 0.0 | 0.000903 +/- 0.000106 | 63.0 +/- 0.0 |
| 5 | backtrackingConPoda | 5/5 | 0.215 +/- 0.161 | 416.0 +/- 236.0 | 0.000369 +/- 0.000238 | 32.6 +/- 10.6 |
| 5 | successiveHalving | 5/5 | 0.165 +/- 0.146 | 160.0 +/- 0.0 | 0.000175 +/- 0.000024 | no aplica |
| 5 | coordinateSearch | 5/5 | 0.210 +/- 0.168 | 720.0 +/- 178.9 | 0.000509 +/- 0.000132 | no aplica |
| 6 | fuerzaBruta | 5/5 | 0.365 +/- 0.152 | 2560.0 +/- 0.0 | 0.001974 +/- 0.000250 | no aplica |
| 6 | backtrackingSinPoda | 5/5 | 0.365 +/- 0.152 | 2560.0 +/- 0.0 | 0.001893 +/- 0.000098 | 127.0 +/- 0.0 |
| 6 | backtrackingConPoda | 5/5 | 0.365 +/- 0.152 | 400.0 +/- 204.0 | 0.000387 +/- 0.000189 | 41.8 +/- 15.8 |
| 6 | successiveHalving | 5/5 | 0.325 +/- 0.184 | 384.0 +/- 0.0 | 0.000395 +/- 0.000028 | no aplica |
| 6 | coordinateSearch | 5/5 | 0.360 +/- 0.146 | 1440.0 +/- 339.4 | 0.001164 +/- 0.000320 | no aplica |
| 7 | fuerzaBruta | 5/5 | 0.405 +/- 0.078 | 5120.0 +/- 0.0 | 0.004101 +/- 0.000091 | no aplica |
| 7 | backtrackingSinPoda | 5/5 | 0.405 +/- 0.078 | 5120.0 +/- 0.0 | 0.004326 +/- 0.000508 | 255.0 +/- 0.0 |
| 7 | backtrackingConPoda | 5/5 | 0.405 +/- 0.078 | 560.0 +/- 80.0 | 0.000606 +/- 0.000119 | 69.4 +/- 24.4 |
| 7 | successiveHalving | 0/5 | no aplica | no aplica | no aplica | no aplica |
| 7 | coordinateSearch | 5/5 | 0.395 +/- 0.078 | 1456.0 +/- 306.7 | 0.001257 +/- 0.000284 | no aplica |
| 8 | fuerzaBruta | 5/5 | 0.425 +/- 0.106 | 10240.0 +/- 0.0 | 0.009331 +/- 0.000800 | no aplica |
| 8 | backtrackingSinPoda | 5/5 | 0.425 +/- 0.106 | 10240.0 +/- 0.0 | 0.009277 +/- 0.000745 | 511.0 +/- 0.0 |
| 8 | backtrackingConPoda | 5/5 | 0.425 +/- 0.106 | 656.0 +/- 405.6 | 0.000857 +/- 0.000433 | 93.0 +/- 42.2 |
| 8 | successiveHalving | 0/5 | no aplica | no aplica | no aplica | no aplica |
| 8 | coordinateSearch | 5/5 | 0.415 +/- 0.117 | 1664.0 +/- 350.5 | 0.001628 +/- 0.000274 | no aplica |
| 9 | fuerzaBruta | 5/5 | 0.425 +/- 0.018 | 20480.0 +/- 0.0 | 0.020015 +/- 0.000349 | no aplica |
| 9 | backtrackingSinPoda | 5/5 | 0.425 +/- 0.018 | 20480.0 +/- 0.0 | 0.020282 +/- 0.000453 | 1023.0 +/- 0.0 |
| 9 | backtrackingConPoda | 5/5 | 0.425 +/- 0.018 | 448.0 +/- 145.3 | 0.000770 +/- 0.000270 | 102.2 +/- 52.4 |
| 9 | successiveHalving | 0/5 | no aplica | no aplica | no aplica | no aplica |
| 9 | coordinateSearch | 5/5 | 0.400 +/- 0.071 | 1872.0 +/- 394.4 | 0.001923 +/- 0.000406 | no aplica |
| 10 | fuerzaBruta | 5/5 | 0.390 +/- 0.110 | 40960.0 +/- 0.0 | 0.042714 +/- 0.000385 | no aplica |
| 10 | backtrackingSinPoda | 5/5 | 0.390 +/- 0.110 | 40960.0 +/- 0.0 | 0.044031 +/- 0.000670 | 2047.0 +/- 0.0 |
| 10 | backtrackingConPoda | 5/5 | 0.390 +/- 0.110 | 720.0 +/- 383.7 | 0.001018 +/- 0.000468 | 108.2 +/- 36.9 |
| 10 | successiveHalving | 0/5 | no aplica | no aplica | no aplica | no aplica |
| 10 | coordinateSearch | 5/5 | 0.365 +/- 0.078 | 1760.0 +/- 357.8 | 0.001977 +/- 0.000413 | no aplica |

### Barrido de c

| Valor | Algoritmo | Ejecutadas / previstas | Precisión | Consultas | Tiempo (s) | Nodos |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | fuerzaBruta | 3/3 | 0.263 +/- 0.191 | 3200.0 +/- 0.0 | 0.002302 +/- 0.000424 | no aplica |
| 2 | backtrackingSinPoda | 3/3 | 0.263 +/- 0.191 | 3200.0 +/- 0.0 | 0.002110 +/- 0.000064 | 63.0 +/- 0.0 |
| 2 | backtrackingConPoda | 3/3 | 0.263 +/- 0.191 | 1133.3 +/- 1270.2 | 0.000845 +/- 0.000808 | 35.0 +/- 18.3 |
| 2 | successiveHalving | 3/3 | 0.203 +/- 0.156 | 160.0 +/- 0.0 | 0.000184 +/- 0.000011 | no aplica |
| 2 | coordinateSearch | 3/3 | 0.253 +/- 0.207 | 1000.0 +/- 0.0 | 0.000694 +/- 0.000032 | no aplica |
| 3 | fuerzaBruta | 3/3 | 0.413 +/- 0.125 | 24300.0 +/- 0.0 | 0.016931 +/- 0.001202 | no aplica |
| 3 | backtrackingSinPoda | 3/3 | 0.413 +/- 0.125 | 24300.0 +/- 0.0 | 0.017033 +/- 0.000951 | 364.0 +/- 0.0 |
| 3 | backtrackingConPoda | 3/3 | 0.413 +/- 0.125 | 6400.0 +/- 8748.1 | 0.005024 +/- 0.005940 | 159.0 +/- 101.5 |
| 3 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 3 | coordinateSearch | 3/3 | 0.207 +/- 0.211 | 1250.0 +/- 433.0 | 0.000948 +/- 0.000349 | no aplica |
| 4 | fuerzaBruta | 3/3 | 0.530 +/- 0.095 | 102400.0 +/- 0.0 | 0.078003 +/- 0.008642 | no aplica |
| 4 | backtrackingSinPoda | 3/3 | 0.530 +/- 0.095 | 102400.0 +/- 0.0 | 0.071969 +/- 0.000789 | 1365.0 +/- 0.0 |
| 4 | backtrackingConPoda | 3/3 | 0.530 +/- 0.095 | 12933.3 +/- 11491.4 | 0.010511 +/- 0.007508 | 342.3 +/- 120.6 |
| 4 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 4 | coordinateSearch | 3/3 | 0.457 +/- 0.137 | 3000.0 +/- 0.0 | 0.002167 +/- 0.000111 | no aplica |
| 8 | fuerzaBruta | 3/3 | 0.790 +/- 0.101 | 3276800.0 +/- 0.0 | 2.281317 +/- 0.079991 | no aplica |
| 8 | backtrackingSinPoda | 3/3 | 0.790 +/- 0.101 | 3276800.0 +/- 0.0 | 2.313277 +/- 0.041008 | 37449.0 +/- 0.0 |
| 8 | backtrackingConPoda | 3/3 | 0.790 +/- 0.101 | 609866.7 +/- 396572.8 | 0.443994 +/- 0.279604 | 9691.7 +/- 4388.4 |
| 8 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 8 | coordinateSearch | 3/3 | 0.607 +/- 0.121 | 4000.0 +/- 0.0 | 0.002933 +/- 0.000150 | no aplica |

### Barrido de r

| Valor | Algoritmo | Ejecutadas / previstas | Precisión | Consultas | Tiempo (s) | Nodos |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 8 | fuerzaBruta | 3/3 | 0.407 +/- 0.154 | 24300.0 +/- 0.0 | 0.015564 +/- 0.000115 | no aplica |
| 8 | backtrackingSinPoda | 3/3 | 0.407 +/- 0.154 | 24300.0 +/- 0.0 | 0.015589 +/- 0.000139 | 364.0 +/- 0.0 |
| 8 | backtrackingConPoda | 3/3 | 0.407 +/- 0.154 | 8900.0 +/- 13367.1 | 0.006120 +/- 0.009095 | 143.0 +/- 192.1 |
| 8 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 8 | coordinateSearch | 3/3 | 0.407 +/- 0.154 | 1500.0 +/- 0.0 | 0.001031 +/- 0.000025 | no aplica |
| 16 | fuerzaBruta | 3/3 | 0.393 +/- 0.140 | 24300.0 +/- 0.0 | 0.017249 +/- 0.000110 | no aplica |
| 16 | backtrackingSinPoda | 3/3 | 0.393 +/- 0.140 | 24300.0 +/- 0.0 | 0.017654 +/- 0.000738 | 364.0 +/- 0.0 |
| 16 | backtrackingConPoda | 3/3 | 0.393 +/- 0.140 | 8200.0 +/- 4968.9 | 0.006249 +/- 0.003727 | 162.0 +/- 88.5 |
| 16 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 16 | coordinateSearch | 3/3 | 0.350 +/- 0.161 | 2000.0 +/- 866.0 | 0.001603 +/- 0.000587 | no aplica |
| 24 | fuerzaBruta | 3/3 | 0.413 +/- 0.125 | 24300.0 +/- 0.0 | 0.017309 +/- 0.000363 | no aplica |
| 24 | backtrackingSinPoda | 3/3 | 0.413 +/- 0.125 | 24300.0 +/- 0.0 | 0.017423 +/- 0.000268 | 364.0 +/- 0.0 |
| 24 | backtrackingConPoda | 3/3 | 0.413 +/- 0.125 | 6400.0 +/- 8748.1 | 0.005071 +/- 0.006152 | 159.0 +/- 101.5 |
| 24 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 24 | coordinateSearch | 3/3 | 0.207 +/- 0.211 | 1250.0 +/- 433.0 | 0.000970 +/- 0.000332 | no aplica |
| 32 | fuerzaBruta | 3/3 | 0.407 +/- 0.046 | 24300.0 +/- 0.0 | 0.019422 +/- 0.001013 | no aplica |
| 32 | backtrackingSinPoda | 3/3 | 0.407 +/- 0.046 | 24300.0 +/- 0.0 | 0.019243 +/- 0.000871 | 364.0 +/- 0.0 |
| 32 | backtrackingConPoda | 3/3 | 0.407 +/- 0.046 | 3800.0 +/- 1652.3 | 0.004678 +/- 0.001687 | 104.0 +/- 30.3 |
| 32 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 32 | coordinateSearch | 3/3 | 0.400 +/- 0.053 | 1750.0 +/- 433.0 | 0.001553 +/- 0.000520 | no aplica |

En el punto grande, cada búsqueda exhaustiva realizó 3276800 consultas. Fuerza bruta tardó 2.281317 +/- 0.079991 s. La precisión alta de este simulador no estima la precisión del LLM real.

## Comprobaciones y alcance

- A tiene 150 filas. B tiene 295 filas: 254 ejecuciones y 41 omisiones.
- Las omisiones son de SH cuando su muestra máxima supera M. No son tiempos ni consultas iguales a cero.
- Se verificaron M*K en FB y BT sin poda, las rondas con redondeos de SH y pasadas*d*c*m en CS.
- Los tres métodos exactos coincidieron también en todos los casos de B.
- Todos los óptimos de referencia se midieron con fuerza bruta, incluido c=8. No son costos teóricos sustituyendo corridas.
- La columna n equivale a d, como en la sección 1.3 del informe; M cuenta instancias y tamanoC equivale a K.
- Se comparan calidad y costo observado, no búsquedas bajo un presupuesto idéntico.
- consultasBusqueda y tiempoBusquedaSeg excluyen la medición final de calidad.
- La poda tiene acceso a las reglas del simulador. Su trabajo adicional aparece en comprobacionesCota y en tiempo.
- Igualar la fórmula de consultas no demuestra por sí solo la complejidad temporal: cada consulta reconstruye d opciones.
- Los tiempos pequeños dependen del ruido del equipo y no prueban una tasa asintótica con estos pocos tamaños.
- Variar r cambia el generador y el tamaño de las máscaras. Con r entre 8 y 32 no se demuestra crecimiento temporal lineal en r.
- Este archivo resume solo A y B. El complemento de SH con M=600 y los óptimos locales están en resumenC.md.
- El punto c=8 sigue siendo una instancia sintética; no es una corrida del LLM.

El protocolo, las semillas y el entorno están en `protocoloAB.md`.
