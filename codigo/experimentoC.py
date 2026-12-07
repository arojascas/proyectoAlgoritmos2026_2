import csv
import hashlib
import json
import math
import platform
import random
import time
from datetime import datetime, timezone
from pathlib import Path

from experimentos import (
    _agregarTeoria,
    _exigir,
    _mediaDesviacion,
    camposDecimales,
    camposEnteros,
    camposExperimento,
)
from prompt_opt import Oraculo, costoSuccessiveHalving, ejecutarAlgoritmo, generarInstancia


# ------------------------------------------------------ parametros y columnas
camposC = camposExperimento + (
    "variante", "aciertosMuestra", "mejorVecinoMuestra", "mejorVecinoCompleto",
    "optimoLocalMuestra", "optimoLocalCompleto", "atascoLocalSuboptimo",
    "consultasDiagnostico", "tiempoDiagnosticoSeg",
)
enterosC = camposEnteros | {
    "aciertosMuestra", "mejorVecinoMuestra", "mejorVecinoCompleto", "consultasDiagnostico",
}
booleanosC = {
    "encontroOptimo", "convergio", "optimoLocalMuestra",
    "optimoLocalCompleto", "atascoLocalSuboptimo",
}


def casosC(semillasSH=range(100, 120), semillasCS=range(200, 230)):
    """
    Prepara cinco tamanos para SH y treinta inicios pareados para CS.
    """
    semillasSH, semillasCS = tuple(semillasSH), tuple(semillasCS)
    casos = []
    for barrido, dimensiones, semillas in (
        ("presupuestoSH", [(d, 2) for d in range(6, 11)], semillasSH),
        ("localesCS", [(8, 3)], semillasCS),
    ):
        for d, c in dimensiones:
            for semilla in semillas:
                casos.append({"barrido": barrido, "d": d, "c": c, "M": 600,
                              "r": 24, "k": 4, "pRegla": 0.6, "semilla": semilla})
    return casos


# ------------------------------------------------------ diagnostico fuera de busqueda
def diagnosticarVecindario(instancia, resultado):
    """
    Revisa todos los vecinos de una coordenada, sin alterar la busqueda.
    """
    comienzo = time.perf_counter()
    oraculo = Oraculo(instancia)
    actual = resultado["configuracion"]
    m, M = resultado["m"], instancia["M"]
    muestra = random.Random(resultado["semillaAlgoritmo"]).sample(range(M), m)
    candidatos = [actual]
    for j in range(instancia["d"]):
        for opcion in range(instancia["c"]):
            if opcion != actual[j]:
                vecina = list(actual)
                vecina[j] = opcion
                candidatos.append(tuple(vecina))
    completos, parciales = [], []
    for candidata in candidatos:
        completo = sum(oraculo.acierta(candidata, q) for q in range(M))
        parcial = completo if m == M else sum(oraculo.acierta(candidata, q) for q in muestra)
        completos.append(completo)
        parciales.append(parcial)
    return {
        "aciertosMuestra": parciales[0],
        "mejorVecinoMuestra": max(parciales),
        "mejorVecinoCompleto": max(completos),
        "optimoLocalMuestra": max(parciales) == parciales[0],
        "optimoLocalCompleto": max(completos) == completos[0],
        "consultasDiagnostico": oraculo.consultas,
        "tiempoDiagnosticoSeg": time.perf_counter() - comienzo,
    }


