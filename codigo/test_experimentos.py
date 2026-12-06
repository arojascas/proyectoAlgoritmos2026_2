import csv
import json
import math
import random
import tempfile
import unittest
from collections import Counter
from itertools import product
from pathlib import Path
from unittest.mock import patch

from experimentos import (
    camposExperimento,
    casosExperimentoA,
    casosExperimentoB,
    ejecutarCaso,
    ejecutarExperimento,
    estadisticas,
    generarResumen,
    leerResultados,
    validarCaso,
)
from prompt_opt import algoritmosDisponibles, camposResultado, ejecutarAlgoritmo, generarInstancia


class PruebasExperimentos(unittest.TestCase):
    def casoPequeno(self, **cambios):
        caso = casosExperimentoA((0,))[0]
        caso.update(d=2, c=2, M=8, r=8, k=2, m=8)
        caso.update(cambios)
        return caso

    # ------------------------------------------------------ protocolo y semillas
    def testProtocoloA(self):
        casos = casosExperimentoA()
        self.assertEqual(len(casos), 30)
        self.assertEqual({c["semilla"] for c in casos}, set(range(30)))
        for caso in casos:
            self.assertEqual((caso["d"], caso["c"], caso["M"], caso["r"]), (6, 2, 40, 24))
            self.assertEqual((caso["m0"], caso["m"], caso["I"]), (1, 40, 10))
            self.assertEqual(caso["modoInicio"], "aleatorio")

    def testProtocoloB(self):
        casos = casosExperimentoB()
        self.assertEqual(len(casos), 59)
        self.assertEqual(sum(c["barrido"] == "d" for c in casos), 35)
        self.assertEqual(sum(c["barrido"] == "c" for c in casos), 12)
        self.assertEqual(sum(c["barrido"] == "r" for c in casos), 12)
        puntoGrande = [c for c in casos if c["d"] == 5 and c["c"] == 8 and c["M"] == 100]
        self.assertEqual({c["semilla"] for c in puntoGrande}, {0, 1, 2})
        for caso in casos:
            self.assertEqual(caso["m"], min(50, caso["M"]))
            self.assertEqual(caso["modoInicio"], "ceros")

    def testCasoComparteDatosYColumnas(self):
        filas = ejecutarCaso(self.casoPequeno())
        self.assertEqual([f["algoritmo"] for f in filas], list(algoritmosDisponibles))
        for fila in filas:
            self.assertEqual(tuple(fila), camposExperimento)
            self.assertEqual(fila["n"], 8)
            self.assertEqual(fila["tamanoC"], 4)
            self.assertEqual(fila["precisionOptima"], filas[0]["precision"])
        self.assertEqual({f["ordenEjecucion"] for f in filas}, {1, 2, 3, 4, 5})

    def testReproducibleSinAlterarRandomGlobal(self):
        estado = random.getstate()
        primera = ejecutarCaso(self.casoPequeno(semilla=7))
        segunda = ejecutarCaso(self.casoPequeno(semilla=7))
        for a, b in zip(primera, segunda):
            for campo in camposExperimento:
                if not campo.startswith("tiempo"):
                    self.assertEqual(a[campo], b[campo], campo)
        self.assertEqual(estado, random.getstate())

    def testInicioAleatorioRegistrado(self):
        caso = self.casoPequeno(semilla=4)
        fila = ejecutarCaso(caso)[-1]
        aleatorio = random.Random(10004)
        self.assertEqual(fila["inicio"], tuple(aleatorio.randrange(2) for _ in range(2)))
        self.assertEqual(fila["semillaInicio"], 10004)

    def testInicioDeCeros(self):
        fila = ejecutarCaso(self.casoPequeno(modoInicio="ceros"))[-1]
        self.assertEqual(fila["inicio"], (0, 0))
        self.assertIsNone(fila["semillaInicio"])

    # ------------------------------------------------------ teoria y casos limite
    def testCostosMedidosYTeoricos(self):
        filas = ejecutarCaso(self.casoPequeno())
        for fila in filas:
            if fila["consultasTeoricas"] is not None:
                self.assertEqual(fila["consultasBusqueda"], fila["consultasTeoricas"])
                self.assertEqual(fila["razonConsultas"], 1)
            self.assertLessEqual(fila["consultasBusqueda"], fila["cotaConsultas"])
        self.assertEqual(filas[1]["nodosTeoricos"], 7)
        self.assertIsNone(filas[2]["consultasTeoricas"])
        self.assertEqual(filas[1]["ahorroNodos"], 0)

    def testHalvingConRedondeos(self):
        filas = ejecutarCaso(self.casoPequeno(c=3, M=10, m=10))
        fila = filas[3]
        self.assertEqual(fila["consultasBusqueda"], 47)
        self.assertEqual(fila["muestraMaximaSH"], 8)
        self.assertEqual(fila["estado"], "ejecutado")

    def testOmisionNoEsMedicionCero(self):
        filas = ejecutarCaso(self.casoPequeno(d=4, M=3, m=3))
        fila = filas[3]
        self.assertEqual(fila["estado"], "omitido")
        self.assertIn("Requiere 8", fila["motivo"])
        for campo in ("precision", "consultasBusqueda", "tiempoBusquedaSeg",
                      "configuracion", "ordenEjecucion", "razonOptimo"):
            self.assertIsNone(fila[campo])
        self.assertEqual(fila["consultasTeoricas"], 64)

    def testOmisionConKImpar(self):
        fila = ejecutarCaso(self.casoPequeno(c=3, M=7, m=7))[3]
        self.assertEqual(fila["estado"], "omitido")
        self.assertEqual(fila["muestraMaximaSH"], 8)

    def testOptimoCeroSinDivisionPorCero(self):
        filas = ejecutarCaso(self.casoPequeno(pRegla=0))
        for fila in filas:
            self.assertEqual(fila["aciertos"], 0)
            self.assertIsNone(fila["razonOptimo"])
            self.assertEqual(fila["brechaOptimo"], 0)
            self.assertTrue(fila["encontroOptimo"])
        self.assertEqual(estadisticas(filas, "razonOptimo")["cantidad"], 0)

    def testDetectaConsultasCorruptas(self):
        filas = ejecutarCaso(self.casoPequeno())
        filas[0]["consultasBusqueda"] += 1
        with self.assertRaises(ValueError):
            validarCaso(filas)

    def testDetectaExactosEnDesacuerdo(self):
        filas = ejecutarCaso(self.casoPequeno(pRegla=1))
        filas[2]["aciertos"] -= 1
        filas[2]["precision"] = filas[2]["aciertos"] / 8
        with self.assertRaises(ValueError):
            validarCaso(filas)

    def testDetectaNotacionConfundida(self):
        filas = ejecutarCaso(self.casoPequeno())
        filas[0]["n"] = filas[0]["d"]
        with self.assertRaises(ValueError):
            validarCaso(filas)

    def testDetectaOmisionInjustificada(self):
        filas = ejecutarCaso(self.casoPequeno())
        filas[3]["estado"] = "omitido"
        with self.assertRaises(ValueError):
            validarCaso(filas)

    def testDetectaAlgoritmoDuplicado(self):
        filas = ejecutarCaso(self.casoPequeno())
        filas[-1] = filas[0].copy()
        with self.assertRaises(ValueError):
            validarCaso(filas)

    # ------------------------------------------------------ csv y resumen
    def testEstadisticasMuestrales(self):
        filas = [
            {"estado": "ejecutado", "precision": 1},
            {"estado": "ejecutado", "precision": 3},
            {"estado": "omitido", "precision": 0},
            {"estado": "ejecutado", "precision": None},
        ]
        datos = estadisticas(filas, "precision")
        self.assertEqual(datos["cantidad"], 2)
        self.assertEqual(datos["media"], 2)
        self.assertEqual(datos["mediana"], 2)
        self.assertAlmostEqual(datos["desviacion"], math.sqrt(2))
        self.assertIsNone(estadisticas(filas[:1], "precision")["desviacion"])

    def testCsvConservaTipos(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as carpeta:
            ruta = Path(carpeta) / "a.csv"
            filas = ejecutarExperimento([self.casoPequeno()], ruta)
            otras = leerResultados(ruta)
            self.assertEqual(filas, otras)
            self.assertIsInstance(filas[-1]["inicio"], tuple)
            self.assertIsInstance(filas[0]["encontroOptimo"], bool)
            self.assertEqual(len(filas), 5)

    def testCsvRegistraMotivoYVacios(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as carpeta:
            ruta = Path(carpeta) / "a.csv"
            ejecutarExperimento([self.casoPequeno(d=4, M=3, m=3)], ruta)
            with ruta.open(encoding="utf-8-sig", newline="") as archivo:
                fila = list(csv.DictReader(archivo))[3]
            self.assertEqual(fila["estado"], "omitido")
            self.assertEqual(fila["consultasBusqueda"], "")
            self.assertEqual(fila["tiempoBusquedaSeg"], "")
            self.assertTrue(fila["motivo"])

    def testLectorRechazaFilasTruncadas(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as carpeta:
            ruta = Path(carpeta) / "a.csv"
            ejecutarExperimento([self.casoPequeno()], ruta)
            lineas = ruta.read_text(encoding="utf-8-sig").splitlines()
            ruta.write_text("\n".join(lineas[:-1]) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                leerResultados(ruta)

    def testLectorRechazaCasoDuplicado(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as carpeta:
            ruta = Path(carpeta) / "a.csv"
            with self.assertRaises(ValueError):
                ejecutarExperimento([self.casoPequeno(), self.casoPequeno()], ruta)

    def testResumenSeRehaceSinBuscar(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as carpeta:
            ejecutarExperimento([self.casoPequeno()], Path(carpeta) / "experimentoA.csv")
            ejecutarExperimento([self.casoPequeno(experimento="B", barrido="d")],
                                Path(carpeta) / "experimentoB.csv")
            with patch("experimentos.ejecutarAlgoritmo", side_effect=AssertionError("No debe buscar")):
                ruta = generarResumen(carpeta)
            texto = ruta.read_text(encoding="utf-8")
            self.assertEqual(ruta.suffix, ".md")
            self.assertIn("media y desviación", texto)
            self.assertIn("backtrackingConPoda", texto)

    # ------------------------------------------------------ auditoria de los csv publicados
    def resultadosPublicados(self):
        carpeta = Path(__file__).resolve().parent.parent / "resultados"
        return (leerResultados(carpeta / "experimentoA.csv")
                + leerResultados(carpeta / "experimentoB.csv"))

    def instanciaDeFila(self, fila):
        return generarInstancia(d=fila["d"], c=fila["c"], M=fila["M"], r=fila["r"],
                                k=fila["k"], pRegla=fila["pRegla"],
                                semilla=fila["semillaInstancia"])

    def testCsvPublicadosCubrenProtocolo(self):
        filas = self.resultadosPublicados()
        self.assertEqual(len(filas), 445)
        self.assertEqual(sum(f["estado"] == "ejecutado" for f in filas), 404)
        self.assertEqual(sum(f["estado"] == "omitido" for f in filas), 41)
        esperadas = {
            (c["experimento"], c["barrido"], c["d"], c["c"], c["M"], c["r"],
             c["semilla"], algoritmo)
            for c in casosExperimentoA() + casosExperimentoB()
            for algoritmo in algoritmosDisponibles
        }
        observadas = {
            (f["experimento"], f["barrido"], f["d"], f["c"], f["M"], f["r"],
             f["semillaInstancia"], f["algoritmo"])
            for f in filas
        }
        self.assertEqual(esperadas, observadas)

    def testCalidadPublicadaConConjuntosDeReglas(self):
        for fila in self.resultadosPublicados():
            if fila["estado"] == "omitido":
                continue
            instancia = self.instanciaDeFila(fila)
            configuracion = fila["configuracion"]
            self.assertEqual(len(configuracion), fila["d"])
            self.assertTrue(all(0 <= o < fila["c"] for o in configuracion))
            reglas = {regla for j, opcion in enumerate(configuracion)
                      for regla in range(fila["r"])
                      if instancia["opciones"][j][opcion] & (1 << regla)}
            aciertos = sum(all(regla in reglas for regla in range(fila["r"])
                              if requisito & (1 << regla))
                          for requisito in instancia["instancias"])
            self.assertEqual(aciertos, fila["aciertos"])

    def testOptimosPublicadosConEnumeracionIndependiente(self):
        for fila in self.resultadosPublicados():
            if fila["algoritmo"] != "fuerzaBruta":
                continue
            instancia = self.instanciaDeFila(fila)
            requisitos = Counter(instancia["instancias"])
            mejor = -1
            for configuracion in product(range(fila["c"]), repeat=fila["d"]):
                cobertura = 0
                for j, opcion in enumerate(configuracion):
                    cobertura |= instancia["opciones"][j][opcion]
                aciertos = sum(cantidad for requisito, cantidad in requisitos.items()
                               if requisito & ~cobertura == 0)
                mejor = max(mejor, aciertos)
            self.assertEqual(mejor, fila["aciertosOptimos"])

    def testReproduceBusquedaPublicadaSinCompararTiempos(self):
        for fila in self.resultadosPublicados():
            if fila["estado"] == "omitido" or fila["algoritmo"] in (
                    "fuerzaBruta", "backtrackingSinPoda"):
                continue
            resultado = ejecutarAlgoritmo(
                self.instanciaDeFila(fila), fila["algoritmo"], m0=fila["m0"] or 1,
                m=fila["m"] or 1, I=fila["I"] or 10, inicio=fila["inicio"],
                semilla=fila["semillaAlgoritmo"] if fila["semillaAlgoritmo"] is not None else 0,
            )
            for campo in camposResultado:
                if not campo.startswith("tiempo"):
                    self.assertEqual(resultado[campo], fila[campo], (fila["algoritmo"], campo))


if __name__ == "__main__":
    unittest.main()
