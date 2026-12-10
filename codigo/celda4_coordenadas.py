# ============================================================
# CELDA 4 - Ascenso por coordenadas (Coordinate Search)
# Pegar en la celda 4 del notebook, BORRANDO la busqueda aleatoria.
# Las celdas de abajo usan: mejor, INSTANCIAS, historial.
# ============================================================
import random
import time

from oraculo import RANURAS
from ayudas import curva

random.seed(0)

INSTANCIAS = busqueda          # las instancias de busqueda (ver cuantas imprime la celda 3)
N_OPCIONES = 8                 # opciones por ranura (k_max)
MAX_PASADAS = 3                # I: limite de pasadas
MAX_EVALS = 106                # tope de las 3 pasadas (36 + 35 + 35)
TEMPERATURA = 0.0

historial = []                 # precision de cada evaluacion registrada
vistas = {}                    # config (tupla de indices) -> precision


def armar_config(indices):
    cfg = dict(zip(RANURAS, indices))
    cfg["temperatura"] = TEMPERATURA
    return cfg


def medir(indices):
    """Evalua una config en las INSTANCIAS. Si ya se midio, no vuelve a consultar."""
    clave = tuple(indices)
    if clave not in vistas:
        t0 = time.perf_counter()
        r = oraculo.evaluar(armar_config(clave), INSTANCIAS, semilla=1)
        vistas[clave] = r.precision
        historial.append(r.precision)
        print(f"eval {len(historial):3d}  {r.precision:5.1%}  "
              f"({time.perf_counter() - t0:5.0f} s)  config {clave}")
    return vistas[clave]


# --- inicio: una config al azar --------------------------------------
actual = [random.randrange(N_OPCIONES) for _ in RANURAS]
mejor_p = medir(actual)

# --- pasadas ----------------------------------------------------------
for pasada in range(1, MAX_PASADAS + 1):
    hubo_cambio = False
    print(f"\n=== pasada {pasada} ===")
    for j, ranura in enumerate(RANURAS):
        mejor_o = actual[j]
        for o in range(N_OPCIONES):
            if o == actual[j]:
                continue
            if len(historial) >= MAX_EVALS:
                break
            cand = list(actual)
            cand[j] = o
            p = medir(cand)
            if p > mejor_p:            # solo se cambia si es ESTRICTAMENTE mejor
                mejor_p, mejor_o = p, o
        if mejor_o != actual[j]:
            actual[j] = mejor_o
            hubo_cambio = True
            print(f"  -> {ranura}: opcion {mejor_o}  (mejor {mejor_p:.1%})")
    if not hubo_cambio or len(historial) >= MAX_EVALS:
        break

mejor = (mejor_p, armar_config(actual))   # formato que esperan las celdas siguientes
print("\nmejor configuracion:", mejor[1])
print(f"evaluaciones nuevas: {len(historial)}  |  "
      f"consultas (config x instancia): {len(historial) * len(INSTANCIAS)}")
curva(historial)