# ------------------------------------------------------ busquedas y referencia exacta
def ejecutarCasoC(caso):
    """
    Calcula una referencia exacta y compara los presupuestos en la misma instancia.
    """
    instancia = generarInstancia(**{k: caso[k] for k in
                                   ("d", "c", "M", "r", "k", "pRegla", "semilla")})
    semilla = caso["semilla"]
    variantes = [("fuerzaBruta", "referencia", {})]
    if caso["barrido"] == "presupuestoSH":
        variantes += [("successiveHalving", f"m0={m0}", {"m0": m0}) for m0 in (1, 2, 4)]
    elif caso["barrido"] == "localesCS":
        aleatorio = random.Random(10000 + semilla)
        inicio = [aleatorio.randrange(caso["c"]) for _ in range(caso["d"])]
        variantes += [("coordinateSearch", f"m={m}", {"m": m, "I": 20, "inicio": inicio})
                      for m in (50, 600)]
    else:
        raise ValueError("Barrido C desconocido")
    random.Random(30000 + semilla).shuffle(variantes)
    filas = []
    posicion = 0
    for algoritmo, variante, parametros in variantes:
        fila = dict.fromkeys(camposC)
        fila.update({k: instancia[k] for k in ("d", "c", "M", "r", "k", "pRegla")})
        fila.update({"experimento": "C", "barrido": caso["barrido"], "estado": "ejecutado",
                     "algoritmo": algoritmo, "variante": variante, "semillaInstancia": semilla,
                     "semillaOrden": 30000 + semilla, "n": caso["d"],
                     "K": caso["c"] ** caso["d"], "tamanoC": caso["c"] ** caso["d"]})
        if algoritmo == "successiveHalving":
            costo = costoSuccessiveHalving(fila["K"], parametros["m0"])
            if costo["muestraMaxima"] > caso["M"]:
                fila.update({"estado": "omitido", "m0": parametros["m0"],
                             "semillaAlgoritmo": semilla,
                             "motivo": f"Requiere {costo['muestraMaxima']} instancias; M={caso['M']}"})
        if fila["estado"] == "ejecutado":
            posicion += 1
            fila.update(ejecutarAlgoritmo(instancia, algoritmo, semilla=semilla, **parametros))
            fila["ordenEjecucion"] = posicion
            if algoritmo == "coordinateSearch":
                fila.update(modoInicio="aleatorio", semillaInicio=10000 + semilla)
                fila.update(diagnosticarVecindario(instancia, fila))
        _agregarTeoria(fila)
        filas.append(fila)
    referencia = next(f for f in filas if f["algoritmo"] == "fuerzaBruta")
    for fila in filas:
        fila.update(precisionOptima=referencia["precision"], aciertosOptimos=referencia["aciertos"])
        if fila["estado"] == "ejecutado":
            optimo = referencia["aciertos"]
            fila["razonOptimo"] = fila["aciertos"] / optimo if optimo else None
            fila["brechaOptimo"] = (optimo - fila["aciertos"]) / fila["M"]
            fila["encontroOptimo"] = fila["aciertos"] == optimo
            if fila["algoritmo"] == "coordinateSearch":
                fila["atascoLocalSuboptimo"] = fila["optimoLocalCompleto"] and not fila["encontroOptimo"]
    filas.sort(key=lambda f: f["variante"])
    validarCasoC(filas)
    return filas


def validarCasoC(filas):
    """
    Comprueba los costos y evita confundir convergencia de muestra con Q completo.
    """
    referencias = [f for f in filas if f["variante"] == "referencia"]
    _exigir(len(referencias) == 1, "Falta referencia exacta")
    referencia = referencias[0]
    variantes = ({"referencia", "m0=1", "m0=2", "m0=4"}
                 if referencia["barrido"] == "presupuestoSH" else {"referencia", "m=50", "m=600"})
    _exigir(len(filas) == len(variantes) and {f["variante"] for f in filas} == variantes,
            "Variantes C incompletas")
    for fila in filas:
        _exigir(all(fila[k] == referencia[k] for k in
                    ("barrido", "d", "c", "M", "r", "k", "pRegla", "semillaInstancia")),
                "Instancias mezcladas")
        d, c, M, K = (fila[k] for k in ("d", "c", "M", "K"))
        _exigir(fila["n"] == d and fila["tamanoC"] == K == c ** d, "Dimensiones incorrectas")
        _exigir(fila["aciertosOptimos"] == referencia["aciertos"]
                and fila["precisionOptima"] == referencia["precision"], "Optimo incorrecto")
        if fila["estado"] == "omitido":
            _exigir(fila["algoritmo"] == "successiveHalving"
                    and costoSuccessiveHalving(K, fila["m0"])["muestraMaxima"] > M,
                    "Omision injustificada")
            _exigir(bool(fila["motivo"]) and all(fila[k] is None for k in
                    ("precision", "consultasBusqueda", "tiempoBusquedaSeg", "configuracion")),
                    "Omision con resultados falsos")
            continue
        _exigir(fila["estado"] == "ejecutado", "Estado incorrecto")
        aciertos, optimo = fila["aciertos"], referencia["aciertos"]
        _exigir(0 <= aciertos <= optimo <= M and fila["precision"] == aciertos / M,
                "Calidad incorrecta")
        _exigir(fila["razonOptimo"] == (aciertos / optimo if optimo else None)
                and fila["brechaOptimo"] == (optimo - aciertos) / M
                and fila["encontroOptimo"] == (aciertos == optimo), "Brecha incorrecta")
        _exigir(fila["consultasBusqueda"] == fila["consultasTeoricas"]
                and fila["consultasBusqueda"] <= fila["cotaConsultas"], "Costo incorrecto")
        _exigir(fila["consultasValidacion"] == M
                and fila["consultasTotales"] == fila["consultasBusqueda"] + M,
                "Validacion mal contada")
        _exigir(all(math.isfinite(fila[k]) and fila[k] >= 0 for k in
                    ("tiempoBusquedaSeg", "tiempoValidacionSeg", "tiempoTotalSeg")),
                "Tiempo incorrecto")
        algoritmo = fila["algoritmo"]
        if algoritmo == "fuerzaBruta":
            _exigir(fila["consultasBusqueda"] == M * K, "Referencia no exhaustiva")
        elif algoritmo == "successiveHalving":
            costo = costoSuccessiveHalving(K, fila["m0"])
            _exigir(costo["muestraMaxima"] <= M and fila["consultasBusqueda"] == costo["consultas"]
                    and fila["rondas"] == costo["rondas"], "Halving incorrecto")
        elif algoritmo == "coordinateSearch":
            _exigir(1 <= fila["pasadas"] <= fila["I"] and fila["consultasBusqueda"]
                    == fila["pasadas"] * d * c * fila["m"], "Coordenadas incorrectas")
            muestra = fila["aciertosMuestra"]
            _exigir(muestra <= fila["mejorVecinoMuestra"] <= fila["m"]
                    and aciertos <= fila["mejorVecinoCompleto"] <= optimo,
                    "Vecindario incorrecto")
            _exigir(fila["optimoLocalMuestra"] == (muestra == fila["mejorVecinoMuestra"])
                    and fila["optimoLocalCompleto"] == (aciertos == fila["mejorVecinoCompleto"]),
                    "Optimo local mal clasificado")
            _exigir(not fila["convergio"] or fila["optimoLocalMuestra"],
                    "Convergencia sin optimo de muestra")
            _exigir(fila["atascoLocalSuboptimo"]
                    == (fila["optimoLocalCompleto"] and aciertos < optimo), "Atasco incorrecto")
            consultas = (1 + d * (c - 1)) * (M + (fila["m"] if fila["m"] != M else 0))
            _exigir(fila["consultasDiagnostico"] == consultas, "Diagnostico mal contado")
            if fila["m"] == M:
                _exigir(muestra == aciertos and fila["optimoLocalMuestra"]
                        == fila["optimoLocalCompleto"], "Muestra completa inconsistente")


