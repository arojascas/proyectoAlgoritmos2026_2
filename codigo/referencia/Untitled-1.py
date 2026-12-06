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



# ------------------------------------------------------- successive halving
def successive_halving(inst, m0=1, seed=0):
    """Successive Halving (eliminacion por rondas).

    Ronda r (r = 0, 1, ...): quedan K/2^r candidatos y cada uno se evalua en
    m_r = m0 * 2^r instancias (la misma muestra para todos, para comparar
    en igualdad de condiciones). Se descarta la mitad peor evaluada.
    Costo de la ronda r:  (K/2^r) * (m0 * 2^r) = K * m0  (no depende de r).
    Con K = 2^R hay R = log2(K) rondas  ->  costo total EXACTO = K * m0 * log2(K).
    Requisito: la ultima ronda usa m0 * K/2 instancias, o sea m0*K/2 <= M.
    """
    rng = random.Random(seed)
    d, c, M = inst["d"], inst["c"], inst["M"]
    orc = Oraculo(inst)
    candidatos = list(product(range(c), repeat=d))
    K = len(candidatos)
    ronda = 0
    while len(candidatos) > 1:
        m = m0 * 2 ** ronda
        if m > M:
            raise ValueError(f"m0*2^ronda={m} supera M={M}")
        muestra = rng.sample(range(M), m)
        puntajes = []
        for cfg in candidatos:
            aciertos = sum(orc.acierta(cfg, q) for q in muestra)
            puntajes.append((aciertos, rng.random(), cfg))  # desempate al azar
        puntajes.sort(reverse=True)
        candidatos = [p[2] for p in puntajes[:(len(puntajes) + 1) // 2]]
        ronda += 1
    ganadora = candidatos[0]
    # calidad real de la ganadora (esta medicion NO cuenta como consultas)
    ev = Oraculo(inst)
    prec = sum(ev.acierta(ganadora, q) for q in range(M)) / M
    return {"config": ganadora, "precision": prec,
            "consultas": orc.consultas, "rondas": ronda, "K": K}


# ----------------------------------------------------- coordinate search
def coordinate_search(inst, m=50, I=20, inicio=None, seed=0):
    """Busqueda local por descenso de coordenadas.

    Se fija UNA muestra de m instancias para toda la corrida. En cada paso se
    toma una categoria j, se fijan las otras d-1 y se evaluan sus c opciones
    (c evaluaciones de m consultas = c*m consultas). Se cambia la opcion solo
    si alguna es ESTRICTAMENTE mejor que la actual. Una pasada recorre las d
    categorias: costo exacto  d*c*m  consultas. Se detiene al converger (una
    pasada sin cambios) o tras I pasadas  ->  T = pasadas * d * c * m <= I*d*c*m.
    """
    rng = random.Random(seed)
    d, c, M = inst["d"], inst["c"], inst["M"]
    orc = Oraculo(inst)
    muestra = rng.sample(range(M), m)
    cfg = list(inicio) if inicio is not None else [0] * d
    pasadas = 0
    for _ in range(I):
        pasadas += 1
        cambio = False
        for j in range(d):
            puntajes = []
            for o in range(c):
                cand = cfg.copy()
                cand[j] = o
                puntajes.append(sum(orc.acierta(tuple(cand), q) for q in muestra))
            mejor = cfg[j]
            for o in range(c):
                if puntajes[o] > puntajes[mejor]:  # estrictamente mejor
                    mejor = o
            if mejor != cfg[j]:
                cfg[j] = mejor
                cambio = True
        if not cambio:
            break
    ev = Oraculo(inst)  # calidad real (no cuenta como consultas)
    prec = sum(ev.acierta(tuple(cfg), q) for q in range(M)) / M
    return {"config": tuple(cfg), "precision": prec,
            "consultas": orc.consultas, "pasadas": pasadas}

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

    print("\n== Successive Halving: costo medido vs teoria (c=2, m0=1, M=600) ==")
    print(f"{'d':>3} {'K=2^d':>6} {'rondas':>6} {'cons_SH':>8} {'K*m0*log2K':>11} "
          f"{'K*M (FB)':>9} {'prec_SH':>8} {'prec_opt':>8} {'t_SH(s)':>8}")
    for d in range(4, 11):
        inst = generar_instancia(d=d, c=2, M=600, seed=1)
        t0 = time.perf_counter()
        sh = successive_halving(inst, m0=1, seed=0)
        t1 = time.perf_counter()
        opt = backtracking(inst)
        print(f"{d:>3} {2**d:>6} {sh['rondas']:>6} {sh['consultas']:>8} "
              f"{2**d * 1 * d:>11} {2**d * 600:>9} {sh['precision']:>8.3f} "
              f"{opt['precision']:>8.3f} {t1-t0:>8.4f}")

    print("\n== Calidad de SH segun m0 (d=8, c=2, M=600, 20 instancias distintas) ==")
    for m0 in (1, 2, 4):
        razones, halladas, cons = [], 0, 0
        for seed in range(20):
            inst = generar_instancia(d=8, c=2, M=600, seed=100 + seed)
            sh = successive_halving(inst, m0=m0, seed=seed)
            opt = backtracking(inst)
            razones.append(sh["precision"] / opt["precision"])
            halladas += abs(sh["precision"] - opt["precision"]) < 1e-12
            cons = sh["consultas"]
        print(f"m0={m0}: consultas={cons} (teoria {256*m0*8}) | "
              f"precision media SH/optima = {sum(razones)/len(razones):.3f} | "
              f"encontro el optimo en {halladas}/20")

    print("\n== Independencia de M (d=8, c=2, m0=1, K=256) ==")
    print(f"{'M':>6} {'consultas':>10} {'K*m0*log2K':>11}")
    for M in (130, 300, 600, 2000, 5000):
        inst = generar_instancia(d=8, c=2, M=M, seed=1)
        sh = successive_halving(inst, m0=1, seed=0)
        print(f"{M:>6} {sh['consultas']:>10} {256 * 1 * 8:>11}")

    print("\n== Coordinate Search: costo medido vs teoria (c=3, m=50, M=600, I=20) ==")
    print(f"{'d':>3} {'K=3^d':>7} {'pasadas':>7} {'cons_CS':>8} {'pas*d*c*m':>10} "
          f"{'K*M (FB)':>10} {'prec_CS':>8} {'prec_opt':>8} {'t_CS(s)':>8}")
    for d in range(4, 11):
        inst = generar_instancia(d=d, c=3, M=600, seed=1)
        t0 = time.perf_counter()
        cs = coordinate_search(inst, m=50, I=20, seed=0)
        t1 = time.perf_counter()
        opt = backtracking(inst)
        print(f"{d:>3} {3**d:>7} {cs['pasadas']:>7} {cs['consultas']:>8} "
              f"{cs['pasadas'] * d * 3 * 50:>10} {3**d * 600:>10} "
              f"{cs['precision']:>8.3f} {opt['precision']:>8.3f} {t1-t0:>8.4f}")

    print("\n== Coordinate Search: el costo crece lineal en d (c=3, m=50, M=600) ==")
    print(f"{'d':>4} {'pasadas':>7} {'cons_CS':>8} {'pas*d*c*m':>10}")
    for d in (10, 20, 40, 80):
        inst = generar_instancia(d=d, c=3, M=600, seed=1)
        cs = coordinate_search(inst, m=50, I=20, seed=0)
        print(f"{d:>4} {cs['pasadas']:>7} {cs['consultas']:>8} "
              f"{cs['pasadas'] * d * 3 * 50:>10}")

    print("\n== Optimos locales (d=8, c=3, M=600, 20 instancias, inicio al azar) ==")
    for m in (50, 600):
        halladas, razones, pas = 0, [], []
        for s in range(20):
            inst = generar_instancia(d=8, c=3, M=600, seed=200 + s)
            rng = random.Random(s)
            ini = [rng.randrange(3) for _ in range(8)]
            cs = coordinate_search(inst, m=m, I=20, inicio=ini, seed=s)
            opt = backtracking(inst)
            razones.append(cs["precision"] / opt["precision"])
            halladas += abs(cs["precision"] - opt["precision"]) < 1e-12
            pas.append(cs["pasadas"])
        print(f"m={m:>3}: precision media CS/optima = {sum(razones)/20:.3f} | "
              f"encontro el optimo en {halladas}/20 | pasadas medias = {sum(pas)/20:.1f}")

    print("\n== Comparacion de los 3 algoritmos (d=8, c=2, K=256, M=600, 20 instancias iguales) ==")
    print(f"{'algoritmo':<28} {'consultas medias':>16} {'precision / optima':>18} {'encontro optimo':>16}")
    filas = {"Fuerza bruta": [], "Backtracking con poda": [],
             "Succ. Halving m0=1": [], "Succ. Halving m0=4": [],
             "Coord. Search m=50": [], "Coord. Search m=600": []}
    for s in range(20):
        inst = generar_instancia(d=8, c=2, M=600, seed=300 + s)
        opt = backtracking(inst)
        po = opt["precision"]
        filas["Fuerza bruta"].append((256 * 600, 1.0, True))
        filas["Backtracking con poda"].append((opt["consultas"], 1.0, True))
        for nombre, r in (
            ("Succ. Halving m0=1", successive_halving(inst, m0=1, seed=s)),
            ("Succ. Halving m0=4", successive_halving(inst, m0=4, seed=s)),
        ):
            filas[nombre].append((r["consultas"], r["precision"] / po,
                                  abs(r["precision"] - po) < 1e-12))
        rng = random.Random(s)
        ini = [rng.randrange(2) for _ in range(8)]
        for nombre, m in (("Coord. Search m=50", 50), ("Coord. Search m=600", 600)):
            r = coordinate_search(inst, m=m, I=20, inicio=ini, seed=s)
            filas[nombre].append((r["consultas"], r["precision"] / po,
                                  abs(r["precision"] - po) < 1e-12))
    for nombre, lst in filas.items():
        cons = sum(x[0] for x in lst) / 20
        razon = sum(x[1] for x in lst) / 20
        hall = sum(x[2] for x in lst)
        print(f"{nombre:<28} {cons:>16.0f} {razon:>18.3f} {hall:>13}/20")