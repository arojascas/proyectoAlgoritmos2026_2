# Resultados de los experimentos A y B

Las tablas se calcularon leyendo los CSV, no a partir de valores escritos a mano.
Cada valor con +/- muestra media y desviación estándar muestral (ddof=1).
Las repeticiones son instancias con semillas diferentes, no varias medidas de la misma instancia.

## A: calidad frente al óptimo

Se ejecutaron 30 instancias y 150 búsquedas: d=6, c=2, M=40, r=24, k=4, pRegla=0.6.
SH usa m0=1. CS usa m=40, I=10 e inicio aleatorio con semillaInicio=10000+semillaInstancia.

| Algoritmo | Repeticiones | Precisión | Razón / óptimo | Óptimos encontrados | Consultas | Tiempo (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fuerzaBruta | 30 | 0.364 +/- 0.168 | 1.000 +/- 0.000 | 30/30 | 2560.0 +/- 0.0 | 0.001863 +/- 0.000157 |
| backtrackingSinPoda | 30 | 0.364 +/- 0.168 | 1.000 +/- 0.000 | 30/30 | 2560.0 +/- 0.0 | 0.001916 +/- 0.000188 |
| backtrackingConPoda | 30 | 0.364 +/- 0.168 | 1.000 +/- 0.000 | 30/30 | 461.3 +/- 276.1 | 0.000465 +/- 0.000322 |
| successiveHalving | 30 | 0.326 +/- 0.188 | 0.857 +/- 0.184 | 13/30 | 384.0 +/- 0.0 | 0.000392 +/- 0.000048 |
| coordinateSearch | 30 | 0.342 +/- 0.189 | 0.898 +/- 0.216 | 22/30 | 1104.0 +/- 312.6 | 0.000827 +/- 0.000261 |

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
| 4 | fuerzaBruta | 5/5 | 0.250 +/- 0.129 | 640.0 +/- 0.0 | 0.000426 +/- 0.000125 | no aplica |
| 4 | backtrackingSinPoda | 5/5 | 0.250 +/- 0.129 | 640.0 +/- 0.0 | 0.000404 +/- 0.000019 | 31.0 +/- 0.0 |
| 4 | backtrackingConPoda | 5/5 | 0.250 +/- 0.129 | 400.0 +/- 126.5 | 0.000302 +/- 0.000119 | 24.6 +/- 3.8 |
| 4 | successiveHalving | 5/5 | 0.110 +/- 0.052 | 64.0 +/- 0.0 | 0.000088 +/- 0.000016 | no aplica |
| 4 | coordinateSearch | 5/5 | 0.235 +/- 0.146 | 768.0 +/- 286.2 | 0.000494 +/- 0.000179 | no aplica |
| 5 | fuerzaBruta | 5/5 | 0.215 +/- 0.161 | 1280.0 +/- 0.0 | 0.000826 +/- 0.000037 | no aplica |
| 5 | backtrackingSinPoda | 5/5 | 0.215 +/- 0.161 | 1280.0 +/- 0.0 | 0.000864 +/- 0.000060 | 63.0 +/- 0.0 |
| 5 | backtrackingConPoda | 5/5 | 0.215 +/- 0.161 | 416.0 +/- 236.0 | 0.000361 +/- 0.000123 | 32.6 +/- 10.6 |
| 5 | successiveHalving | 5/5 | 0.165 +/- 0.146 | 160.0 +/- 0.0 | 0.000165 +/- 0.000007 | no aplica |
| 5 | coordinateSearch | 5/5 | 0.210 +/- 0.168 | 720.0 +/- 178.9 | 0.000545 +/- 0.000181 | no aplica |
| 6 | fuerzaBruta | 5/5 | 0.365 +/- 0.152 | 2560.0 +/- 0.0 | 0.001750 +/- 0.000017 | no aplica |
| 6 | backtrackingSinPoda | 5/5 | 0.365 +/- 0.152 | 2560.0 +/- 0.0 | 0.002049 +/- 0.000446 | 127.0 +/- 0.0 |
| 6 | backtrackingConPoda | 5/5 | 0.365 +/- 0.152 | 400.0 +/- 204.0 | 0.000456 +/- 0.000310 | 41.8 +/- 15.8 |
| 6 | successiveHalving | 5/5 | 0.325 +/- 0.184 | 384.0 +/- 0.0 | 0.000433 +/- 0.000113 | no aplica |
| 6 | coordinateSearch | 5/5 | 0.360 +/- 0.146 | 1440.0 +/- 339.4 | 0.001043 +/- 0.000245 | no aplica |
| 7 | fuerzaBruta | 5/5 | 0.405 +/- 0.078 | 5120.0 +/- 0.0 | 0.004131 +/- 0.000275 | no aplica |
| 7 | backtrackingSinPoda | 5/5 | 0.405 +/- 0.078 | 5120.0 +/- 0.0 | 0.004153 +/- 0.000226 | 255.0 +/- 0.0 |
| 7 | backtrackingConPoda | 5/5 | 0.405 +/- 0.078 | 560.0 +/- 80.0 | 0.000602 +/- 0.000123 | 69.4 +/- 24.4 |
| 7 | successiveHalving | 0/5 | no aplica | no aplica | no aplica | no aplica |
| 7 | coordinateSearch | 5/5 | 0.395 +/- 0.078 | 1456.0 +/- 306.7 | 0.001167 +/- 0.000255 | no aplica |
| 8 | fuerzaBruta | 5/5 | 0.425 +/- 0.106 | 10240.0 +/- 0.0 | 0.009969 +/- 0.001772 | no aplica |
| 8 | backtrackingSinPoda | 5/5 | 0.425 +/- 0.106 | 10240.0 +/- 0.0 | 0.009206 +/- 0.000755 | 511.0 +/- 0.0 |
| 8 | backtrackingConPoda | 5/5 | 0.425 +/- 0.106 | 656.0 +/- 405.6 | 0.000839 +/- 0.000417 | 93.0 +/- 42.2 |
| 8 | successiveHalving | 0/5 | no aplica | no aplica | no aplica | no aplica |
| 8 | coordinateSearch | 5/5 | 0.415 +/- 0.117 | 1664.0 +/- 350.5 | 0.001605 +/- 0.000639 | no aplica |
| 9 | fuerzaBruta | 5/5 | 0.425 +/- 0.018 | 20480.0 +/- 0.0 | 0.019459 +/- 0.001690 | no aplica |
| 9 | backtrackingSinPoda | 5/5 | 0.425 +/- 0.018 | 20480.0 +/- 0.0 | 0.019571 +/- 0.000487 | 1023.0 +/- 0.0 |
| 9 | backtrackingConPoda | 5/5 | 0.425 +/- 0.018 | 448.0 +/- 145.3 | 0.000731 +/- 0.000250 | 102.2 +/- 52.4 |
| 9 | successiveHalving | 0/5 | no aplica | no aplica | no aplica | no aplica |
| 9 | coordinateSearch | 5/5 | 0.400 +/- 0.071 | 1872.0 +/- 394.4 | 0.001853 +/- 0.000481 | no aplica |
| 10 | fuerzaBruta | 5/5 | 0.390 +/- 0.110 | 40960.0 +/- 0.0 | 0.040594 +/- 0.001616 | no aplica |
| 10 | backtrackingSinPoda | 5/5 | 0.390 +/- 0.110 | 40960.0 +/- 0.0 | 0.042054 +/- 0.001246 | 2047.0 +/- 0.0 |
| 10 | backtrackingConPoda | 5/5 | 0.390 +/- 0.110 | 720.0 +/- 383.7 | 0.000991 +/- 0.000386 | 108.2 +/- 36.9 |
| 10 | successiveHalving | 0/5 | no aplica | no aplica | no aplica | no aplica |
| 10 | coordinateSearch | 5/5 | 0.365 +/- 0.078 | 1760.0 +/- 357.8 | 0.002077 +/- 0.000747 | no aplica |

### Barrido de c

| Valor | Algoritmo | Ejecutadas / previstas | Precisión | Consultas | Tiempo (s) | Nodos |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | fuerzaBruta | 3/3 | 0.263 +/- 0.191 | 3200.0 +/- 0.0 | 0.002089 +/- 0.000156 | no aplica |
| 2 | backtrackingSinPoda | 3/3 | 0.263 +/- 0.191 | 3200.0 +/- 0.0 | 0.002050 +/- 0.000037 | 63.0 +/- 0.0 |
| 2 | backtrackingConPoda | 3/3 | 0.263 +/- 0.191 | 1133.3 +/- 1270.2 | 0.000906 +/- 0.000755 | 35.0 +/- 18.3 |
| 2 | successiveHalving | 3/3 | 0.203 +/- 0.156 | 160.0 +/- 0.0 | 0.000175 +/- 0.000001 | no aplica |
| 2 | coordinateSearch | 3/3 | 0.253 +/- 0.207 | 1000.0 +/- 0.0 | 0.000692 +/- 0.000058 | no aplica |
| 3 | fuerzaBruta | 3/3 | 0.413 +/- 0.125 | 24300.0 +/- 0.0 | 0.016178 +/- 0.000084 | no aplica |
| 3 | backtrackingSinPoda | 3/3 | 0.413 +/- 0.125 | 24300.0 +/- 0.0 | 0.015828 +/- 0.000229 | 364.0 +/- 0.0 |
| 3 | backtrackingConPoda | 3/3 | 0.413 +/- 0.125 | 6400.0 +/- 8748.1 | 0.004803 +/- 0.005836 | 159.0 +/- 101.5 |
| 3 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 3 | coordinateSearch | 3/3 | 0.207 +/- 0.211 | 1250.0 +/- 433.0 | 0.000844 +/- 0.000301 | no aplica |
| 4 | fuerzaBruta | 3/3 | 0.530 +/- 0.095 | 102400.0 +/- 0.0 | 0.068366 +/- 0.002646 | no aplica |
| 4 | backtrackingSinPoda | 3/3 | 0.530 +/- 0.095 | 102400.0 +/- 0.0 | 0.070337 +/- 0.001589 | 1365.0 +/- 0.0 |
| 4 | backtrackingConPoda | 3/3 | 0.530 +/- 0.095 | 12933.3 +/- 11491.4 | 0.010578 +/- 0.007435 | 342.3 +/- 120.6 |
| 4 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 4 | coordinateSearch | 3/3 | 0.457 +/- 0.137 | 3000.0 +/- 0.0 | 0.001962 +/- 0.000067 | no aplica |
| 8 | fuerzaBruta | 3/3 | 0.790 +/- 0.101 | 3276800.0 +/- 0.0 | 2.292260 +/- 0.049874 | no aplica |
| 8 | backtrackingSinPoda | 3/3 | 0.790 +/- 0.101 | 3276800.0 +/- 0.0 | 2.322957 +/- 0.085332 | 37449.0 +/- 0.0 |
| 8 | backtrackingConPoda | 3/3 | 0.790 +/- 0.101 | 609866.7 +/- 396572.8 | 0.454013 +/- 0.283552 | 9691.7 +/- 4388.4 |
| 8 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 8 | coordinateSearch | 3/3 | 0.607 +/- 0.121 | 4000.0 +/- 0.0 | 0.002925 +/- 0.000378 | no aplica |

### Barrido de r

| Valor | Algoritmo | Ejecutadas / previstas | Precisión | Consultas | Tiempo (s) | Nodos |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 8 | fuerzaBruta | 3/3 | 0.407 +/- 0.154 | 24300.0 +/- 0.0 | 0.015761 +/- 0.000358 | no aplica |
| 8 | backtrackingSinPoda | 3/3 | 0.407 +/- 0.154 | 24300.0 +/- 0.0 | 0.015656 +/- 0.000868 | 364.0 +/- 0.0 |
| 8 | backtrackingConPoda | 3/3 | 0.407 +/- 0.154 | 8900.0 +/- 13367.1 | 0.006064 +/- 0.008293 | 143.0 +/- 192.1 |
| 8 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 8 | coordinateSearch | 3/3 | 0.407 +/- 0.154 | 1500.0 +/- 0.0 | 0.001085 +/- 0.000242 | no aplica |
| 16 | fuerzaBruta | 3/3 | 0.393 +/- 0.140 | 24300.0 +/- 0.0 | 0.017739 +/- 0.001942 | no aplica |
| 16 | backtrackingSinPoda | 3/3 | 0.393 +/- 0.140 | 24300.0 +/- 0.0 | 0.019449 +/- 0.003458 | 364.0 +/- 0.0 |
| 16 | backtrackingConPoda | 3/3 | 0.393 +/- 0.140 | 8200.0 +/- 4968.9 | 0.006193 +/- 0.004008 | 162.0 +/- 88.5 |
| 16 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 16 | coordinateSearch | 3/3 | 0.350 +/- 0.161 | 2000.0 +/- 866.0 | 0.001382 +/- 0.000677 | no aplica |
| 24 | fuerzaBruta | 3/3 | 0.413 +/- 0.125 | 24300.0 +/- 0.0 | 0.017034 +/- 0.000147 | no aplica |
| 24 | backtrackingSinPoda | 3/3 | 0.413 +/- 0.125 | 24300.0 +/- 0.0 | 0.018289 +/- 0.001389 | 364.0 +/- 0.0 |
| 24 | backtrackingConPoda | 3/3 | 0.413 +/- 0.125 | 6400.0 +/- 8748.1 | 0.005387 +/- 0.006846 | 159.0 +/- 101.5 |
| 24 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 24 | coordinateSearch | 3/3 | 0.207 +/- 0.211 | 1250.0 +/- 433.0 | 0.000834 +/- 0.000265 | no aplica |
| 32 | fuerzaBruta | 3/3 | 0.407 +/- 0.046 | 24300.0 +/- 0.0 | 0.020287 +/- 0.001183 | no aplica |
| 32 | backtrackingSinPoda | 3/3 | 0.407 +/- 0.046 | 24300.0 +/- 0.0 | 0.021166 +/- 0.002344 | 364.0 +/- 0.0 |
| 32 | backtrackingConPoda | 3/3 | 0.407 +/- 0.046 | 3800.0 +/- 1652.3 | 0.004013 +/- 0.001988 | 104.0 +/- 30.3 |
| 32 | successiveHalving | 0/3 | no aplica | no aplica | no aplica | no aplica |
| 32 | coordinateSearch | 3/3 | 0.400 +/- 0.053 | 1750.0 +/- 433.0 | 0.001415 +/- 0.000336 | no aplica |

En el punto grande, cada búsqueda exhaustiva realizó 3276800 consultas. Fuerza bruta tardó 2.292260 +/- 0.049874 s. La precisión alta de este simulador no estima la precisión del LLM real.

## Comprobaciones y alcance

- A tiene 150 filas. B tiene 295 filas: 254 ejecuciones y 41 omisiones.
- Las omisiones son de SH cuando su muestra máxima supera M. No son tiempos ni consultas iguales a cero.
- Se verificaron M*K en FB y BT sin poda, las rondas con redondeos de SH y pasadas*d*c*m en CS.
- Los tres métodos exactos coincidieron también en todos los casos de B.
- Todos los óptimos de referencia se midieron con fuerza bruta, incluido c=8. No son costos teóricos sustituyendo corridas.
- La columna n equivale a M y tamanoC a K. Las categorías siguen llamándose d.
- Se comparan calidad y costo observado, no búsquedas bajo un presupuesto idéntico.
- consultasBusqueda y tiempoBusquedaSeg excluyen la medición final de calidad.
- La poda tiene acceso a las reglas del simulador. Su trabajo adicional aparece en comprobacionesCota y en tiempo.
- Igualar la fórmula de consultas no demuestra por sí solo la complejidad temporal: cada consulta reconstruye d opciones.
- Los tiempos pequeños dependen del ruido del equipo y no prueban una tasa asintótica con estos pocos tamaños.
- Variar r cambia el generador y el tamaño de las máscaras. Con r entre 8 y 32 no se demuestra crecimiento temporal lineal en r.
- No se ejecutó el experimento C, Colab ni el oráculo real. El punto c=8 sigue siendo una instancia sintética.
- Las gráficas y la redacción definitiva de la sección 6 quedan para el siguiente paso.

El protocolo, las semillas y el entorno están en `protocoloAB.md`.
