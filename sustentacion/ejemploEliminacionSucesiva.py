# ============================================================
# CELDA 4 - Eliminación sucesiva (individual: reglas 1, 2 y 3)
# ============================================================
import hashlib
import json
import os
from collections import defaultdict

from oraculo import RANURAS

INSTANCIAS = busqueda
SEMILLA = 1
REGLA = 1


def huella(config):
    return hashlib.md5(json.dumps(config, sort_keys=True).encode()).hexdigest()[:8]


# Solo candidatas con las 100 respuestas ya guardadas en el caché
idsBusqueda = {str(x["id"]) for x in INSTANCIAS}
porConfig = defaultdict(set)
for clave in oraculo.cache:
    partes = clave.split("|")
    if len(partes) == 4 and partes[0] == oraculo.nombre_modelo and partes[3] == "1":
        if partes[2] in idsBusqueda:
            porConfig[partes[1]].add(partes[2])
completas = {h for h, ids in porConfig.items() if ids >= idsBusqueda}
candidatas = [c for c in CONFIGS if huella(c) in completas]
print("candidatas con caché completo:", len(candidatas))


def precision(cfg):
    return oraculo.evaluar(cfg, INSTANCIAS, semilla=SEMILLA).precision


def pasan(marcadas, regla):
    # regla 2: en la última ronda quedan las dos mejores y gana la mejor en las 100
    if regla == 2 and len(marcadas) <= 3:
        dos = [cfg for _, cfg in marcadas[:2]]
        return [max(dos, key=precision)]
    return [cfg for _, cfg in marcadas[:max(1, len(marcadas) // 2)]]


def eliminacion(candidatas, regla):
    ronda = 0
    while len(candidatas) > 1:
        m = min(2 ** ronda, len(INSTANCIAS))
        muestra = INSTANCIAS[:m]
        marcadas = []
        for cfg in candidatas:
            p = oraculo.evaluar(cfg, muestra, semilla=SEMILLA).precision
            marcadas.append((p, cfg))
        marcadas.sort(key=lambda t: t[0], reverse=True)
        candidatas = pasan(marcadas, regla)
        print(f"ronda {ronda + 1}: {len(marcadas)} configs | muestra {m:3d} | mejor {marcadas[0][0]:.1%}")
        ronda += 1
    return candidatas[0]


if REGLA == 3:
    # regla 3: se parten en dos listas por el rol y se corre la eliminación en cada una
    listaA = [c for c in candidatas if c["rol"] < 4]
    listaB = [c for c in candidatas if c["rol"] >= 4]
    print("lista A:", len(listaA), "| lista B:", len(listaB))
    ganadoraA = eliminacion(listaA, REGLA)
    ganadoraB = eliminacion(listaB, REGLA)
    ganadora = max([ganadoraA, ganadoraB], key=precision)
else:
    ganadora = eliminacion(candidatas, REGLA)

mejor = (precision(ganadora), ganadora)

if REGLA == 1:
    # regla 1: se cambia una ranura de la ganadora; si sube, se acepta
    hubo_cambio = True
    while hubo_cambio:
        hubo_cambio = False
        for ranura in RANURAS:
            for o in range(8):
                if o == mejor[1][ranura]:
                    continue
                cand = dict(mejor[1])
                cand[ranura] = o
                p = precision(cand)
                if p > mejor[0]:
                    mejor = (p, cand)
                    hubo_cambio = True
                    print(f"  -> {ranura}: opcion {o}  (mejor {p:.1%})")

salida = (f"nombre: miguel angel pinilla\n"
          f"Variante: eliminación sucesiva\n"
          f"Regla: {REGLA}\n"
          f"Configuración elegida: {mejor[1]}\n"
          f"Precisión de búsqueda: {mejor[0]:.1%}\n"
          f"Instancias de búsqueda: {len(INSTANCIAS)}\n")
print(salida)
os.makedirs("sustentacion", exist_ok=True)
with open(f"sustentacion/salida_regla{REGLA}.txt", "w", encoding="utf-8") as f:
    f.write(salida)
