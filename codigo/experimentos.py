import csv
import hashlib
import json
import math
import os
import platform
import random
import statistics
from datetime import datetime, timezone
from pathlib import Path

from prompt_opt import (
    algoritmosDisponibles,
    camposResultado,
    costoSuccessiveHalving,
    ejecutarAlgoritmo,
    generarInstancia,
)


# ------------------------------------------------------ columnas del registro
camposExperimento = (
    "experimento", "barrido", "estado", "motivo", "n", "tamanoC",
    "modoInicio", "semillaInicio", "semillaOrden", "ordenEjecucion",
    "muestraMaximaSH", "precisionOptima", "aciertosOptimos", "razonOptimo",
    "brechaOptimo", "encontroOptimo", "ahorroNodos", "ahorroConsultas",
    "formulaConsultas", "consultasTeoricas", "cotaConsultas",
    "nodosTeoricos", "razonConsultas",
) + camposResultado

camposEnteros = {
    "n", "tamanoC", "semillaInicio", "semillaOrden", "ordenEjecucion",
    "muestraMaximaSH", "aciertosOptimos", "consultasTeoricas", "cotaConsultas",
    "nodosTeoricos", "d", "c", "K", "M", "r", "k", "semillaInstancia",
    "semillaAlgoritmo", "m0", "m", "I", "aciertos", "consultasBusqueda",
    "consultasValidacion", "consultasTotales", "nodos", "podados",
    "cotasCalculadas", "comprobacionesCota", "rondas", "pasadas",
}
camposDecimales = {
    "precisionOptima", "razonOptimo", "brechaOptimo", "ahorroNodos",
    "ahorroConsultas", "razonConsultas", "pRegla", "precision",
    "tiempoBusquedaSeg", "tiempoValidacionSeg", "tiempoTotalSeg",
}


# ------------------------------------------------------ protocolo de los casos
def _crearCaso(experimento, barrido, d, c, M, r, semilla, m, modoInicio):
    """
    Define una instancia y los parametros de busqueda sin ejecutarla.
    """
    return {
        "experimento": experimento, "barrido": barrido, "d": d, "c": c,
        "M": M, "r": r, "k": 4, "pRegla": 0.6, "semilla": semilla,
        "m0": 1, "m": m, "I": 10, "modoInicio": modoInicio,
    }


def casosExperimentoA(semillas=range(30)):
    """
    Prepara 30 instancias pequenas con optimo calculable.
    """
    return [_crearCaso("A", "calidad", 6, 2, 40, 24, s, 40, "aleatorio")
            for s in semillas]


def casosExperimentoB(semillasD=range(5), semillasOtros=range(3)):
    """
    Varia d, c y r por separado e incluye el punto d=5, c=8, M=100.
    """
    semillasD, semillasOtros = tuple(semillasD), tuple(semillasOtros)
    casos = [_crearCaso("B", "d", d, 2, 40, 24, s, 40, "ceros")
             for d in range(4, 11) for s in semillasD]
    casos += [_crearCaso("B", "c", 5, c, 100, 24, s, 50, "ceros")
              for c in (2, 3, 4, 8) for s in semillasOtros]
    casos += [_crearCaso("B", "r", 5, 3, 100, r, s, 50, "ceros")
              for r in (8, 16, 24, 32) for s in semillasOtros]
    return casos


# ------------------------------------------------------ costos y comprobaciones
def _agregarTeoria(fila):
    """
    Anota consultas exactas o cotas, sin confundirlas con tiempo de Python.
    """
    algoritmo = fila["algoritmo"]
    d, c, M, K = (fila[campo] for campo in ("d", "c", "M", "K"))
    if algoritmo in ("fuerzaBruta", "backtrackingSinPoda"):
        fila["formulaConsultas"] = "M*K"
        fila["consultasTeoricas"] = fila["cotaConsultas"] = M * K
        if algoritmo == "backtrackingSinPoda":
            fila["nodosTeoricos"] = sum(c ** j for j in range(d + 1))
    elif algoritmo == "successiveHalving":
        fila["formulaConsultas"] = "suma(candidatosRonda*m0*2**ronda)"
        costo = costoSuccessiveHalving(K, fila["m0"])
        fila["consultasTeoricas"] = fila["cotaConsultas"] = costo["consultas"]
        fila["muestraMaximaSH"] = costo["muestraMaxima"]
    elif algoritmo == "coordinateSearch":
        fila["formulaConsultas"] = "pasadas*d*c*m"
        fila["consultasTeoricas"] = fila["pasadas"] * d * c * fila["m"]
        fila["cotaConsultas"] = fila["I"] * d * c * fila["m"]
    else:
        fila["formulaConsultas"] = "depende de la poda; cota M*K"
        fila["cotaConsultas"] = M * K
    teoricas = fila["consultasTeoricas"]
    if fila["estado"] == "ejecutado" and teoricas:
        fila["razonConsultas"] = fila["consultasBusqueda"] / teoricas


