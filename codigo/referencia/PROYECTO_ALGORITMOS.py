"""
Proyecto ADA 2026-2 - Optimizacion de configuraciones de prompt.
Pieza 1 y 2: simulador (modelo de cobertura) + backtracking con poda.

Modelo de cobertura
-------------------
- Universo de reglas R = {0, ..., r-1}.
- Cada opcion (categoria j, opcion o) satisface un subconjunto de reglas
  (guardado como bitmask en un entero de Python).
- Cada instancia q exige un subconjunto de reglas (bitmask).
- Una configuracion i = (o_1, ..., o_d) cubre la UNION de las reglas de sus
  d opciones. Acierta la instancia q  <=>  reglas_q esta contenido en esa union
  (evaluacion todo-o-nada).

Contabilidad de costo
---------------------
- consultas : numero de lecturas de a(i, q). Es la unidad del presupuesto B.
- nodos     : nodos del arbol de decision visitados.
- ops       : operaciones elementales de bitmask (para validar T(n)).
"""
import random
import time
from itertools import product


# ---------------------------------------------------------------- generador
def generar_instancia(d, c, M, r=24, k=4, p_regla=0.6, seed=0):
    """Genera una instancia sintetica.

    d: categorias, c: opciones por categoria, M: instancias de prueba,
    r: numero de reglas, k: reglas que exige cada instancia,
    p_regla: prob. aprox. de que una configuracion aleatoria cubra una regla
             (se mantiene constante al crecer d).
    """
    rng = random.Random(seed)
    # prob. por opcion tal que 1-(1-p_opt)^d = p_regla
    p_opt = 1 - (1 - p_regla) ** (1 / d)
    opciones = []
    for _ in range(d):
        cat = []
        for _ in range(c):
            mask = 0
            for regla in range(r):
                if rng.random() < p_opt:
                    mask |= 1 << regla
            cat.append(mask)
        opciones.append(cat)
    instancias = []
    for _ in range(M):
        reglas = rng.sample(range(r), k)
        m = 0
        for x in reglas:
            m |= 1 << x
        instancias.append(m)
    return {"d": d, "c": c, "M": M, "r": r,
            "opciones": opciones, "instancias": instancias}


# ----------------------------------------------------------------- consulta
class Oraculo:
    """Simula el LLM: cada llamada a acierta() cuesta 1 consulta."""

    def __init__(self, inst):
        self.inst = inst
        self.consultas = 0

    def cobertura(self, config):
        cov = 0
        for j, o in enumerate(config):
            cov |= self.inst["opciones"][j][o]
        return cov

    def acierta(self, config, q):
        self.consultas += 1
        cov = self.cobertura(config)
        req = self.inst["instancias"][q]
        return (req & ~cov) == 0


# ------------------------------------------------------------- fuerza bruta
def fuerza_bruta(inst):
    """Evalua las K = c^d configuraciones en las M instancias: M*K consultas."""
    orc = Oraculo(inst)
    d, c, M = inst["d"], inst["c"], inst["M"]
    mejor, mejor_aciertos = None, -1
    for config in product(range(c), repeat=d):
        aciertos = sum(orc.acierta(config, q) for q in range(M))
        if aciertos > mejor_aciertos:
            mejor, mejor_aciertos = config, aciertos
    return {"config": mejor, "precision": mejor_aciertos / M,
            "consultas": orc.consultas, "nodos": None}


# ------------------------------------------------------ backtracking + poda
def backtracking(inst, poda=True):
    """Backtracking sobre el arbol de decisiones (una categoria por nivel).

    Cota superior optimista en un nodo de profundidad j con cobertura parcial
    `cov`: una instancia q aun PUEDE acertar si
        req_q  contenido en  cov | sufijo[j]
    donde sufijo[j] es la union de TODAS las opciones de las categorias j..d-1.
    UB = (#instancias que aun pueden acertar) / M.
    Se poda la rama si UB <= mejor precision encontrada (no puede mejorarla).
    Con poda=False no se corta nada: es el peor caso Theta(M*c^d).
    """
    d, c, M = inst["d"], inst["c"], inst["M"]
    opciones, reqs = inst["opciones"], inst["instancias"]
    orc = Oraculo(inst)

    # sufijo[j] = union de todas las opciones de las categorias j..d-1
    sufijo = [0] * (d + 1)
    for j in range(d - 1, -1, -1):
        u = 0
        for m in opciones[j]:
            u |= m
        sufijo[j] = sufijo[j + 1] | u

    estado = {"mejor": -1, "config": None, "nodos": 0, "podados": 0, "ops": 0}
    actual = [0] * d

    def cota(j, cov):
        techo = cov | sufijo[j]
        estado["ops"] += M
        return sum(1 for q in range(M) if (reqs[q] & ~techo) == 0)

    def rec(j, cov):
        estado["nodos"] += 1
        if j == d:  # hoja: se evalua la configuracion en las M instancias
            aciertos = sum(orc.acierta(tuple(actual), q) for q in range(M))
            estado["ops"] += M
            if aciertos > estado["mejor"]:
                estado["mejor"], estado["config"] = aciertos, tuple(actual)
            return
        if poda and estado["mejor"] >= 0 and cota(j, cov) <= estado["mejor"]:
            estado["podados"] += 1
            return
        for o in range(c):
            actual[j] = o
            rec(j + 1, cov | opciones[j][o])

    rec(0, 0)
    return {"config": estado["config"], "precision": estado["mejor"] / M,
            "consultas": orc.consultas, "nodos": estado["nodos"],
            "podados": estado["podados"], "ops": estado["ops"]}


# --------------------------------------------------------------- verificacion
if __name__ == "__main__":
    print("== Verificacion: backtracking == fuerza bruta ==")
    for seed in range(5):
        inst = generar_instancia(d=6, c=3, M=40, seed=seed)
        fb = fuerza_bruta(inst)
        bt = backtracking(inst)
        ok = abs(fb["precision"] - bt["precision"]) < 1e-12
        print(f"seed={seed} precision FB={fb['precision']:.3f} "
              f"BT={bt['precision']:.3f} OK={ok} | consultas FB={fb['consultas']} "
              f"BT={bt['consultas']} | nodos BT={bt['nodos']}")

    print("\n== Peor caso (sin poda) vs con poda, c=3, M=50 ==")
    print(f"{'d':>3} {'K=c^d':>8} {'nodos_sin':>10} {'nodos_con':>10} "
          f"{'cons_sin':>9} {'cons_con':>9} {'t_sin(s)':>9} {'t_con(s)':>9}")
    for d in range(4, 11):
        inst = generar_instancia(d=d, c=3, M=50, seed=1)
        t0 = time.perf_counter()
        sin = backtracking(inst, poda=False)
        t1 = time.perf_counter()
        con = backtracking(inst, poda=True)
        t2 = time.perf_counter()
        print(f"{d:>3} {3**d:>8} {sin['nodos']:>10} {con['nodos']:>10} "
              f"{sin['consultas']:>9} {con['consultas']:>9} "
              f"{t1-t0:>9.4f} {t2-t1:>9.4f}")