import csv
import json
import math
import random
import time
from itertools import product
from pathlib import Path


# ---------------------------------------------------- algoritmos y metricas
algoritmosDisponibles = (
    "fuerzaBruta",
    "backtrackingSinPoda",
    "backtrackingConPoda",
    "successiveHalving",
    "coordinateSearch",
)

camposResultado = (
    "algoritmo", "d", "c", "K", "M", "r", "k", "pRegla",
    "semillaInstancia", "semillaAlgoritmo", "m0", "m", "I", "inicio",
    "configuracion", "aciertos", "precision", "consultasBusqueda",
    "consultasValidacion", "consultasTotales", "tiempoBusquedaSeg",
    "tiempoValidacionSeg", "tiempoTotalSeg", "nodos", "podados",
    "cotasCalculadas", "comprobacionesCota", "rondas", "pasadas", "convergio",
)


# ----------------------------------------------------- validaciones basicas
def _validarEntero(nombre, valor, minimo=1):
    #*
    #? Revisa que el valor sea entero y respete el minimo permitido
    if type(valor) is not int or valor < minimo:
        raise ValueError(f"{nombre} debe ser un entero mayor o igual a {minimo}")


def _validarSemilla(nombre, semilla):
    #*
    #? Revisa que la semilla sea un entero para repetir la prueba
    if type(semilla) is not int:
        raise ValueError(f"{nombre} debe ser un entero")


# ---------------------------------------------------- generador de instancias
def generarInstancia(d, c, M, r=24, k=4, pRegla=0.6, semilla=0):
    """
    Genera las opciones de d categorias y M preguntas usando una semilla.
    Cada pregunta exige k reglas de un universo de r reglas.
    pRegla controla la probabilidad de cubrir cada regla al elegir al azar.
    """
    for nombre, valor in (("d", d), ("c", c), ("M", M), ("r", r)):
        _validarEntero(nombre, valor)
    _validarEntero("k", k, minimo=0)
    _validarSemilla("semilla", semilla)
    if k > r:
        raise ValueError("k no puede superar r")
    if (isinstance(pRegla, bool) or not isinstance(pRegla, (int, float))
            or not math.isfinite(pRegla) or not 0 <= pRegla <= 1):
        raise ValueError("pRegla debe estar entre 0 y 1")

    aleatorio = random.Random(semilla)
    probabilidadOpcion = 1 - (1 - pRegla) ** (1 / d)
    opciones = []
    for _ in range(d):
        categoria = []
        for _ in range(c):
            cobertura = 0
            for regla in range(r):
                if aleatorio.random() < probabilidadOpcion:
                    cobertura |= 1 << regla
            categoria.append(cobertura)
        opciones.append(categoria)

    instancias = []
    for _ in range(M):
        requisitos = 0
        for regla in aleatorio.sample(range(r), k):
            requisitos |= 1 << regla
        instancias.append(requisitos)

    return {
        "d": d, "c": c, "M": M, "r": r, "k": k, "pRegla": pRegla,
        "semilla": semilla, "opciones": opciones, "instancias": instancias,
    }


# ------------------------------------------ validacion de datos y opciones
def validarInstancia(instancia):
    """
    Comprueba las dimensiones de la instancia y sus mascaras de reglas.
    Rechaza datos incompletos o valores fuera del universo de r reglas.
    """
    for nombre in ("d", "c", "M", "r"):
        if nombre not in instancia:
            raise ValueError(f"Falta {nombre} en la instancia")
        _validarEntero(nombre, instancia[nombre])

    opciones = instancia.get("opciones", [])
    requisitos = instancia.get("instancias", [])
    if len(opciones) != instancia["d"]:
        raise ValueError("La cantidad de categorias no coincide con d")
    if any(len(categoria) != instancia["c"] for categoria in opciones):
        raise ValueError("Cada categoria debe tener c opciones")
    if len(requisitos) != instancia["M"]:
        raise ValueError("La cantidad de instancias no coincide con M")

    limiteMascara = 1 << instancia["r"]
    for mascara in (valor for categoria in opciones for valor in categoria):
        if type(mascara) is not int or not 0 <= mascara < limiteMascara:
            raise ValueError("Las opciones deben ser mascaras de r reglas")
    for mascara in requisitos:
        if type(mascara) is not int or not 0 <= mascara < limiteMascara:
            raise ValueError("Las instancias deben ser mascaras de r reglas")


