import hashlib
import json
import random
import time
from collections import defaultdict
from pathlib import Path

from oraculo import RANURAS
from ayudas import curva

random.seed(0)

REGLA = 1                      #? cambiar a 1, 2 o 3 antes de cada corrida
NOMBRE = "Alejandro Rojas Casas"
VARIANTE = "búsqueda local o metaheurística"

INSTANCIAS = busqueda          
N_OPCIONES = 8                 
MAX_PASADAS = 3                
MAX_EVALS = 106                
TEMPERATURA = 0.0
SEMILLA = 1
SOLO_CACHE = True           

historial = []                 
vistas = {}                    
carpetaSalidas = Path("sustentacion")

print("cache:", len(oraculo.cache), "respuestas | busqueda:", len(INSTANCIAS))


# ------------------------------------------------------ huellas del cache
def huella(config):
    """
    Repite _id_config del oraculo para reconocer configs ya guardadas.
    """
    return hashlib.md5(json.dumps(config, sort_keys=True).encode()).hexdigest()[:8]


def configsCompletas():
    """
    Devuelve las huellas con las 100 respuestas de busqueda en el cache.
    """
    ids = {str(x["id"]) for x in INSTANCIAS}
    porConfig = defaultdict(set)
    for clave in oraculo.cache:
        partes = clave.split("|")
        if len(partes) == 4 and partes[0] == oraculo.nombre_modelo and partes[3] == "1":
            if partes[2] in ids:
                porConfig[partes[1]].add(partes[2])
    return {h for h, encontrados in porConfig.items() if encontrados >= ids}


completas = configsCompletas()


def enCache(config):
    return huella(config) in completas


# ------------------------------------------------------ medicion
def armar_config(indices):
    cfg = dict(zip(RANURAS, indices))
    cfg["temperatura"] = TEMPERATURA
    return cfg


def medir(indices):
    """Evalua una config en las INSTANCIAS. Si ya se midio, no vuelve a consultar."""
    clave = tuple(indices)
    if clave not in vistas:
        t0 = time.perf_counter()
        r = oraculo.evaluar(armar_config(clave), INSTANCIAS, semilla=SEMILLA)
        vistas[clave] = r.precision
        historial.append(r.precision)
        print(f"eval {len(historial):3d}  {r.precision:5.1%}  "
            f"({time.perf_counter() - t0:5.0f} s)  config {clave}")
    return vistas[clave]


def libre(cand):
    """Indica si la candidata puede medirse sin salir del cache."""
    return not (SOLO_CACHE and not enCache(armar_config(cand)))


# ------------------------------------------------------ funcion con regla
def elegirOpcion(actual, regla):
    """
    Elige el indice de la ranura en turno con las tres reglas.
    """
    if regla == 1:
        mejor_p = medir(actual)
        for pasada in range(1, MAX_PASADAS + 1):
            hubo_cambio = False
            print(f"\n=== pasada {pasada} ===")
            for j, ranura in enumerate(RANURAS):
                mejor_o = actual[j]
                for o in range(N_OPCIONES):
                    if o == actual[j]:
                        continue
                    cand = list(actual)
                    cand[j] = o
                    if not libre(cand):
                        continue
                    p = medir(cand)
                    if p > mejor_p:        # solo se cambia si es ESTRICTAMENTE mejor
                        mejor_p, mejor_o = p, o
                if mejor_o != actual[j]:
                    actual[j] = mejor_o
                    hubo_cambio = True
                    print(f"  -> {ranura}: opcion {mejor_o}  (mejor {mejor_p:.1%})")
            #? Indice nuevo en cualquier ranura, no solo la del turno
            while len(historial) < MAX_EVALS:
                vecinos = []
                for j, ranura in enumerate(RANURAS):
                    for o in range(N_OPCIONES):
                        if o == actual[j]:
                            continue
                        cand = list(actual)
                        cand[j] = o
                        if not libre(cand):
                            continue
                        vecinos.append((medir(cand), j, o))
                p, j, o = max(vecinos, default=(mejor_p, None, None))
                if j is None or p <= mejor_p:
                    break
                actual[j], mejor_p, hubo_cambio = o, p, True
                print(f"  -> {RANURAS[j]}: opcion {o}  (mejor {mejor_p:.1%})")
            if not hubo_cambio or len(historial) >= MAX_EVALS:
                break
        return mejor_p, actual

    if regla == 2:
        caminos = [(medir(list(actual)), list(actual))]
        for pasada in range(1, MAX_PASADAS + 1):
            nuevos = []
            for _, base in caminos:
                for j, ranura in enumerate(RANURAS):
                    marcadas = []
                    for o in range(N_OPCIONES):
                        cand = list(base)
                        cand[j] = o
                        if not libre(cand):
                            continue
                        marcadas.append((medir(cand), cand))
                    marcadas.sort(key=lambda t: t[0], reverse=True)
                    nuevos.extend(marcadas[:2])   #? dos mejores indices por ranura
            caminos = sorted(nuevos, key=lambda t: t[0], reverse=True)[:2]
            print(f"pasada {pasada}: mejor {caminos[0][0]:.1%} | {len(caminos)} caminos")
            if len(historial) >= MAX_EVALS:
                break
        return caminos[0]

    if regla == 3:
        resultados = []
        for grupo in (RANURAS[:2], RANURAS[2:]):   #? partir las ranuras en dos grupos
            base = list(actual)
            mejor_p = medir(base)
            for pasada in range(1, MAX_PASADAS + 1):
                hubo_cambio = False
                for j, ranura in enumerate(RANURAS):
                    if ranura not in grupo:
                        continue                  #? el otro grupo queda fijo
                    mejor_o = base[j]
                    for o in range(N_OPCIONES):
                        if o == base[j]:
                            continue
                        cand = list(base)
                        cand[j] = o
                        if not libre(cand):
                            continue
                        p = medir(cand)
                        if p > mejor_p:
                            mejor_p, mejor_o = p, o
                    if mejor_o != base[j]:
                        base[j] = mejor_o
                        hubo_cambio = True
                if not hubo_cambio or len(historial) >= MAX_EVALS:
                    break
            print(f"grupo {grupo}: mejor {mejor_p:.1%}")
            resultados.append((mejor_p, base))
        return max(resultados, key=lambda t: t[0])

    raise ValueError("regla debe ser 1, 2 o 3")


# ------------------------------------------------------ corrida y salida
actual = [random.randrange(N_OPCIONES) for _ in RANURAS]
mejor_p, actual = elegirOpcion(actual, REGLA)
mejor = (mejor_p, armar_config(actual))   # formato que esperan las celdas siguientes

texto = (f"Nombre: {NOMBRE}\n"
        f"Variante: {VARIANTE}\n"
        f"Regla: {REGLA}\n"
        f"Configuración elegida: {mejor[1]}\n"
        f"Precisión de búsqueda: {mejor[0]:.1%}\n"
        f"Instancias de búsqueda: {len(INSTANCIAS)}\n")
(carpetaSalidas / f"salida_regla{REGLA}.txt").write_text(texto, encoding="utf-8")
print("\n" + texto)
curva(historial)
