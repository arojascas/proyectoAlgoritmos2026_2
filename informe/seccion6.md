# 6. Validación experimental

Esta sección reúne las mediciones locales de los experimentos A, B y C sobre
el simulador de cobertura. Los algoritmos exactos permiten conocer el óptimo
de cada instancia y medir cuánto pierden los heurísticos a cambio de usar
menos consultas. Las cifras no son precisiones de un modelo de lenguaje real.

## 6.1. Entorno, notación y medición

Las corridas se realizaron en Windows 11, con Python 3.14.7, un procesador
Intel Core i5-1135G7 a 2.40 GHz, ocho procesadores lógicos y aproximadamente
19.77 GiB de memoria física visible. Se usó CPU, sin GPU. La generación de
datos y las búsquedas solo necesitan la biblioteca estándar. Las figuras se
generaron con Matplotlib 3.11.2 y se exportaron en PNG de 300 dpi y PDF vectorial.

Se conserva la notación de la sección 1.3 del borrador: $n=d$ es el número de
categorías, $c$ el número de opciones por categoría, $K=|C|=c^d$ el número
de configuraciones y $M=|Q|$ el número de instancias. Por tanto, el tamaño
tomado del repositorio del curso se escribe $d=5,c=8,M=100,K=32768$.
Si el notebook llama `n` al tamaño del lote, ese parámetro corresponde a
nuestro $M$, no al $n=d$ del análisis asintótico.
La columna `n` de los CSV de A y B se corrigió para respetar esta convención.

Cada opción cubre un subconjunto de un universo de $r$ reglas. Una
configuración acierta una instancia solo cuando cubre todas sus reglas.
Los experimentos usan $k=4$ reglas por instancia y `pRegla=0.6`.
La precisión es la fracción de aciertos sobre las $M$ instancias generadas.

Denotamos por $E$ el número de consultas de búsqueda, para no confundirlo
con el conjunto $Q$. Cada llamada a `Oraculo.acierta()` cuenta una consulta,
incluso si repite una configuración y una pregunta. Se registra también:

- La configuración final, los aciertos, los parámetros y las semillas.
- El tiempo de búsqueda, medido con `time.perf_counter()`.
- Los nodos visitados, las ramas podadas y las comprobaciones de las cotas
  cuando corresponde.
- Las $M$ consultas y el tiempo adicionales usados para medir la calidad
  final. No participan en la elección de la configuración.

La evaluación final del simulador usa el mismo $Q$, no una partición
independiente de validación. La poda conoce directamente las reglas del
simulador: calcular una cota cuesta $M$ comprobaciones, registradas aparte
del oráculo y reflejadas en el tiempo. Ese acceso no está disponible en un
LLM de caja negra.

Cada método se ejecutó una vez por instancia y variante, tras un calentamiento
pequeño excluido de los CSV. El orden de ejecución se mezcló con una semilla
fija y quedó registrado. Las tablas muestran media y desviación estándar
muestral (`ddof=1`) entre distintas instancias. No son intervalos de confianza
ni repeticiones temporales de una misma instancia.

## 6.2. Diseño de los experimentos

| Experimento | Parámetros | Instancias y semillas |
| --- | --- | --- |
| A: calidad | $d=6,c=2,M=40,r=24$ | 30 instancias, semillas 0 a 29 |
| B: categorías | $d=4,\ldots,10;c=2,M=40,r=24$ | 5 por tamaño, semillas 0 a 4 |
| B: opciones | $d=5;c=2,3,4,8;M=100,r=24$ | 3 por tamaño, semillas 0 a 2 |
| B: reglas | $d=5,c=3,M=100;r=8,16,24,32$ | 3 por tamaño, semillas 0 a 2 |
| C1: presupuesto SH | $d=6,\ldots,10;c=2,M=600,r=24$ | 20 por tamaño, semillas 100 a 119 |
| C2: óptimos locales CS | $d=8,c=3,M=600,r=24$ | 30, semillas 200 a 229 |

En A se ejecutaron los cinco métodos. SH usó $m_0=1$; CS usó $m=40,I=10$
y un inicio aleatorio con `semillaInicio=10000+semillaInstancia`. En B,
CS usó $m=\min(50,M),I=10$ e inicio de ceros.
Las búsquedas se comparan por calidad y costo observado, no bajo un presupuesto
idéntico. Por ejemplo, CS puede gastar más consultas que fuerza bruta en
espacios pequeños si revisa repetidamente las mismas opciones.