def _validarConfiguracion(instancia, configuracion):
    """
    Comprueba que haya una opcion valida por categoria.
    """
    if len(configuracion) != instancia["d"]:
        raise ValueError("La configuracion debe tener d opciones")
    if any(type(opcion) is not int or not 0 <= opcion < instancia["c"] for opcion in configuracion):
        raise ValueError("Las opciones de la configuracion deben estar entre 0 y c-1")


# ------------------------------------------------------ oraculo de cobertura
class Oraculo:
    """
    Simula las respuestas del modelo y cuenta sus consultas.
    """

    def __init__(self, instancia):
        """
        Guarda la instancia e inicia el contador de consultas en cero.
        """
        self.instancia = instancia
        self.consultas = 0

    def cobertura(self, configuracion):
        """
        Une las reglas cubiertas por las opciones de la configuracion.
        No cuenta como consulta por si sola.
        """
        cobertura = 0
        for categoria, opcion in enumerate(configuracion):
            cobertura |= self.instancia["opciones"][categoria][opcion]
        return cobertura

    def acierta(self, configuracion, pregunta):
        """
        Cuenta una consulta y comprueba si se cubren todas las reglas exigidas.
        """
        self.consultas += 1
        cobertura = self.cobertura(configuracion)
        requisitos = self.instancia["instancias"][pregunta]
        return (requisitos & ~cobertura) == 0


# ------------------------------------------- costo previo de successive halving
def costoSuccessiveHalving(K, m0=1):
    """
    Calcula las consultas, rondas y muestra maxima sin ejecutar la busqueda.
    Incluye los redondeos cuando K no es potencia de dos.
    """
    _validarEntero("K", K)
    _validarEntero("m0", m0)
    candidatos, muestra = K, m0
    consultas = rondas = muestraMaxima = 0
    while candidatos > 1:
        consultas += candidatos * muestra
        muestraMaxima = muestra
        candidatos = (candidatos + 1) // 2
        muestra *= 2
        rondas += 1
    return {
        "consultas": consultas, "rondas": rondas, "muestraMaxima": muestraMaxima,
    }


# ------------------------------------------- parametros de los algoritmos
def _validarParametros(instancia, algoritmo, m0, m, I, inicio, semilla):
    """
    Revisa la semilla y los parametros del algoritmo elegido.
    Comprueba que las muestras solicitadas no superen M.
    """
    if algoritmo not in algoritmosDisponibles:
        raise ValueError(f"Algoritmo desconocido: {algoritmo}")
    _validarSemilla("semillaAlgoritmo", semilla)
    if algoritmo == "successiveHalving":
        costo = costoSuccessiveHalving(instancia["c"] ** instancia["d"], m0)
        if costo["muestraMaxima"] > instancia["M"]:
            raise ValueError(
                f"Successive Halving necesita M >= {costo['muestraMaxima']}, "
                f"pero M = {instancia['M']}"
            )
    if algoritmo == "coordinateSearch":
        _validarEntero("m", m)
        _validarEntero("I", I)
        if m > instancia["M"]:
            raise ValueError("m no puede superar M")
        if inicio is not None:
            _validarConfiguracion(instancia, inicio)


# ------------------------------------------------------------- fuerza bruta
def _fuerzaBruta(instancia, oraculo):
    """
    Prueba las K configuraciones en las M preguntas y devuelve la mejor.
    Hace M*K consultas y conserva la primera configuracion si hay empate.
    """
    mejorConfiguracion, mejorPuntaje = None, -1
    for configuracion in product(range(instancia["c"]), repeat=instancia["d"]):
        puntaje = sum(oraculo.acierta(configuracion, q) for q in range(instancia["M"]))
        if puntaje > mejorPuntaje:
            mejorConfiguracion, mejorPuntaje = configuracion, puntaje
    return {"configuracion": mejorConfiguracion}


