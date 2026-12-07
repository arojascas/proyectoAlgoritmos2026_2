# Protocolo de C y complemento de SH con M=600

Este experimento usa el simulador sin modificar los algoritmos originales.
Se conserva la notación del informe: n=d, K=|C|=c^d y M=|Q|.
No se usa Colab ni se mide el LLM.

## C1: presupuesto de Successive Halving

Se usan d=6,7,8,9,10, c=2, M=600, r=24, k=4 y pRegla=0.6.
Para cada tamaño se generan 20 instancias, con semillas 100 a 119.
Cada instancia tiene una referencia de fuerza bruta y tres variantes:
m0=1,2,4. El óptimo se calcula una vez por instancia.
La semilla de búsqueda coincide con la semilla de instancia.

Con m0=1 hay cinco tamaños ejecutables: la última muestra máxima es 512.
Con m0=2, d=10 requiere 1024 preguntas y se omite.
Con m0=4, d=9 y d=10 requieren 1024 y 2048, y se omiten.
El CSV conserva las 60 omisiones con motivo y sin tiempos ni consultas ficticios.
Se esperan 100 referencias exactas y 240 búsquedas SH ejecutadas.
No se altera SH, no se repiten preguntas para completar muestras y no se aumenta M
solo en algunas variantes para hacerlas caber.

Se compara precisión, razón respecto al óptimo, frecuencia de óptimos, consultas
y tiempo de búsqueda. La identidad E=K*m0*log2(K), donde E cuenta consultas, se comprueba en cada fila
ejecutada. Se varía el presupuesto mediante m0, no el factor de descarte.

## C2: óptimos locales de Coordinate Search

Se usan d=8, c=3, M=600, r=24, k=4, pRegla=0.6 e I=20.
Se generan 30 instancias, semillas 200 a 229. Para cada instancia se ejecuta
fuerza bruta y CS con m=50 y m=600. Las dos búsquedas parten de la misma
configuración aleatoria, con semillaInicio=10000+semillaInstancia.
Cada búsqueda conserva su muestra fija con semillaAlgoritmo=semillaInstancia.

Tras terminar la búsqueda se comprueba la configuración y sus d*(c-1)=16
vecinos, tanto en la muestra como en Q completo. No se confunde convergencia
en 50 preguntas con un óptimo local sobre las 600. Un óptimo local es débil:
puede haber empates, pero no un vecino estrictamente mejor.

El diagnóstico usa un oráculo separado. Con m=50 añade 17*(600+50)=11050
consultas; con m=600 reutiliza el puntaje completo y añade 17*600=10200.
Sus consultas y tiempo están en consultasDiagnostico y tiempoDiagnosticoSeg.
No se suman al costo de búsqueda ni se ocultan como consultas gratuitas.
La evaluación final de calidad del módulo base sigue costando M consultas
adicionales, separadas de la búsqueda.

La clasificación atascoLocalSuboptimo exige dos comprobaciones: ningún vecino
mejora en Q y la precisión es menor que el óptimo global exacto. En una búsqueda
con muestra pequeña también se registra si existe un vecino mejor en Q.
Llegar al límite de I no se interpreta automáticamente como convergencia.

Se esperan 30 referencias exactas y 60 búsquedas CS. En total C contiene
490 registros: 430 ejecuciones y 60 omisiones. Las razones con óptimo cero
se dejan vacías y no entran en medias.

## Reproducción

Desde la raíz del repo:

```powershell
python -B -X utf8 codigo/experimentoC.py
```

Reemplaza experimentoC.csv y resumenC.md y actualiza el entorno de este protocolo.
Los algoritmos se ejecutan secuencialmente; su orden se mezcla con semillaOrden
igual a 30000+semillaInstancia y se conserva en ordenEjecucion.
El calentamiento y las auditorías posteriores no forman parte de las mediciones.
Las desviaciones son muestrales (ddof=1), sobre distintas instancias.

## Entorno de la corrida

- Inicio UTC: 2026-12-07T22:42:15.944609+00:00
- Python: 3.14.7. Sistema: Windows-11-10.0.26200-SP0.
- CPU local, sin GPU. Una ejecución por instancia y variante, tras calentamiento.
- SHA-256 `prompt_opt.py`: `5ebb0f62982055bfad0815f833a47abee5884c9fe56cdcffc8e591ad0e0b65d7`
- SHA-256 `experimentos.py`: `43173824cc3f834a5207c7a3309c98c2da2b1681ef6fdf41b5723e4c5151b7c9`
- SHA-256 `experimentoC.py`: `4a4f1e86d93d6307fa9e721ba01b270926b53b56121e79cb0e3660e2ec7e4b75`
