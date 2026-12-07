# Figuras de la validación experimental

Generadas con Matplotlib 3.11.2, backend Agg.
Cada figura se entrega en PNG de 300 dpi y PDF vectorial.
Las curvas muestran medias entre semillas. Las desviaciones están en los resúmenes.

## Lectura de las curvas

01 a 03 muestran B: categorías, opciones y reglas. 06 completa SH con cinco tamaños y M=600.
En consultas, las líneas discontinuas son identidades exactas, no regresiones.
E denota el número de consultas; Q sigue siendo el conjunto de instancias del informe.
FB y BT sin poda: E=M*K. SH: suma de rondas, igual a K*m0*log2(K) si K es potencia de dos.
CS: E=P*d*c*m con las pasadas P observadas. No predice P ni garantiza un costo fijo.
BT con poda se grafica como medición; no tiene una identidad exacta independiente del recorrido.

En tiempos, las discontinuas son guías de orden ajustadas solo en el menor tamaño de cada serie.
FB, BT sin poda y CS usan alpha*E*d. SH usa alpha*(E*d+K*log2(K)).
El factor d reconoce que cada llamada reconstruye la cobertura de d opciones.
No son cotas numéricas demostradas ni predicciones de segundos del LLM.
No se ajusta una guía para BT con poda ni para series con un único punto.
En r, las guías no modelan el costo de enteros de tamaño arbitrario.

04 es la distribución de razones de calidad de A; la línea 1 es la referencia exacta.
05 compara nodos y la identidad del árbol completo sin poda.
07 muestra el presupuesto de SH. Los puntos ausentes son variantes que no caben en M=600.
08 clasifica por el vecindario completo de Q, no por la mera convergencia en una muestra.
09 verifica costo de CS por pasada; no supone que todas las instancias den las mismas pasadas.

## Archivos

- [01_escalabilidad_d.png](01_escalabilidad_d.png) y [01_escalabilidad_d.pdf](01_escalabilidad_d.pdf)
- [02_escalabilidad_c.png](02_escalabilidad_c.png) y [02_escalabilidad_c.pdf](02_escalabilidad_c.pdf)
- [03_escalabilidad_r.png](03_escalabilidad_r.png) y [03_escalabilidad_r.pdf](03_escalabilidad_r.pdf)
- [04_calidad_A.png](04_calidad_A.png) y [04_calidad_A.pdf](04_calidad_A.pdf)
- [05_poda.png](05_poda.png) y [05_poda.pdf](05_poda.pdf)
- [06_halving600.png](06_halving600.png) y [06_halving600.pdf](06_halving600.pdf)
- [07_presupuesto_SH.png](07_presupuesto_SH.png) y [07_presupuesto_SH.pdf](07_presupuesto_SH.pdf)
- [08_locales_CS.png](08_locales_CS.png) y [08_locales_CS.pdf](08_locales_CS.pdf)
- [09_costo_por_pasada_CS.png](09_costo_por_pasada_CS.png) y [09_costo_por_pasada_CS.pdf](09_costo_por_pasada_CS.pdf)

## Huellas de los datos

- `experimentoA.csv`: `80a0851cb86135ba0c53a9019ec3aea6172bbe80a0ca0d287f56517ebf9d1724`
- `experimentoB.csv`: `a4f63999d006876b8d9e80975b9373509ab04bb999f8d62b9919646505658060`
- `experimentoC.csv`: `9ee2e0739e3a354e8178a47d8c13d6191fffb93dcc6e454adacfc011ea3b87ca`
