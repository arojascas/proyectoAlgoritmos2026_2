import hashlib
import math
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from experimentoC import leerC
from experimentos import leerResultados
from prompt_opt import algoritmosDisponibles, costoSuccessiveHalving


# ------------------------------------------------------ nombres y colores
nombres = {
    "fuerzaBruta": "Fuerza bruta", "backtrackingSinPoda": "BT sin poda",
    "backtrackingConPoda": "BT con poda", "successiveHalving": "SH",
    "coordinateSearch": "CS",
}
colores = dict(zip(algoritmosDisponibles, ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00")))
nombresFiguras = (
    "01_escalabilidad_d", "02_escalabilidad_c", "03_escalabilidad_r",
    "04_calidad_A", "05_poda", "06_halving600", "07_presupuesto_SH",
    "08_locales_CS", "09_costo_por_pasada_CS",
)


# ------------------------------------------------------ series de datos y teoria
def serie(filas, eje, valor):
    """
    Agrupa medidas por eje. Las omisiones nunca entran como ceros.
    """
    grupos = {}
    for fila in filas:
        if fila["estado"] == "ejecutado":
            y = valor(fila)
            if y is not None:
                grupos.setdefault(fila[eje], []).append(y)
    x = sorted(grupos)
    return x, [statistics.mean(grupos[k]) for k in x]


def consultasTeoria(fila):
    """
    Calcula las identidades de consultas sin usar los tiempos medidos.
    """
    a = fila["algoritmo"]
    if a in ("fuerzaBruta", "backtrackingSinPoda"):
        return fila["M"] * fila["K"]
    if a == "successiveHalving":
        return costoSuccessiveHalving(fila["K"], fila["m0"])["consultas"]
    if a == "coordinateSearch":
        return fila["pasadas"] * fila["d"] * fila["c"] * fila["m"]
    return None


def trabajoTemporal(fila):
    """
    Da una guia de orden del simulador, no una prediccion exacta de segundos.
    """
    q = consultasTeoria(fila)
    if q is None:
        return None
    if fila["algoritmo"] == "successiveHalving":
        return q * fila["d"] + fila["K"] * math.log2(fila["K"])
    return q * fila["d"]


def _guardar(figura, carpeta, nombre):
    """
    Exporta PNG de 300 dpi y PDF vectorial sin fechas variables en el PDF.
    """
    figura.savefig(carpeta / f"{nombre}.png", dpi=300, bbox_inches="tight")
    figura.savefig(carpeta / f"{nombre}.pdf", bbox_inches="tight",
                   metadata={"Title": nombre, "Creator": "Proyecto de algoritmos",
                             "CreationDate": None, "ModDate": None})
    plt.close(figura)


def _costos(filas, eje, etiqueta, titulo, carpeta, nombre, logX=False):
    """
    Dibuja medias medidas e identidades de consultas y guias temporales.
    """
    figura, ejes = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained")
    for algoritmo in algoritmosDisponibles:
        grupo = [f for f in filas if f["algoritmo"] == algoritmo]
        color = colores[algoritmo]
        for ax, campo in zip(ejes, ("consultasBusqueda", "tiempoBusquedaSeg")):
            x, y = serie(grupo, eje, lambda f: f[campo])
            if x:
                ax.plot(x, y, "o-", color=color, label=nombres[algoritmo], markersize=4)
        x, teoricas = serie(grupo, eje, consultasTeoria)
        if x:
            ejes[0].plot(x, teoricas, "--", color=color, linewidth=1.3,
                         label=f"E teórica: {nombres[algoritmo]}")
        x, trabajo = serie(grupo, eje, trabajoTemporal)
        _, tiempos = serie(grupo, eje, lambda f: f["tiempoBusquedaSeg"])
        if len(x) >= 2 and trabajo[0] > 0:
            alfa = tiempos[0] / trabajo[0]
            ejes[1].plot(x, [alfa * t for t in trabajo], "--", color=color,
                         linewidth=1.3, label=f"Guía temporal: {nombres[algoritmo]}")
    for ax in ejes:
        ax.set_xlabel(etiqueta)
        ax.set_yscale("log")
        if logX:
            ax.set_xscale("log", base=2)
        ax.grid(True, which="both", alpha=0.22)
        ax.legend(fontsize=7)
    ejes[0].set_ylabel("Consultas de búsqueda E")
    ejes[1].set_ylabel("Tiempo de búsqueda (s)")
    figura.suptitle(titulo, fontsize=12)
    _guardar(figura, carpeta, nombre)


# ------------------------------------------------------ graficas de A y B
def graficarAB(a, b, carpeta):
    """
    Grafica escalabilidad, calidad y poda usando las mediciones de A y B.
    """
    for barrido, eje, etiqueta, titulo, nombre in (
        ("d", "d", "n=d (categorías)", "B: c=2, M=40, r=24", nombresFiguras[0]),
        ("c", "K", "|C|=c^5", "B: d=5, M=100, r=24", nombresFiguras[1]),
        ("r", "r", "r (reglas)", "B: d=5, c=3, M=100", nombresFiguras[2]),
    ):
        _costos([f for f in b if f["barrido"] == barrido], eje, etiqueta, titulo,
                carpeta, nombre, logX=barrido == "c")

    figura, ax = plt.subplots(figsize=(7.5, 4.6), layout="constrained")
    datos = [[f["razonOptimo"] for f in a if f["algoritmo"] == algoritmo
              and f["razonOptimo"] is not None]
             for algoritmo in ("successiveHalving", "coordinateSearch")]
    ax.boxplot(datos, tick_labels=["SH, m0=1", "CS, m=40"], showmeans=True)
    ax.axhline(1, color="black", linestyle="--", label="Óptimo exacto: razón 1")
    ax.set_ylabel("Precisión / precisión óptima")
    ax.set_ylim(-0.03, 1.08)
    ax.set_title("A: 30 instancias, d=6, c=2, M=40")
    ax.grid(axis="y", alpha=0.22)
    ax.legend(fontsize=9)
    _guardar(figura, carpeta, nombresFiguras[3])

    figura, ax = plt.subplots(figsize=(7.5, 4.6), layout="constrained")
    filas = [f for f in b if f["barrido"] == "d"]
    for algoritmo in ("backtrackingSinPoda", "backtrackingConPoda"):
        x, y = serie([f for f in filas if f["algoritmo"] == algoritmo], "d", lambda f: f["nodos"])
        ax.plot(x, y, "o-", color=colores[algoritmo], label=nombres[algoritmo])
    x = sorted({f["d"] for f in filas})
    ax.plot(x, [sum(2 ** j for j in range(d + 1)) for d in x], "k--",
            label="Sin poda: suma de 2^j, j=0..n")
    ax.set(xlabel="n=d (categorías)", ylabel="Nodos visitados (incluida la raíz)",
           title="B: efecto de la poda, c=2, M=40")
    ax.set_yscale("log", base=2)
    ax.grid(True, alpha=0.22)
    ax.legend(fontsize=9)
    _guardar(figura, carpeta, nombresFiguras[4])

    figura, ax = plt.subplots(figsize=(7.5, 4.6), layout="constrained")
    cs = [f for f in filas if f["algoritmo"] == "coordinateSearch"]
    x, y = serie(cs, "d", lambda f: f["consultasBusqueda"] / f["pasadas"])
    ax.plot(x, y, "o", markersize=8, markerfacecolor="none", color=colores["coordinateSearch"],
            label="CS: consultas / pasadas medidas")
    ax.plot(x, [d * 2 * 40 for d in x], "k--", label="Teoría por pasada: n*c*m")
    ax.set(xlabel="n=d (categorías)", ylabel="Consultas por pasada",
           title="B: costo por pasada de CS, c=2, m=40")
    ax.grid(True, alpha=0.22)
    ax.legend(fontsize=9)
    _guardar(figura, carpeta, nombresFiguras[8])


# ------------------------------------------------------ graficas de C
def graficarC(c, carpeta):
    """
    Compara cinco tamanos de SH y clasifica las soluciones locales de CS.
    """
    sh = [f for f in c if f["barrido"] == "presupuestoSH"]
    base = [f for f in sh if f["algoritmo"] == "fuerzaBruta" or f["m0"] == 1]
    _costos(base, "d", "n=d (categorías)", "C1: c=2, M=600; SH con m0=1",
            carpeta, nombresFiguras[5])

    figura, ejes = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
    for d in range(6, 11):
        grupo = [f for f in sh if f["algoritmo"] == "successiveHalving" and f["d"] == d]
        x, y = serie(grupo, "m0", lambda f: f["razonOptimo"])
        ejes[0].plot(x, y, "o-", label=f"n={d}")
        x, y = serie(grupo, "m0", lambda f: int(f["encontroOptimo"]))
        ejes[1].plot(x, y, "o-", label=f"n={d}")
    for ax in ejes:
        ax.set_xticks([1, 2, 4])
        ax.set_xlabel("m0 (muestra inicial)")
        ax.set_ylim(-0.03, 1.05)
        ax.grid(True, alpha=0.22)
        ax.legend(fontsize=8)
    ejes[0].set_ylabel("Razón media frente al óptimo")
    ejes[1].set_ylabel("Fracción de óptimos encontrados")
    figura.suptitle("C1: presupuesto de SH, 20 instancias por tamaño, M=600")
    _guardar(figura, carpeta, nombresFiguras[6])

    figura, ax = plt.subplots(figsize=(9, 4.8), layout="constrained")
    clases = [
        ("Óptimo global", lambda f: f["encontroOptimo"], "#0072B2"),
        ("Local subóptimo en Q", lambda f: f["atascoLocalSuboptimo"], "#D55E00"),
        ("Subóptimo con vecino mejor en Q", lambda f: not f["encontroOptimo"]
         and not f["optimoLocalCompleto"], "#009E73"),
    ]
    for i, (nombre, condicion, color) in enumerate(clases):
        frecuencias = []
        for m in (50, 600):
            grupo = [f for f in c if f["barrido"] == "localesCS" and f["m"] == m]
            frecuencias.append(sum(condicion(f) for f in grupo) / len(grupo))
        ax.bar([j + (i - 1) * 0.24 for j in range(2)], frecuencias, width=0.24,
               color=color, label=nombre)
    ax.set_xticks([0, 1], ["m=50", "m=600"])
    ax.set(ylabel="Frecuencia sobre 30 instancias", ylim=(0, 1.05),
           title="C2: vecindario verificado en Q completo (M=600, n=d=8)")
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.grid(axis="y", alpha=0.22)
    ax.legend(fontsize=8)
    _guardar(figura, carpeta, nombresFiguras[7])


def generarFiguras(carpeta):
    """
    Genera las nueve figuras y registra el origen de los datos.
    """
    carpeta = Path(carpeta)
    destino = carpeta / "figuras"
    destino.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "pdf.fonttype": 42})
    a = leerResultados(carpeta / "experimentoA.csv")
    b = leerResultados(carpeta / "experimentoB.csv")
    c = leerC(carpeta / "experimentoC.csv")
    graficarAB(a, b, destino)
    graficarC(c, destino)
    lineas = [
        "# Figuras de la validación experimental", "",
        f"Generadas con Matplotlib {matplotlib.__version__}, backend Agg.",
        "Cada figura se entrega en PNG de 300 dpi y PDF vectorial.",
        "Las curvas muestran medias entre semillas. Las desviaciones están en los resúmenes.", "",
        "## Lectura de las curvas", "",
        "01 a 03 muestran B: categorías, opciones y reglas. 06 completa SH con cinco tamaños y M=600.",
        "En consultas, las líneas discontinuas son identidades exactas, no regresiones.",
        "E denota el número de consultas; Q sigue siendo el conjunto de instancias del informe.",
        "FB y BT sin poda: E=M*K. SH: suma de rondas, igual a K*m0*log2(K) si K es potencia de dos.",
        "CS: E=P*d*c*m con las pasadas P observadas. No predice P ni garantiza un costo fijo.",
        "BT con poda se grafica como medición; no tiene una identidad exacta independiente del recorrido.",
        "",
        "En tiempos, las discontinuas son guías de orden ajustadas solo en el menor tamaño de cada serie.",
        "FB, BT sin poda y CS usan alpha*E*d. SH usa alpha*(E*d+K*log2(K)).",
        "El factor d reconoce que cada llamada reconstruye la cobertura de d opciones.",
        "No son cotas numéricas demostradas ni predicciones de segundos del LLM.",
        "No se ajusta una guía para BT con poda ni para series con un único punto.",
        "En r, las guías no modelan el costo de enteros de tamaño arbitrario.",
        "",
        "04 es la distribución de razones de calidad de A; la línea 1 es la referencia exacta.",
        "05 compara nodos y la identidad del árbol completo sin poda.",
        "07 muestra el presupuesto de SH. Los puntos ausentes son variantes que no caben en M=600.",
        "08 clasifica por el vecindario completo de Q, no por la mera convergencia en una muestra.",
        "09 verifica costo de CS por pasada; no supone que todas las instancias den las mismas pasadas.",
        "", "## Archivos", "",
    ]
    for nombre in nombresFiguras:
        lineas.append(f"- [{nombre}.png]({nombre}.png) y [{nombre}.pdf]({nombre}.pdf)")
    lineas += ["", "## Huellas de los datos", ""]
    for nombre in ("experimentoA.csv", "experimentoB.csv", "experimentoC.csv"):
        lineas.append(f"- `{nombre}`: `{hashlib.sha256((carpeta / nombre).read_bytes()).hexdigest()}`")
    lineas.append("")
    (destino / "LEEME.md").write_text("\n".join(lineas), encoding="utf-8")
    return destino


if __name__ == "__main__":
    print(generarFiguras(Path(__file__).resolve().parent.parent / "resultados"))