def _exigir(condicion, mensaje):
    """
    Detiene la corrida si una medicion contradice las comprobaciones.
    """
    if not condicion:
        raise ValueError(mensaje)


def validarCaso(filas):
    """
    Comprueba calidad, consultas, nodos y omisiones de una misma instancia.
    """
    _exigir(len(filas) == 5 and {f["algoritmo"] for f in filas}
            == set(algoritmosDisponibles), "Faltan algoritmos o hay duplicados")
    referencia = next(f for f in filas if f["algoritmo"] == "fuerzaBruta")
    sinPoda = next(f for f in filas if f["algoritmo"] == "backtrackingSinPoda")
    clave = ("experimento", "barrido", "d", "c", "M", "r", "k", "pRegla", "semillaInstancia")
    for fila in filas:
        _exigir(all(fila[k] == referencia[k] for k in clave), "Se mezclaron instancias")
        d, c, M, K = (fila[k] for k in ("d", "c", "M", "K"))
        _exigir(K == c ** d and fila["tamanoC"] == K and fila["n"] == d,
                "Dimensiones inconsistentes")
        algoritmo = fila["algoritmo"]
        if fila["estado"] == "omitido":
            _exigir(algoritmo == "successiveHalving"
                    and costoSuccessiveHalving(K, fila["m0"])["muestraMaxima"] > M,
                    "Omision no justificada")
            _exigir(bool(fila["motivo"]) and all(fila[k] is None for k in
                    ("precision", "consultasBusqueda", "tiempoBusquedaSeg", "configuracion",
                     "razonOptimo", "ahorroNodos", "consultasTotales")),
                    "Una omision no puede simular una medicion")
            continue
        _exigir(fila["estado"] == "ejecutado", "Estado desconocido")
        consultas = fila["consultasBusqueda"]
        _exigir(0 <= fila["aciertos"] <= referencia["aciertos"], "Se supero el optimo exacto")
        _exigir(fila["precision"] == fila["aciertos"] / M, "Precision incorrecta")
        _exigir(fila["consultasValidacion"] == M
                and fila["consultasTotales"] == consultas + M, "Consultas mal separadas")
        _exigir(all(math.isfinite(fila[k]) and fila[k] >= 0 for k in
                    ("tiempoBusquedaSeg", "tiempoValidacionSeg", "tiempoTotalSeg")),
                "Tiempo no valido")
        _exigir(math.isclose(fila["tiempoTotalSeg"],
                            fila["tiempoBusquedaSeg"] + fila["tiempoValidacionSeg"]),
                "Tiempo total incorrecto")
        if algoritmo in ("fuerzaBruta", "backtrackingSinPoda"):
            _exigir(consultas == M * K, "No se cumple M*K")
        if algoritmo.startswith("backtracking"):
            _exigir(fila["aciertos"] == referencia["aciertos"], "Los exactos discrepan")
            _exigir(fila["nodos"] <= sinPoda["nodos"], "La poda visito mas nodos")
            _exigir(fila["comprobacionesCota"] == fila["cotasCalculadas"] * M,
                    "Trabajo de las cotas incorrecto")
        if algoritmo == "backtrackingSinPoda":
            _exigir(fila["nodos"] == sum(c ** j for j in range(d + 1))
                    and fila["podados"] == 0 and fila["cotasCalculadas"] == 0,
                    "Arbol sin poda incorrecto")
        if algoritmo == "successiveHalving":
            costo = costoSuccessiveHalving(K, fila["m0"])
            _exigir(costo["muestraMaxima"] <= M and consultas == costo["consultas"]
                    and fila["rondas"] == costo["rondas"], "Costo de Halving incorrecto")
        if algoritmo == "coordinateSearch":
            _exigir(1 <= fila["pasadas"] <= fila["I"]
                    and consultas == fila["pasadas"] * d * c * fila["m"],
                    "Costo de coordenadas incorrecto")
        _exigir(consultas <= fila["cotaConsultas"], "Se supero la cota de consultas")
        if fila["consultasTeoricas"] is not None:
            _exigir(consultas == fila["consultasTeoricas"], "La teoria no coincide")
        optimo = referencia["aciertos"]
        _exigir(fila["razonOptimo"] == (fila["aciertos"] / optimo if optimo else None),
                "Razon frente al optimo incorrecta")
        _exigir(fila["encontroOptimo"] == (fila["aciertos"] == optimo)
                and fila["brechaOptimo"] == (optimo - fila["aciertos"]) / M,
                "Brecha frente al optimo incorrecta")
        if algoritmo.startswith("backtracking"):
            _exigir(fila["ahorroNodos"] == 1 - fila["nodos"] / sinPoda["nodos"]
                    and fila["ahorroConsultas"] == 1 - consultas / sinPoda["consultasBusqueda"],
                    "Ahorro de poda incorrecto")


