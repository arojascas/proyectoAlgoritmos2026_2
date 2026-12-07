import csv
import random
import tempfile
import unittest
from collections import Counter
from itertools import product
from pathlib import Path

from experimentoC import (
    casosC, diagnosticarVecindario, ejecutarC, ejecutarCasoC, leerC, validarCasoC,
)
from prompt_opt import camposResultado, ejecutarAlgoritmo, generarInstancia


class PruebasC(unittest.TestCase):
    def caso(self, barrido="presupuestoSH", **cambios):
        caso = casosC((100,), (200,))[0]
        caso.update(barrido=barrido, d=2, c=2, r=8, k=2)
        caso.update(cambios)
        return caso

    def testProtocoloCompleto(self):
        casos = casosC()
        self.assertEqual(len(casos), 130)
        self.assertEqual(sum(c["barrido"] == "presupuestoSH" for c in casos), 100)
        self.assertEqual(sum(c["barrido"] == "localesCS" for c in casos), 30)
        self.assertEqual({c["d"] for c in casos if c["barrido"] == "presupuestoSH"},
                         {6, 7, 8, 9, 10})
        self.assertEqual({c["M"] for c in casos}, {600})

    def testCostosSH(self):
        filas = ejecutarCasoC(self.caso())
        for fila in filas:
            if fila["algoritmo"] == "successiveHalving":
                self.assertEqual(fila["consultasBusqueda"], 4 * fila["m0"] * 2)
                self.assertEqual(fila["muestraMaximaSH"], fila["m0"] * 2)
                self.assertLessEqual(fila["aciertos"], fila["aciertosOptimos"])

    def testOmisionesSinCostosInventados(self):
        filas = ejecutarCasoC(self.caso(d=4, M=3))
        for fila in filas:
            if fila["algoritmo"] == "successiveHalving":
                self.assertEqual(fila["estado"], "omitido")
                self.assertIsNone(fila["precision"])
                self.assertIsNone(fila["consultasBusqueda"])
                self.assertIsNone(fila["tiempoBusquedaSeg"])
                self.assertTrue(fila["motivo"])

    def testBusquedaPareadaCS(self):
        filas = ejecutarCasoC(self.caso("localesCS", semilla=200))
        cs = [f for f in filas if f["algoritmo"] == "coordinateSearch"]
        self.assertEqual(cs[0]["inicio"], cs[1]["inicio"])
        self.assertEqual(cs[0]["semillaInicio"], 10200)
        for fila in cs:
            esperado = 3 * (600 + (fila["m"] if fila["m"] != 600 else 0))
            self.assertEqual(fila["consultasDiagnostico"], esperado)
            self.assertEqual(fila["consultasTotales"], fila["consultasBusqueda"] + 600)
            if fila["m"] == 600:
                self.assertEqual(fila["optimoLocalCompleto"], fila["optimoLocalMuestra"])

    def testDiagnosticaTrampaLocalSinConsultarDuranteBusqueda(self):
        instancia = {"d": 2, "c": 2, "M": 1, "r": 2,
                     "opciones": [[0, 1], [0, 2]], "instancias": [3]}
        fila = ejecutarAlgoritmo(instancia, "coordinateSearch", m=1)
        antes = fila.copy()
        diagnostico = diagnosticarVecindario(instancia, fila)
        self.assertEqual(fila, antes)
        self.assertTrue(diagnostico["optimoLocalCompleto"])
        self.assertEqual(diagnostico["mejorVecinoCompleto"], 0)
        self.assertEqual(diagnostico["consultasDiagnostico"], 3)

    def testDetectaVecinoMejorEnQPeroNoEnLaMuestra(self):
        instancia = {"d": 1, "c": 2, "M": 10, "r": 1,
                     "opciones": [[0, 1]], "instancias": [1] * 10}
        q = random.Random(0).sample(range(10), 1)[0]
        instancia["instancias"][q] = 0
        fila = ejecutarAlgoritmo(instancia, "coordinateSearch", m=1)
        diagnostico = diagnosticarVecindario(instancia, fila)
        self.assertTrue(diagnostico["optimoLocalMuestra"])
        self.assertFalse(diagnostico["optimoLocalCompleto"])
        self.assertEqual(diagnostico["mejorVecinoCompleto"], 10)
        self.assertEqual(diagnostico["consultasDiagnostico"], 22)

    def testNoCambiaRandomGlobal(self):
        estado = random.getstate()
        ejecutarCasoC(self.caso("localesCS"))
        self.assertEqual(random.getstate(), estado)

    def testOptimoCero(self):
        for fila in ejecutarCasoC(self.caso(pRegla=0)):
            self.assertIsNone(fila["razonOptimo"])
            self.assertEqual(fila["brechaOptimo"], 0)
            self.assertTrue(fila["encontroOptimo"])

    def testValidadorRechazaDiagnosticoAlterado(self):
        filas = ejecutarCasoC(self.caso("localesCS"))
        filas[0]["consultasDiagnostico"] += 1
        with self.assertRaises(ValueError):
            validarCasoC(filas)

    def testCsvConservaResultados(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as carpeta:
            ruta = Path(carpeta) / "c.csv"
            filas = ejecutarC([self.caso(), self.caso("localesCS", semilla=200)], ruta)
            self.assertEqual(len(filas), 7)
            self.assertEqual(filas, leerC(ruta))
            with ruta.open(encoding="utf-8-sig", newline="") as archivo:
                raw = list(csv.DictReader(archivo))
            self.assertEqual(len(raw), 7)

    # ------------------------------------------------------ datos publicados
    def publicadas(self):
        return leerC(Path(__file__).resolve().parent.parent / "resultados" / "experimentoC.csv")

    def instanciaDeFila(self, fila):
        return generarInstancia(d=fila["d"], c=fila["c"], M=fila["M"], r=fila["r"],
                                k=fila["k"], pRegla=fila["pRegla"],
                                semilla=fila["semillaInstancia"])

    def testCoberturaDeLosCincoTamanosYPresupuestos(self):
        filas = self.publicadas()
        self.assertEqual(len(filas), 490)
        self.assertEqual(sum(f["estado"] == "ejecutado" for f in filas), 430)
        self.assertEqual(sum(f["estado"] == "omitido" for f in filas), 60)
        previstas = set()
        for caso in casosC():
            variantes = ("referencia", "m0=1", "m0=2", "m0=4") if caso["barrido"] == "presupuestoSH" else (
                "referencia", "m=50", "m=600")
            for variante in variantes:
                previstas.add((caso["barrido"], caso["d"], caso["c"], caso["semilla"], variante))
        observadas = {(f["barrido"], f["d"], f["c"], f["semillaInstancia"], f["variante"]) for f in filas}
        self.assertEqual(previstas, observadas)
        for d in range(6, 11):
            grupo = [f for f in filas if f["d"] == d and f["variante"] == "m0=1"]
            self.assertEqual(len(grupo), 20)
            self.assertTrue(all(f["estado"] == "ejecutado" for f in grupo))

    def testOptimosCConEnumeracionIndependiente(self):
        for fila in self.publicadas():
            if fila["variante"] != "referencia":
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

    def testReproduceHeuristicosYDiagnosticosPublicados(self):
        for fila in self.publicadas():
            if fila["estado"] == "omitido" or fila["variante"] == "referencia":
                continue
            instancia = self.instanciaDeFila(fila)
            resultado = ejecutarAlgoritmo(
                instancia, fila["algoritmo"], m0=fila["m0"] or 1, m=fila["m"] or 1,
                I=fila["I"] or 20, inicio=fila["inicio"], semilla=fila["semillaAlgoritmo"],
            )
            for campo in camposResultado:
                if not campo.startswith("tiempo"):
                    self.assertEqual(resultado[campo], fila[campo])
            if fila["algoritmo"] == "coordinateSearch":
                diagnostico = diagnosticarVecindario(instancia, resultado)
                for campo in diagnostico:
                    if campo != "tiempoDiagnosticoSeg":
                        self.assertEqual(diagnostico[campo], fila[campo])


if __name__ == "__main__":
    unittest.main()