En C1 se probaron $m_0=1,2,4$. Con $m_0=1$, los cinco tamaños caben en
$M=600$; la muestra final más grande es 512. Con $m_0=2$ no cabe $d=10$;
con $m_0=4$ no caben $d=9$ ni $d=10$. Esas variantes no se ejecutaron.
El CSV guarda el motivo de cada omisión y deja vacíos tiempo, precisión y
consultas medidas. No se usaron ceros ni valores teóricos como si fueran
mediciones.

En C2 se compararon $m=50$ y $m=600$, con $I=20$. Cada par compartió
instancia e inicio aleatorio, con semilla 10000 más la semilla de instancia.
Se comprobó después el vecindario completo de cada solución.

A produjo 150 ejecuciones. B produjo 254 ejecuciones y 41 omisiones de SH.
C produjo 430 ejecuciones y 60 omisiones de SH, incluyendo sus 130 referencias
exactas. Los protocolos completos están en
[`protocoloAB.md`](../resultados/protocoloAB.md) y
[`protocoloC.md`](../resultados/protocoloC.md).

## 6.3. Experimento A: calidad frente al óptimo

Fuerza bruta calculó el óptimo en cada una de las 30 instancias. Las dos
versiones de backtracking coincidieron con él en todos los casos.
Para los heurísticos se midieron la razón $p/p^*$, la brecha aditiva
$p^*-p$ y la frecuencia con que alcanzaron el óptimo.
Si $p^*=0$, la razón se deja vacía por ser $0/0$, pero la brecha y la
comparación de aciertos siguen definidas. En A no se presentó ese caso.

| Método | Precisión | Razón $p/p^*$ | Óptimos | Consultas de búsqueda |
| --- | ---: | ---: | ---: | ---: |
| Fuerza bruta | 0.364 +/- 0.168 | 1.000 +/- 0.000 | 30/30 | 2560.0 +/- 0.0 |
| BT sin poda | 0.364 +/- 0.168 | 1.000 +/- 0.000 | 30/30 | 2560.0 +/- 0.0 |
| BT con poda | 0.364 +/- 0.168 | 1.000 +/- 0.000 | 30/30 | 461.3 +/- 276.1 |
| SH, $m_0=1$ | 0.326 +/- 0.188 | 0.857 +/- 0.184 | 13/30 | 384.0 +/- 0.0 |
| CS, $m=40$ | 0.342 +/- 0.189 | 0.898 +/- 0.216 | 22/30 | 1104.0 +/- 312.6 |

La poda conservó la solución exacta y ahorró en promedio
64.46% +/- 13.25 puntos porcentuales de nodos y
81.98% +/- 10.78 puntos porcentuales de consultas respecto al recorrido sin poda.
La diferencia entre ambos ahorros se debe a que solo las hojas consultan el
oráculo en las $M$ instancias, mientras todos los nodos visitados cuentan
en el árbol.

SH fue el método de menor número de consultas en este conjunto, pero encontró
el óptimo en menos de la mitad de las instancias. CS obtuvo una razón media
mayor y más óptimos, a costa de más consultas. Estas razones son resultados
empíricos sobre las instancias elegidas, no cotas de aproximación demostradas.

![Figura 1. Calidad frente al óptimo en A](../resultados/figuras/04_calidad_A.png)

La figura 1 muestra la dispersión que oculta una sola media. La línea
discontinua en 1 representa el óptimo exacto. Los descensos de SH son
compatibles con eliminar una buena configuración en una ronda de muestra
pequeña. La calidad de CS tampoco es uniforme pese a usar las 40 preguntas,
lo que motiva la prueba de óptimos locales de C2.

## 6.4. Experimento B: escalabilidad y contraste con la teoría

Para fuerza bruta y BT sin poda se verificó la identidad $E=M c^n$.
Con $c=2,M=40$, las consultas aumentaron de 640 en $n=4$ a 40960 en
$n=10$: un factor 64 por añadir seis categorías.
BT sin poda visitó exactamente $\sum_{j=0}^{n}c^j$ nodos.

![Figura 2. Escalabilidad al aumentar categorías](../resultados/figuras/01_escalabilidad_d.png)

Las curvas de consultas de la figura 2 confirman esos conteos exponenciales
en $n$, con $c$ fijo. La versión con poda explora menos nodos, pero el
ahorro depende de la instancia. En esta implementación `poda=False` desactiva
también el cálculo de cotas. Por eso no se debe sumar $M$ operaciones de
cota a cada nodo interno de la corrida sin poda al interpretar la sección 2.
La identidad de consultas $M c^n$ no cambia.