# ------------------------------------------------------ ejecucion de cada caso
def ejecutarCaso(caso):
    """
    Ejecuta los cinco metodos sobre los mismos datos y comprueba sus resultados.
    """
    instancia = generarInstancia(**{k: caso[k] for k in
                                   ("d", "c", "M", "r", "k", "pRegla", "semilla")})
    semilla = caso["semilla"]
    semillaInicio = 10000 + semilla if caso["modoInicio"] == "aleatorio" else None
    if semillaInicio is not None:
        aleatorio = random.Random(semillaInicio)
        inicio = [aleatorio.randrange(caso["c"]) for _ in range(caso["d"])]
    else:
        inicio = [0] * caso["d"]
    orden = list(algoritmosDisponibles)
    random.Random(20000 + semilla).shuffle(orden)
    filas = {}
    posicion = 0
    for algoritmo in orden:
        fila = dict.fromkeys(camposExperimento)
        fila.update({k: instancia[k] for k in ("d", "c", "M", "r", "k", "pRegla")})
        fila.update({
            "experimento": caso["experimento"], "barrido": caso["barrido"],
            "estado": "ejecutado", "algoritmo": algoritmo,
            "K": caso["c"] ** caso["d"], "n": caso["d"],
            "tamanoC": caso["c"] ** caso["d"], "semillaInstancia": semilla,
            "semillaOrden": 20000 + semilla,
        })
        if algoritmo == "successiveHalving":
            costo = costoSuccessiveHalving(fila["K"], caso["m0"])
            if costo["muestraMaxima"] > caso["M"]:
                fila.update({
                    "estado": "omitido", "m0": caso["m0"], "semillaAlgoritmo": semilla,
                    "motivo": f"Requiere {costo['muestraMaxima']} instancias; M={caso['M']}",
                })
        if fila["estado"] == "ejecutado":
            posicion += 1
            resultado = ejecutarAlgoritmo(instancia, algoritmo, m0=caso["m0"],
                                          m=caso["m"], I=caso["I"],
                                          inicio=inicio, semilla=semilla)
            fila.update(resultado)
            fila["ordenEjecucion"] = posicion
            if algoritmo == "coordinateSearch":
                fila["modoInicio"], fila["semillaInicio"] = caso["modoInicio"], semillaInicio
        _agregarTeoria(fila)
        filas[algoritmo] = fila

    referencia, sinPoda = filas["fuerzaBruta"], filas["backtrackingSinPoda"]
    for fila in filas.values():
        fila["precisionOptima"], fila["aciertosOptimos"] = referencia["precision"], referencia["aciertos"]
        if fila["estado"] == "ejecutado":
            optimo = referencia["aciertos"]
            fila["razonOptimo"] = fila["aciertos"] / optimo if optimo else None
            fila["brechaOptimo"] = (optimo - fila["aciertos"]) / caso["M"]
            fila["encontroOptimo"] = fila["aciertos"] == optimo
            if fila["algoritmo"].startswith("backtracking"):
                fila["ahorroNodos"] = 1 - fila["nodos"] / sinPoda["nodos"]
                fila["ahorroConsultas"] = 1 - fila["consultasBusqueda"] / sinPoda["consultasBusqueda"]
    filas = [filas[a] for a in algoritmosDisponibles]
    validarCaso(filas)
    return filas