# ------------------------------------------------------ persistencia
def ejecutarC(casos, ruta):
    """
    Guarda los resultados caso a caso para conservar lo ya ejecutado.
    """
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=camposC)
        escritor.writeheader()
        for i, caso in enumerate(casos, 1):
            for fila in ejecutarCasoC(caso):
                salida = fila.copy()
                for k in ("inicio", "configuracion"):
                    if salida[k] is not None:
                        salida[k] = json.dumps(salida[k])
                escritor.writerow(salida)
            archivo.flush()
            if i % 20 == 0:
                print(f"C: {i} casos terminados", flush=True)
    return leerC(ruta)


def leerC(ruta):
    """
    Recupera tipos y verifica los grupos de variantes de C.
    """
    with Path(ruta).open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        _exigir(tuple(lector.fieldnames or ()) == camposC, "Columnas C incorrectas")
        filas = []
        for fila in lector:
            _exigir(None not in fila and all(v is not None for v in fila.values()), "CSV C truncado")
            for k, v in fila.items():
                if v == "":
                    fila[k] = None
                elif k in enterosC:
                    fila[k] = int(v)
                elif k in camposDecimales or k == "tiempoDiagnosticoSeg":
                    fila[k] = float(v)
                elif k in booleanosC:
                    _exigir(v in ("True", "False"), "Booleano incorrecto")
                    fila[k] = v == "True"
                elif k in ("inicio", "configuracion"):
                    fila[k] = tuple(json.loads(v))
            filas.append(fila)
    grupos = {}
    for fila in filas:
        clave = tuple(fila[k] for k in ("barrido", "d", "c", "M", "r", "semillaInstancia"))
        grupos.setdefault(clave, []).append(fila)
    _exigir(bool(grupos), "CSV C vacio")
    for grupo in grupos.values():
        validarCasoC(grupo)
    return filas