# ------------------------------------------------------ backtracking y poda
def _backtracking(instancia, oraculo, poda):
    """
    Recorre el arbol eligiendo una opcion por categoria.
    Con poda activa, corta ramas cuya cota no supera al mejor puntaje.
    Cuenta nodos, ramas podadas y trabajo de las cotas por separado.
    """
    d, c, M = instancia["d"], instancia["c"], instancia["M"]
    opciones, requisitos = instancia["opciones"], instancia["instancias"]
    sufijo = [0] * (d + 1)
    if poda:
        for categoria in range(d - 1, -1, -1):
            cobertura = sufijo[categoria + 1]
            for opcion in opciones[categoria]:
                cobertura |= opcion
            sufijo[categoria] = cobertura

    actual = [0] * d
    mejorPuntaje = -1
    mejorConfiguracion = None
    nodos = podados = cotasCalculadas = 0

    def recorrer(categoria, cobertura):
        """
        Visita un nodo y evalua la configuracion al llegar a una hoja.
        """
        nonlocal mejorPuntaje, mejorConfiguracion, nodos, podados, cotasCalculadas
        nodos += 1
        if categoria == d:
            configuracion = tuple(actual)
            puntaje = sum(oraculo.acierta(configuracion, q) for q in range(M))
            if puntaje > mejorPuntaje:
                mejorPuntaje, mejorConfiguracion = puntaje, configuracion
            return

        if poda and mejorPuntaje >= 0:
            # Incluye todas las opciones restantes
            techo = cobertura | sufijo[categoria]
            cotasCalculadas += 1
            cota = sum((requisito & ~techo) == 0 for requisito in requisitos)
            if cota <= mejorPuntaje:
                podados += 1
                return

        for opcion in range(c):
            actual[categoria] = opcion
            recorrer(categoria + 1, cobertura | opciones[categoria][opcion])

    recorrer(0, 0)
    return {
        "configuracion": mejorConfiguracion, "nodos": nodos, "podados": podados,
        "cotasCalculadas": cotasCalculadas, "comprobacionesCota": cotasCalculadas * M,
    }