En el simulador una consulta reconstruye la cobertura de $d$ opciones.
Por eso los segundos no tienen por qué ser proporcionales solo a $E$.
Las guías discontinuas temporales usan $\alpha E d$, y para SH
$\alpha(E d+K\log_2K)$, reconociendo además la ordenación de candidatos.
$\alpha$ se fija con el menor tamaño de cada serie, no mediante un ajuste
de todos los puntos. Son guías de orden, no cotas numéricas demostradas ni
predicciones de segundos de un LLM. No se impone una guía a BT con poda.

![Figura 3. Escalabilidad al aumentar opciones](../resultados/figuras/02_escalabilidad_c.png)

Con $d=5$ fijo, pasar de $c=2$ a $c=8$ multiplica $K=c^5$ por 1024.
Las consultas exhaustivas pasan de 3200 a 3276800 por instancia.
En el punto $d=5,c=8,M=100$, los tres exactos obtuvieron precisiones
0.90, 0.77 y 0.70 para las semillas 0, 1 y 2, respectivamente.
CS obtuvo 0.70, 0.65 y 0.47, con 4000 consultas por corrida.
El costo exhaustivo se midió realmente; no fue sustituido por una estimación.
Como $d$ está fijo en este barrido, el crecimiento en $c$ es $c^5$,
no una prueba de crecimiento exponencial en $c$.

![Figura 4. Variación del universo de reglas](../resultados/figuras/03_escalabilidad_r.png)

En la figura 4 las consultas exhaustivas permanecen en 24300 al variar
$r=8,16,24,32$, pues $d,c,M$ no cambian. Sí cambia el generador y puede
cambiar la precisión y la eficacia de la poda. Las máscaras se guardan en
enteros de Python. Este intervalo corto de $r$ no basta para concluir
crecimiento temporal lineal ni independencia general respecto a $r$.

![Figura 5. Nodos visitados con y sin poda](../resultados/figuras/05_poda.png)

La figura 5 compara el recorrido medido con la identidad del árbol completo.
Contar ramas cortadas no equivale a contar todos los nodos evitados:
una sola rama podada puede contener un subárbol grande. Se usa el ahorro
relativo de nodos respecto a BT sin poda sobre la misma instancia.

![Figura 6. Consultas de CS por pasada](../resultados/figuras/09_costo_por_pasada_CS.png)

La figura 6 divide las consultas medidas de CS por sus pasadas reales.
Los puntos coinciden con $d c m$, como en la sección 4. El costo por pasada
crece linealmente en $n=d$ cuando $c,m$ se fijan. El costo total depende
también de cuántas pasadas se den, y en segundos aparece el trabajo interno
del simulador. No se afirma que los segundos de CS sean lineales en $n$.

SH solo cabía en tres tamaños del barrido de categorías de B, porque
$M=40$. Las omisiones no indican falta de tiempo: la última muestra pedida
por el algoritmo era mayor que la población de preguntas. C1 resuelve la
limitación experimental con cinco tamaños factibles y $M=600$.

## 6.5. Experimento C1: presupuesto y cinco tamaños de SH

![Figura 7. SH con M=600 en cinco tamaños](../resultados/figuras/06_halving600.png)

Con $m_0=1$, SH se ejecutó en $n=6,7,8,9,10$, con 20 semillas por tamaño.
Las consultas fueron 384, 896, 2048, 4608 y 10240, respectivamente.
En todas las corridas coincidieron con $K m_0\log_2K$, la identidad de la
sección 3. No depende de usar las $M$ preguntas en cada ronda, pero sí
requiere que la muestra final quepa en $M$.

![Figura 8. Presupuesto y calidad de SH](../resultados/figuras/07_presupuesto_SH.png)

La figura 8 omite visualmente las combinaciones inviables, en lugar de
dibujarlas con precisión cero. Para $n=8$, donde caben los tres presupuestos,
se obtuvo:

| $m_0$ | Consultas | Razón $p/p^*$ | Óptimos |
| ---: | ---: | ---: | ---: |
| 1 | 2048 | 0.913 +/- 0.094 | 9/20 |
| 2 | 4096 | 0.949 +/- 0.084 | 12/20 |
| 4 | 8192 | 0.960 +/- 0.095 | 13/20 |