# ------------------------------------------------------ lectura y escritura
def ejecutarExperimento(casos, ruta):
    """
    Guarda los casos comprobados en CSV, sin tocar los CSV de la prueba inicial.
    """
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=camposExperimento)
        escritor.writeheader()
        for caso in casos:
            for fila in ejecutarCaso(caso):
                salida = fila.copy()
                for campo in ("configuracion", "inicio"):
                    if salida[campo] is not None:
                        salida[campo] = json.dumps(salida[campo])
                escritor.writerow(salida)
            archivo.flush()
    return leerResultados(ruta)


def leerResultados(ruta):
    """
    Recupera los tipos del CSV y valida cada bloque de cinco algoritmos.
    """
    with Path(ruta).open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        _exigir(tuple(lector.fieldnames or ()) == camposExperimento, "Columnas incorrectas")
        filas = []
        for fila in lector:
            _exigir(None not in fila and all(v is not None for v in fila.values()),
                    "Fila truncada o con columnas sobrantes")
            for campo, valor in fila.items():
                if valor == "":
                    fila[campo] = None
                elif campo in camposEnteros:
                    fila[campo] = int(valor)
                elif campo in camposDecimales:
                    fila[campo] = float(valor)
                elif campo in ("configuracion", "inicio"):
                    fila[campo] = tuple(json.loads(valor))
                elif campo in ("encontroOptimo", "convergio"):
                    _exigir(valor in ("True", "False"), "Booleano incorrecto")
                    fila[campo] = valor == "True"
            filas.append(fila)
    _exigir(bool(filas) and len(filas) % 5 == 0, "El CSV tiene casos incompletos")
    claves = set()
    for i in range(0, len(filas), 5):
        bloque = filas[i:i + 5]
        validarCaso(bloque)
        f = bloque[0]
        clave = tuple(f[k] for k in
                      ("experimento", "barrido", "d", "c", "M", "r", "semillaInstancia"))
        _exigir(clave not in claves, "Caso duplicado en CSV")
        claves.add(clave)
    return filas


# ------------------------------------------------------ resumen en markdown
def estadisticas(filas, campo):
    """
    Resume solo valores medidos: las omisiones y las razones 0/0 no son ceros.
    """
    valores = [f[campo] for f in filas if f["estado"] == "ejecutado" and f[campo] is not None]
    return {
        "cantidad": len(valores),
        "media": statistics.mean(valores) if valores else None,
        "mediana": statistics.median(valores) if valores else None,
        "desviacion": statistics.stdev(valores) if len(valores) > 1 else None,
    }


def _mediaDesviacion(filas, campo, decimales=3, factor=1):
    """
    Forma una celda de tabla con la media y la desviacion de lo medido.
    """
    datos = estadisticas(filas, campo)
    if datos["media"] is None:
        return "no aplica"
    media = f"{factor * datos['media']:.{decimales}f}"
    desviacion = datos["desviacion"]
    return media + (f" +/- {factor * desviacion:.{decimales}f}" if desviacion is not None else "")