# ------------------------------------------------------- successive halving
def _successiveHalving(instancia, oraculo, m0, semilla):
    """
    Conserva la mitad mejor evaluada y duplica la muestra en cada ronda.
    Todos los candidatos de una ronda responden las mismas preguntas.
    Usa la semilla para las muestras y los desempates.
    """
    aleatorio = random.Random(semilla)
    candidatos = list(product(range(instancia["c"]), repeat=instancia["d"]))
    rondas = 0
    while len(candidatos) > 1:
        muestra = aleatorio.sample(range(instancia["M"]), m0 * 2 ** rondas)
        puntajes = []
        for configuracion in candidatos:
            aciertos = sum(oraculo.acierta(configuracion, q) for q in muestra)
            puntajes.append((aciertos, aleatorio.random(), configuracion))
        puntajes.sort(reverse=True)
        candidatos = [fila[2] for fila in puntajes[:(len(puntajes) + 1) // 2]]
        rondas += 1
    return {"configuracion": candidatos[0], "rondas": rondas}


# -------------------------------------------------------- coordinate search
def _coordinateSearch(instancia, oraculo, m, I, inicio, semilla):
    """
    Prueba las opciones de una categoria dejando las demas fijas.
    Usa una muestra fija de m preguntas y solo acepta mejoras estrictas.
    Termina tras una pasada sin cambios o al completar I pasadas.
    """
    aleatorio = random.Random(semilla)
    muestra = aleatorio.sample(range(instancia["M"]), m)
    configuracion = list(inicio) if inicio is not None else [0] * instancia["d"]
    pasadas = 0
    convergio = False
    for _ in range(I):
        pasadas += 1
        cambio = False
        for categoria in range(instancia["d"]):
            puntajes = []
            for opcion in range(instancia["c"]):
                candidata = configuracion.copy()
                candidata[categoria] = opcion
                puntajes.append(sum(oraculo.acierta(candidata, q) for q in muestra))
            mejor = configuracion[categoria]
            for opcion in range(instancia["c"]):
                if puntajes[opcion] > puntajes[mejor]:
                    mejor = opcion
            if mejor != configuracion[categoria]:
                configuracion[categoria] = mejor
                cambio = True
        if not cambio:
            convergio = True
            break
    return {
        "configuracion": tuple(configuracion), "pasadas": pasadas,
        "convergio": convergio,
    }


# ----------------------------------------------------- ejecucion y medicion
def ejecutarAlgoritmo(instancia, algoritmo, *, m0=1, m=50, I=20, inicio=None, semilla=0):
    """
    Ejecuta el algoritmo y devuelve sus parametros, tiempos y consultas.
    Mide la calidad final con M consultas adicionales, fuera de la busqueda.
    Todos los algoritmos devuelven los mismos campos.
    """
    validarInstancia(instancia)
    _validarParametros(instancia, algoritmo, m0, m, I, inicio, semilla)
    oraculo = Oraculo(instancia)
    comienzo = time.perf_counter()
    if algoritmo == "fuerzaBruta":
        busqueda = _fuerzaBruta(instancia, oraculo)
    elif algoritmo in ("backtrackingSinPoda", "backtrackingConPoda"):
        busqueda = _backtracking(instancia, oraculo, algoritmo == "backtrackingConPoda")
    elif algoritmo == "successiveHalving":
        busqueda = _successiveHalving(instancia, oraculo, m0, semilla)
    else:
        busqueda = _coordinateSearch(instancia, oraculo, m, I, inicio, semilla)
    tiempoBusqueda = time.perf_counter() - comienzo

    # Mide la calidad sin alterar la busqueda
    validacion = Oraculo(instancia)
    comienzo = time.perf_counter()
    aciertos = sum(validacion.acierta(busqueda["configuracion"], q) for q in range(instancia["M"]))
    tiempoValidacion = time.perf_counter() - comienzo

    resultado = dict.fromkeys(camposResultado)
    resultado.update({
        "algoritmo": algoritmo, "d": instancia["d"], "c": instancia["c"],
        "K": instancia["c"] ** instancia["d"], "M": instancia["M"],
        "r": instancia["r"], "k": instancia.get("k"),
        "pRegla": instancia.get("pRegla"), "semillaInstancia": instancia.get("semilla"),
        "semillaAlgoritmo": semilla if algoritmo in (
            "successiveHalving", "coordinateSearch") else None,
        "m0": m0 if algoritmo == "successiveHalving" else None,
        "m": m if algoritmo == "coordinateSearch" else None,
        "I": I if algoritmo == "coordinateSearch" else None,
        "inicio": (tuple(inicio) if inicio is not None else (0,) * instancia["d"])
        if algoritmo == "coordinateSearch" else None,
        "aciertos": aciertos, "precision": aciertos / instancia["M"],
        "consultasBusqueda": oraculo.consultas,
        "consultasValidacion": validacion.consultas,
        "consultasTotales": oraculo.consultas + validacion.consultas,
        "tiempoBusquedaSeg": tiempoBusqueda, "tiempoValidacionSeg": tiempoValidacion,
        "tiempoTotalSeg": tiempoBusqueda + tiempoValidacion,
    })
    resultado.update(busqueda)
    return resultado


# --------------------------------------------------------- resultados en csv
def guardarResultados(resultados, ruta):
    """
    Guarda una fila por ejecucion y devuelve la ruta del archivo.
    Si la ruta ya existe, reemplaza su contenido.
    """
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=camposResultado)
        escritor.writeheader()
        for resultado in resultados:
            fila = resultado.copy()
            for campo in ("configuracion", "inicio"):
                if fila[campo] is not None:
                    fila[campo] = json.dumps(fila[campo])
            escritor.writerow(fila)
    return ruta


# ------------------------------------------------------------- prueba inicial
def ejecutarPrueba(*, d=4, c=2, M=40, r=24, k=4, pRegla=0.6,
                semillas=(0, 1, 2), semillaAlgoritmo=0, m0=1, m=8, I=20,
                algoritmos=algoritmosDisponibles):
    """
    Genera una instancia por semilla y ejecuta los algoritmos elegidos.
    Cada algoritmo recibe los mismos datos para poder compararlos.
    Devuelve los resultados sin escribir archivos.
    """
    algoritmos = tuple(algoritmos)
    if not algoritmos:
        raise ValueError("Selecciona al menos un algoritmo")
    resultados = []
    for semilla in semillas:
        instancia = generarInstancia(d, c, M, r, k, pRegla, semilla)
        # Revisa las muestras antes de buscar
        for algoritmo in algoritmos:
            _validarParametros(instancia, algoritmo, m0, m, I, None, semillaAlgoritmo)
        for algoritmo in algoritmos:
            resultados.append(ejecutarAlgoritmo(
                instancia, algoritmo, m0=m0, m=m, I=I, semilla=semillaAlgoritmo,
            ))
    if not resultados:
        raise ValueError("Selecciona al menos una semilla")
    return resultados


# ------------------------------------------------------ ejecucion de la prueba
def principal():
    """
    Ejecuta la prueba con los parametros definidos aqui y guarda el CSV.
    Muestra un resumen de precision, consultas y tiempo por ejecucion.
    """
    # Cambia aqui los datos de la prueba
    resultados = ejecutarPrueba(
        d=4, c=2, M=40, r=24, k=4, pRegla=0.6,
        semillas=(0, 1, 2), semillaAlgoritmo=0, m0=1, m=8, I=20,
    )
    ruta = Path.cwd() / "resultados" / "pruebaSimplificada.csv"
    guardarResultados(resultados, ruta)
    for resultado in resultados:
        print(f"semilla={resultado['semillaInstancia']} "
            f"{resultado['algoritmo']:<22} precision={resultado['precision']:.3f} "
            f"consultas={resultado['consultasBusqueda']} "
            f"tiempo={resultado['tiempoBusquedaSeg']:.6f}s")
    print(f"\n{len(resultados)} resultados guardados en {ruta}")


if __name__ == "__main__":
    principal()