En este tamaño, más consultas mejoraron la razón media y la frecuencia de
óptimos. No es una regla para todas las semillas o tamaños. Por ejemplo,
en $n=6$, pasar de $m_0=2$ a $m_0=4$ elevó la razón media de 0.946 a
0.951, pero redujo los óptimos encontrados de 15/20 a 13/20. Las muestras,
los empates y las eliminaciones cambian al variar $m_0$.

## 6.6. Experimento C2: óptimos locales de CS

Después de cada búsqueda se evaluaron la solución final y sus 16 vecinos de
una coordenada sobre la muestra usada y sobre las 600 instancias.
Aquí un óptimo local es débil: ningún vecino es estrictamente mejor,
aunque puede haber empates.

| $m$ | Óptimos globales | Locales subóptimos en $Q$ | Subóptimos con vecino mejor en $Q$ | Razón $p/p^*$ | Consultas de búsqueda |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 7/30 | 8/30 | 15/30 | 0.867 +/- 0.149 | 3280.0 +/- 1088.6 |
| 600 | 12/30 | 18/30 | 0/30 | 0.905 +/- 0.107 | 39840.0 +/- 8183.8 |

![Figura 9. Clasificación del vecindario completo de CS](../resultados/figuras/08_locales_CS.png)

Las 60 búsquedas terminaron por una pasada sin cambios, no por agotar $I=20$.
Sin embargo, con $m=50$, la mitad de las soluciones tenía una mejora de una
coordenada en $Q$ que la muestra no permitió aprovechar.
No sería correcto clasificar esas 15 corridas como óptimos locales del
problema completo solo porque el algoritmo declaró convergencia.

Con $m=600$ no hay ruido de muestreo respecto al objetivo finito de estas
600 instancias. Las 18 soluciones subóptimas sí son óptimos locales
verificados. Esto muestra que evaluar más preguntas no elimina la limitación
de cambiar una categoría a la vez. Las reglas todo-o-nada pueden exigir
cambios conjuntos que no se ven como una mejora individual.
El ejemplo formal de la sección 4 ilustra ese mecanismo; el experimento
verifica la existencia de atascos, no prueba que todos tengan la misma causa.

Usar las 600 preguntas encontró más óptimos globales, pero aumentó las
consultas de búsqueda medias de 3280 a 39840. El diagnóstico del vecindario
añadió 11050 consultas por corrida con $m=50$ y 10200 con $m=600$.
Ese costo se registró aparte, al igual que las 600 consultas finales de
calidad, y no se incluyó silenciosamente en el costo del algoritmo.

## 6.7. Comprobaciones, límites y reproducción

Las pruebas comprueban las fórmulas de consultas, la coincidencia de los
exactos, la cobertura del protocolo, las omisiones, la reproducción de los
heurísticos y el diagnóstico de vecinos. Los óptimos guardados se revisan
con una enumeración independiente, que calcula uniones y aciertos sin usar
el oráculo de búsqueda. También se comprueba que los PNG y PDF se abran,
que los PNG tengan 300 dpi y que las huellas de los CSV coincidan con las
fuentes de las figuras. El registro completo está en
[`pruebasLocales.md`](../resultados/registros/pruebasLocales.md).

Las semillas reproducen datos, configuraciones y conteos, no tiempos
idénticos. Los tiempos inferiores a un milisegundo son sensibles al ruido del
equipo. Las pocas semillas de B sirven para describir estas curvas, no para
probar por sí solas un resultado asintótico. Tampoco se deduce una garantía
de aproximación de las razones medias medidas en A o C.

Las precisiones del modelo de cobertura no predicen las del LLM. El punto
con 32768 configuraciones comparte dimensiones con el repositorio del curso,
pero sus reglas son sintéticas. La corrida completa de Colab, su validación
independiente y `entrega.json` permanecen pendientes por decisión del equipo.
Esta sección no los presenta como resultados ya obtenidos.

Desde la raíz del repositorio:

```powershell
python -B -X utf8 codigo/experimentos.py
python -B -X utf8 codigo/experimentoC.py
python -m pip install -r requirements.txt
python -B -X utf8 codigo/graficas.py
python -B -X utf8 -m unittest discover -s codigo -p "test_*.py" -v
```

Los dos primeros comandos vuelven a medir y reemplazan sus CSV; para rehacer
solo las figuras basta el tercero y el cuarto. Los protocolos conservan las
versiones, las semillas y las huellas del código. Los resúmenes de
[A y B](../resultados/resumenAB.md) y [C](../resultados/resumenC.md) contienen
las tablas completas. El borrador DOCX original no se modificó: este Markdown
está listo para revisión e integración, no sustituye el PDF final.