def generarResumen(carpeta):
    """
    Rehace las tablas desde los CSV sin volver a ejecutar los algoritmos.
    """
    carpeta = Path(carpeta)
    a, b = (leerResultados(carpeta / f"experimento{x}.csv") for x in ("A", "B"))
    parametrosA = a[0]
    coordenadasA = next(f for f in a if f["algoritmo"] == "coordinateSearch")
    puntoGrande = [f for f in b if f["barrido"] == "c" and f["d"] == 5
                   and f["c"] == 8 and f["M"] == 100 and f["algoritmo"] == "fuerzaBruta"]
    lineas = [
        "# Resultados de los experimentos A y B", "",
        "Las tablas se calcularon leyendo los CSV, no a partir de valores escritos a mano.",
        "Cada valor con +/- muestra media y desviación estándar muestral (ddof=1).",
        "Las repeticiones son instancias con semillas diferentes, no varias medidas de la misma instancia.", "",
        "## A: calidad frente al óptimo", "",
        f"Se ejecutaron {len(a) // 5} instancias y {len(a)} búsquedas: "
        + ", ".join(f"{k}={parametrosA[k]}" for k in ("d", "c", "M", "r", "k", "pRegla")) + ".",
        f"SH usa m0=1. CS usa m={coordenadasA['m']}, I={coordenadasA['I']} "
        "e inicio aleatorio con semillaInicio=10000+semillaInstancia.", "",
        "| Algoritmo | Repeticiones | Precisión | Razón / óptimo | Óptimos encontrados | Consultas | Tiempo (s) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for algoritmo in algoritmosDisponibles:
        filas = [f for f in a if f["algoritmo"] == algoritmo]
        aciertos = sum(f["encontroOptimo"] for f in filas)
        lineas.append(f"| {algoritmo} | {len(filas)} | {_mediaDesviacion(filas, 'precision')} | "
                      f"{_mediaDesviacion(filas, 'razonOptimo')} | {aciertos}/{len(filas)} | "
                      f"{_mediaDesviacion(filas, 'consultasBusqueda', 1)} | "
                      f"{_mediaDesviacion(filas, 'tiempoBusquedaSeg', 6)} |")
    poda = [f for f in a if f["algoritmo"] == "backtrackingConPoda"]
    sh = [f for f in a if f["algoritmo"] == "successiveHalving"]
    cs = [f for f in a if f["algoritmo"] == "coordinateSearch"]
    cero = sum(f["aciertosOptimos"] == 0 for f in a if f["algoritmo"] == "fuerzaBruta")
    lineas += ["", f"Ahorro de nodos de la poda: {_mediaDesviacion(poda, 'ahorroNodos', 2, 100)} %.",
               f"Ahorro de consultas de la poda: {_mediaDesviacion(poda, 'ahorroConsultas', 2, 100)} %.",
               f"Instancias con óptimo cero: {cero}. Su razón 0/0 queda vacía y no entra en la media de razones.",
               "Los tres métodos exactos coincidieron en aciertos en cada instancia.",
               "La razón media frente al óptimo fue "
               f"{_mediaDesviacion(sh, 'razonOptimo', 2, 100)} % para SH y "
               f"{_mediaDesviacion(cs, 'razonOptimo', 2, 100)} % para CS. "
               "Son resultados empíricos de estas instancias, no garantías de aproximación.", "",
               "## B: escalabilidad", "",
               "El barrido de d usa semillas 0 a 4. Los de c y r usan semillas 0 a 2.",
               "CS usa m=min(50,M), I=10 e inicio de ceros. SH conserva m0=1.",
               f"El punto d=5, c=8, M=100 tiene 32768 configuraciones y aparece con {len(puntoGrande)} semillas.", ""]
    for barrido in ("d", "c", "r"):
        lineas += [f"### Barrido de {barrido}", "",
                   "| Valor | Algoritmo | Ejecutadas / previstas | Precisión | Consultas | Tiempo (s) | Nodos |",
                   "| ---: | --- | ---: | ---: | ---: | ---: | ---: |"]
        valores = sorted({f[barrido] for f in b if f["barrido"] == barrido})
        for valor in valores:
            for algoritmo in algoritmosDisponibles:
                filas = [f for f in b if f["barrido"] == barrido
                         and f[barrido] == valor and f["algoritmo"] == algoritmo]
                ejecutadas = sum(f["estado"] == "ejecutado" for f in filas)
                lineas.append(f"| {valor} | {algoritmo} | {ejecutadas}/{len(filas)} | "
                              f"{_mediaDesviacion(filas, 'precision')} | "
                              f"{_mediaDesviacion(filas, 'consultasBusqueda', 1)} | "
                              f"{_mediaDesviacion(filas, 'tiempoBusquedaSeg', 6)} | "
                              f"{_mediaDesviacion(filas, 'nodos', 1)} |")
        lineas.append("")
    if puntoGrande:
        lineas += [
            "En el punto grande, cada búsqueda exhaustiva realizó 3276800 consultas. "
            f"Fuerza bruta tardó {_mediaDesviacion(puntoGrande, 'tiempoBusquedaSeg', 6)} s. "
            "La precisión alta de este simulador no estima la precisión del LLM real.",
            "",
        ]
    omitidas = sum(f["estado"] == "omitido" for f in b)
    lineas += [
        "## Comprobaciones y alcance", "",
        f"- A tiene {len(a)} filas. B tiene {len(b)} filas: {len(b) - omitidas} ejecuciones y {omitidas} omisiones.",
        "- Las omisiones son de SH cuando su muestra máxima supera M. No son tiempos ni consultas iguales a cero.",
        "- Se verificaron M*K en FB y BT sin poda, las rondas con redondeos de SH y pasadas*d*c*m en CS.",
        "- Los tres métodos exactos coincidieron también en todos los casos de B.",
        "- Todos los óptimos de referencia se midieron con fuerza bruta, incluido c=8. No son costos teóricos sustituyendo corridas.",
        "- La columna n equivale a d, como en la sección 1.3 del informe; M cuenta instancias y tamanoC equivale a K.",
        "- Se comparan calidad y costo observado, no búsquedas bajo un presupuesto idéntico.",
        "- consultasBusqueda y tiempoBusquedaSeg excluyen la medición final de calidad.",
        "- La poda tiene acceso a las reglas del simulador. Su trabajo adicional aparece en comprobacionesCota y en tiempo.",
        "- Igualar la fórmula de consultas no demuestra por sí solo la complejidad temporal: cada consulta reconstruye d opciones.",
        "- Los tiempos pequeños dependen del ruido del equipo y no prueban una tasa asintótica con estos pocos tamaños.",
        "- Variar r cambia el generador y el tamaño de las máscaras. Con r entre 8 y 32 no se demuestra crecimiento temporal lineal en r.",
        "- Este archivo resume solo A y B. El complemento de SH con M=600 y los óptimos locales están en resumenC.md.",
        "- El punto c=8 sigue siendo una instancia sintética; no es una corrida del LLM.",
        "", "El protocolo, las semillas y el entorno están en `protocoloAB.md`.", "",
    ]
    ruta = carpeta / "resumenAB.md"
    ruta.write_text("\n".join(lineas), encoding="utf-8")
    return ruta


def registrarEntorno(carpeta):
    """
    Guarda versiones y huellas del codigo para identificar esta corrida.
    """
    codigo = Path(__file__).resolve().parent
    lineas = [
        "", "## Entorno de la última corrida", "",
        f"- Inicio UTC: {datetime.now(timezone.utc).isoformat()}",
        f"- Python: {platform.python_version()} ({platform.python_implementation()})",
        f"- Sistema: {platform.platform()}",
        f"- Procesador: {platform.processor()}",
        f"- Arquitectura: {platform.machine()}. Procesadores lógicos: {os.cpu_count()}.",
        "- Ejecución secuencial en CPU, sin GPU ni dependencias externas.",
        "- Una pasada de calentamiento pequeña por algoritmo queda fuera de los CSV.",
        "- Orden de métodos mezclado con semillaOrden=20000+semillaInstancia.",
        "- Se conserva ordenEjecucion para identificar el orden real de las mediciones.",
        "",
    ]
    for nombre in ("prompt_opt.py", "experimentos.py"):
        huella = hashlib.sha256((codigo / nombre).read_bytes()).hexdigest()
        lineas.append(f"- SHA-256 `{nombre}`: `{huella}`")
    ruta = Path(carpeta) / "protocoloAB.md"
    texto = ruta.read_text(encoding="utf-8")
    texto = texto.split("\n## Entorno de la última corrida")[0].rstrip()
    ruta.write_text(texto + "\n" + "\n".join(lineas) + "\n", encoding="utf-8")


# ------------------------------------------------------ ejecucion de A y B
def principal():
    """
    Ejecuta solo A y B y reconstruye el resumen desde los CSV guardados.
    """
    carpeta = Path(__file__).resolve().parent.parent / "resultados"
    registrarEntorno(carpeta)
    pequena = generarInstancia(2, 2, 8)
    for algoritmo in algoritmosDisponibles:
        ejecutarAlgoritmo(pequena, algoritmo, m=8)
    for nombre, casos in (("A", casosExperimentoA()), ("B", casosExperimentoB())):
        filas = ejecutarExperimento(casos, carpeta / f"experimento{nombre}.csv")
        omitidas = sum(f["estado"] == "omitido" for f in filas)
        print(f"{nombre}: {len(filas)} filas, {len(filas) - omitidas} ejecuciones, {omitidas} omisiones")
    print(f"Resumen guardado en {generarResumen(carpeta)}")


if __name__ == "__main__":
    principal()