# ------------------------------------------------------ resumen y entorno
def resumirC(carpeta):
    """
    Rehace tablas desde el CSV, sin gastar consultas nuevas.
    """
    carpeta = Path(carpeta)
    filas = leerC(carpeta / "experimentoC.csv")
    lineas = [
        "# Resultados del experimento C", "",
        "Se usa el simulador, no el LLM. Media +/- desviación estándar muestral (ddof=1).",
        "Las referencias exactas se ejecutan una vez por instancia, no una vez por presupuesto.", "",
        "## C1: Successive Halving con M=600", "",
        "Cinco tamaños, c=2, r=24, k=4, pRegla=0.6; semillas 100 a 119 por tamaño.", "",
        "| n=d | m0 | Corridas / previstas | Consultas | Razón / óptimo | Óptimos encontrados | Tiempo (s) |",
        "| ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for d in range(6, 11):
        for m0 in (1, 2, 4):
            grupo = [f for f in filas if f["barrido"] == "presupuestoSH"
                     and f["d"] == d and f["m0"] == m0]
            medidas = [f for f in grupo if f["estado"] == "ejecutado"]
            opt = sum(f["encontroOptimo"] for f in medidas)
            frecuencia = f"{opt}/{len(medidas)}" if medidas else "no aplica"
            lineas.append(f"| {d} | {m0} | {len(medidas)}/{len(grupo)} | "
                          f"{_mediaDesviacion(grupo, 'consultasBusqueda', 0)} | "
                          f"{_mediaDesviacion(grupo, 'razonOptimo')} | {frecuencia} | "
                          f"{_mediaDesviacion(grupo, 'tiempoBusquedaSeg', 6)} |")
    lineas += [
        "", "Con m0=1 caben los cinco tamaños. Con m0=2 no cabe n=10; con m0=4 no caben n=9 ni n=10.",
        "La última ronda requiere m0*K/2 instancias; no se reemplazan las omisiones por ceros.",
        "Un presupuesto mayor no garantiza una mejora en cada semilla: cambian las muestras y las eliminaciones.",
        "", "## C2: óptimos locales de Coordinate Search", "",
        "d=8, c=3, M=600, I=20; 30 semillas, 200 a 229. Mismo inicio para m=50 y m=600 en cada par.", "",
        "| m | Corridas | Óptimo global | Convergieron | Local subóptimo en Q | Subóptimo con vecino mejor en Q | Razón / óptimo | Consultas de búsqueda |",
        "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for m in (50, 600):
        grupo = [f for f in filas if f["barrido"] == "localesCS" and f["m"] == m]
        globales = sum(f["encontroOptimo"] for f in grupo)
        convergieron = sum(f["convergio"] for f in grupo)
        locales = sum(f["atascoLocalSuboptimo"] for f in grupo)
        vecino = sum(not f["encontroOptimo"] and not f["optimoLocalCompleto"] for f in grupo)
        lineas.append(f"| {m} | {len(grupo)} | {globales} | {convergieron} | {locales} | {vecino} | "
                      f"{_mediaDesviacion(grupo, 'razonOptimo')} | "
                      f"{_mediaDesviacion(grupo, 'consultasBusqueda', 1)} |")
    lineas += [
        "", "Local significa que ningún cambio de una sola categoría mejora estrictamente el puntaje.",
        "Se comprobó el vecindario completo tanto en la muestra fija como sobre las 600 instancias.",
        "Con m=50, converger en la muestra no implica ser un óptimo local sobre Q.",
        "Las consultas y el tiempo del diagnóstico quedan fuera de la búsqueda, en columnas separadas.",
        "", f"Registros totales: {len(filas)}. Ejecutados: {sum(f['estado'] == 'ejecutado' for f in filas)}.",
        f"Omitidos: {sum(f['estado'] == 'omitido' for f in filas)}. No hay razones 0/0 convertidas en unos.",
        "", "El protocolo está en `protocoloC.md`. Este archivo puede regenerarse leyendo solo el CSV.", "",
    ]
    ruta = carpeta / "resumenC.md"
    ruta.write_text("\n".join(lineas), encoding="utf-8")
    return ruta


def principal():
    """
    Ejecuta C con calentamiento y registra su entorno.
    """
    carpeta = Path(__file__).resolve().parent.parent / "resultados"
    codigo = Path(__file__).resolve().parent
    ruta = carpeta / "protocoloC.md"
    texto = ruta.read_text(encoding="utf-8").split("\n## Entorno de la corrida")[0].rstrip()
    texto += (f"\n\n## Entorno de la corrida\n\n- Inicio UTC: {datetime.now(timezone.utc).isoformat()}\n"
              f"- Python: {platform.python_version()}. Sistema: {platform.platform()}.\n"
              "- CPU local, sin GPU. Una ejecución por instancia y variante, tras calentamiento.\n")
    for nombre in ("prompt_opt.py", "experimentos.py", "experimentoC.py"):
        texto += f"- SHA-256 `{nombre}`: `{hashlib.sha256((codigo / nombre).read_bytes()).hexdigest()}`\n"
    ruta.write_text(texto, encoding="utf-8")
    pequena = generarInstancia(2, 2, 8)
    for algoritmo in ("fuerzaBruta", "successiveHalving", "coordinateSearch"):
        ejecutarAlgoritmo(pequena, algoritmo, m=8)
    filas = ejecutarC(casosC(), carpeta / "experimentoC.csv")
    print(f"C terminado: {len(filas)} registros. {resumirC(carpeta)}")


if __name__ == "__main__":
    principal()
