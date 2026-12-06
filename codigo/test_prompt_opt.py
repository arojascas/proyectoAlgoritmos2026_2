import csv
import json
import random
import runpy
import subprocess
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from unittest.mock import patch

from prompt_opt import (
    Oraculo,
    algoritmosDisponibles,
    camposResultado,
    costoSuccessiveHalving,
    ejecutarAlgoritmo,
    ejecutarPrueba,
    generarInstancia,
    guardarResultados,
)


class PruebasPrompt(unittest.TestCase):
    def setUp(self):
        self.instancia = generarInstancia(d=4, c=2, M=40, semilla=3)

    def testGeneradorReproducible(self):
        self.assertEqual(self.instancia, generarInstancia(4, 2, 40, semilla=3))
        self.assertNotEqual(self.instancia, generarInstancia(4, 2, 40, semilla=4))

    def testNoAlteraAleatoriedadGlobal(self):
        estado = random.getstate()
        generarInstancia(3, 2, 20)
        for algoritmo in algoritmosDisponibles:
            ejecutarAlgoritmo(self.instancia, algoritmo, m=8)
        self.assertEqual(estado, random.getstate())

    def testOraculoTodoONada(self):
        instancia = {"opciones": [[1, 0], [2, 0]], "instancias": [3, 1, 0]}
        oraculo = Oraculo(instancia)
        self.assertTrue(oraculo.acierta((0, 0), 0))
        self.assertFalse(oraculo.acierta((0, 1), 0))
        self.assertTrue(oraculo.acierta((0, 1), 1))
        self.assertTrue(oraculo.acierta((1, 1), 2))
        self.assertEqual(oraculo.consultas, 4)

    def testExactosEnVariasInstancias(self):
        for c in (1, 2, 3):
            for d in (1, 2, 4):
                for semilla in range(5):
                    with self.subTest(c=c, d=d, semilla=semilla):
                        instancia = generarInstancia(d, c, 15, semilla=semilla)
                        fuerza = ejecutarAlgoritmo(instancia, "fuerzaBruta")
                        sinPoda = ejecutarAlgoritmo(instancia, "backtrackingSinPoda")
                        conPoda = ejecutarAlgoritmo(instancia, "backtrackingConPoda")
                        self.assertEqual(fuerza["configuracion"], sinPoda["configuracion"])
                        self.assertEqual(fuerza["configuracion"], conPoda["configuracion"])
                        self.assertEqual(fuerza["aciertos"], conPoda["aciertos"])
                        self.assertEqual(fuerza["consultasBusqueda"], 15 * c ** d)
                        self.assertEqual(sinPoda["consultasBusqueda"], 15 * c ** d)
                        self.assertEqual(sinPoda["nodos"], sum(c ** nivel for nivel in range(d + 1)))
                        self.assertEqual(sinPoda["cotasCalculadas"], 0)
                        self.assertLessEqual(conPoda["nodos"], sinPoda["nodos"])
                        self.assertLessEqual(conPoda["consultasBusqueda"], sinPoda["consultasBusqueda"])
                        self.assertEqual(conPoda["comprobacionesCota"], 15 * conPoda["cotasCalculadas"])

    def testPodaEnTodasLasCoberturasPequenas(self):
        # Recorre las 256 tablas de opciones posibles
        for mascaras in product(range(4), repeat=4):
            instancia = {
                "d": 2, "c": 2, "M": 4, "r": 2,
                "opciones": [list(mascaras[:2]), list(mascaras[2:])],
                "instancias": [0, 1, 2, 3],
            }
            fuerza = ejecutarAlgoritmo(instancia, "fuerzaBruta")
            poda = ejecutarAlgoritmo(instancia, "backtrackingConPoda")
            self.assertEqual(fuerza["configuracion"], poda["configuracion"])
            self.assertEqual(fuerza["precision"], poda["precision"])

    def testMismaEstructuraYCalidadMedida(self):
        for algoritmo in algoritmosDisponibles:
            with self.subTest(algoritmo=algoritmo):
                resultado = ejecutarAlgoritmo(self.instancia, algoritmo, m=8)
                self.assertEqual(tuple(resultado), camposResultado)
                self.assertEqual(resultado["consultasValidacion"], 40)
                self.assertEqual(resultado["consultasTotales"], resultado["consultasBusqueda"] + 40)
                self.assertGreaterEqual(resultado["tiempoBusquedaSeg"], 0)
                self.assertGreaterEqual(resultado["tiempoValidacionSeg"], 0)
                self.assertEqual(resultado["tiempoTotalSeg"],
                                 resultado["tiempoBusquedaSeg"] + resultado["tiempoValidacionSeg"])
                oraculo = Oraculo(self.instancia)
                aciertos = sum(oraculo.acierta(resultado["configuracion"], q) for q in range(40))
                self.assertEqual(resultado["aciertos"], aciertos)
                self.assertEqual(resultado["precision"], aciertos / 40)
                if not algoritmo.startswith("backtracking"):
                    self.assertIsNone(resultado["nodos"])
                    self.assertIsNone(resultado["podados"])

    def testSemillasRepitenBusqueda(self):
        for algoritmo in algoritmosDisponibles:
            primero = ejecutarAlgoritmo(self.instancia, algoritmo, m=8, semilla=7)
            segundo = ejecutarAlgoritmo(self.instancia, algoritmo, m=8, semilla=7)
            for campo in camposResultado:
                if not campo.startswith("tiempo"):
                    self.assertEqual(primero[campo], segundo[campo], (algoritmo, campo))

    def testHalvingPotenciasDeDos(self):
        for d in range(1, 6):
            for m0 in (1, 2, 3):
                instancia = generarInstancia(d, 2, m0 * 2 ** (d - 1))
                resultado = ejecutarAlgoritmo(instancia, "successiveHalving", m0=m0)
                self.assertEqual(resultado["consultasBusqueda"], 2 ** d * m0 * d)
                self.assertEqual(resultado["rondas"], d)

    def testHalvingConRedondeo(self):
        instancia = generarInstancia(2, 3, 20)
        resultado = ejecutarAlgoritmo(instancia, "successiveHalving", m0=2)
        # 9*2 + 5*4 + 3*8 + 2*16
        self.assertEqual(resultado["consultasBusqueda"], 94)
        self.assertEqual(costoSuccessiveHalving(9, 2),
                         {"consultas": 94, "rondas": 4, "muestraMaxima": 16})

    def testHalvingUnaConfiguracion(self):
        instancia = generarInstancia(3, 1, 1)
        resultado = ejecutarAlgoritmo(instancia, "successiveHalving", m0=100)
        self.assertEqual(resultado["configuracion"], (0, 0, 0))
        self.assertEqual(resultado["consultasBusqueda"], 0)
        self.assertEqual(resultado["rondas"], 0)

    def testCostoCoordinateSearch(self):
        for c in (1, 2, 3):
            for I in (1, 2, 20):
                instancia = generarInstancia(4, c, 30)
                resultado = ejecutarAlgoritmo(instancia, "coordinateSearch", m=7, I=I)
                self.assertEqual(resultado["consultasBusqueda"], resultado["pasadas"] * 4 * c * 7)
                self.assertLessEqual(resultado["consultasBusqueda"], I * 4 * c * 7)

    def testOptimoLocalSuboptimo(self):
        instancia = {"d": 2, "c": 2, "M": 1, "r": 2,
                     "opciones": [[0, 1], [0, 2]], "instancias": [3]}
        local = ejecutarAlgoritmo(instancia, "coordinateSearch", m=1)
        optimo = ejecutarAlgoritmo(instancia, "fuerzaBruta")
        self.assertEqual(local["configuracion"], (0, 0))
        self.assertEqual(local["precision"], 0)
        self.assertTrue(local["convergio"])
        self.assertEqual(optimo["precision"], 1)

    def testLimiteDePasadasNoEsConvergencia(self):
        instancia = {"d": 1, "c": 2, "M": 1, "r": 1,
                     "opciones": [[0, 1]], "instancias": [1]}
        resultado = ejecutarAlgoritmo(instancia, "coordinateSearch", m=1, I=1)
        self.assertEqual(resultado["configuracion"], (1,))
        self.assertFalse(resultado["convergio"])
        resultado = ejecutarAlgoritmo(instancia, "coordinateSearch", m=1, I=2)
        self.assertTrue(resultado["convergio"])

    def testConvergenciaEsOptimoDelVecindario(self):
        for semilla in range(10):
            instancia = generarInstancia(4, 3, 20, semilla=semilla)
            resultado = ejecutarAlgoritmo(instancia, "coordinateSearch", m=20, I=100)
            self.assertTrue(resultado["convergio"])
            for categoria in range(4):
                for opcion in range(3):
                    vecina = list(resultado["configuracion"])
                    vecina[categoria] = opcion
                    oraculo = Oraculo(instancia)
                    aciertos = sum(oraculo.acierta(vecina, q) for q in range(20))
                    self.assertLessEqual(aciertos, resultado["aciertos"])

    def testNoModificaInstanciaNiInicio(self):
        copia = json.dumps(self.instancia, sort_keys=True)
        inicio = [1, 0, 1, 0]
        for algoritmo in algoritmosDisponibles:
            ejecutarAlgoritmo(self.instancia, algoritmo, m=8, inicio=inicio)
        self.assertEqual(copia, json.dumps(self.instancia, sort_keys=True))
        self.assertEqual(inicio, [1, 0, 1, 0])

    def testGeneradorRechazaParametrosInvalidos(self):
        casos = [
            {"d": 0}, {"c": 0}, {"M": 0}, {"r": 0}, {"k": -1}, {"k": 25},
            {"d": 1.5}, {"d": True}, {"pRegla": -0.1}, {"pRegla": 1.1},
            {"pRegla": float("nan")}, {"pRegla": float("inf")},
            {"semilla": None}, {"pRegla": True},
        ]
        for cambios in casos:
            parametros = {"d": 4, "c": 2, "M": 40}
            parametros.update(cambios)
            with self.subTest(cambios=cambios), self.assertRaises(ValueError):
                generarInstancia(**parametros)

    def testAlgoritmosRechazanParametrosInvalidos(self):
        casos = [
            ("desconocido", {}), ("successiveHalving", {"m0": 0}),
            ("successiveHalving", {"m0": 6}), ("coordinateSearch", {"m": 41}),
            ("coordinateSearch", {"m": 0}), ("coordinateSearch", {"I": 0}),
            ("coordinateSearch", {"inicio": [0]}),
            ("coordinateSearch", {"inicio": [0, 0, 0, 2]}),
            ("coordinateSearch", {"semilla": None}),
        ]
        for algoritmo, parametros in casos:
            with self.subTest(algoritmo=algoritmo, parametros=parametros):
                with self.assertRaises(ValueError):
                    ejecutarAlgoritmo(self.instancia, algoritmo, **parametros)

    def testMascarasInvalidas(self):
        for mascara in (-1, 1 << 24, 1.5, True):
            instancia = generarInstancia(1, 1, 1)
            instancia["opciones"][0][0] = mascara
            with self.assertRaises(ValueError):
                ejecutarAlgoritmo(instancia, "fuerzaBruta")

    def testEstructuraDeInstanciaInvalida(self):
        casos = [
            {"d": 3}, {"c": 3}, {"M": 39}, {"opciones": []},
            {"instancias": [0]}, {"instancias": [-1] * 40},
        ]
        for cambios in casos:
            instancia = self.instancia.copy()
            instancia.update(cambios)
            with self.subTest(cambios=cambios), self.assertRaises(ValueError):
                ejecutarAlgoritmo(instancia, "fuerzaBruta")
        instancia = self.instancia.copy()
        del instancia["r"]
        with self.assertRaises(ValueError):
            ejecutarAlgoritmo(instancia, "fuerzaBruta")

    def testMuestraInvalidaFallaAntesDeConsultar(self):
        with patch.object(Oraculo, "acierta") as consulta:
            with self.assertRaises(ValueError):
                ejecutarAlgoritmo(self.instancia, "successiveHalving", m0=6)
            consulta.assert_not_called()

    def testExtremosDelModelo(self):
        for pRegla, k, precision in ((0, 4, 0), (1, 4, 1), (0, 0, 1)):
            instancia = generarInstancia(3, 2, 20, pRegla=pRegla, k=k)
            for algoritmo in algoritmosDisponibles:
                resultado = ejecutarAlgoritmo(instancia, algoritmo, m=5)
                self.assertEqual(resultado["precision"], precision)

    def testCsvYReemplazoDeResultados(self):
        resultados = ejecutarPrueba(semillas=(0, 1))
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as carpeta:
            ruta = Path(carpeta) / "datos" / "prueba.csv"
            guardarResultados(resultados, ruta)
            with ruta.open(encoding="utf-8-sig", newline="") as archivo:
                lector = csv.DictReader(archivo)
                filas = list(lector)
                self.assertEqual(tuple(lector.fieldnames), camposResultado)
            self.assertEqual(len(filas), 10)
            self.assertEqual(json.loads(filas[0]["configuracion"]),
                             list(resultados[0]["configuracion"]))
            self.assertEqual(filas[0]["nodos"], "")
            guardarResultados(resultados[:1], ruta)
            with ruta.open(encoding="utf-8-sig", newline="") as archivo:
                self.assertEqual(len(list(csv.DictReader(archivo))), 1)

    def testPruebaRechazaListasVacias(self):
        with self.assertRaises(ValueError):
            ejecutarPrueba(semillas=())
        with self.assertRaises(ValueError):
            ejecutarPrueba(algoritmos=())

    def testEjecucionDesdeConsola(self):
        programa = Path(__file__).resolve().parent / "prompt_opt.py"
        with tempfile.TemporaryDirectory(dir=programa.parent) as carpeta:
            copia = Path(carpeta) / "prompt_opt.py"
            copia.write_bytes(programa.read_bytes())
            ruta = Path(carpeta) / "resultados" / "pruebaSimplificada.csv"
            comando = [sys.executable, "-B", "-X", "utf8", str(copia)]
            proceso = subprocess.run(comando, capture_output=True, text=True, encoding="utf-8", cwd=carpeta)
            self.assertEqual(proceso.returncode, 0, proceso.stderr)
            with ruta.open(encoding="utf-8-sig", newline="") as archivo:
                filas = list(csv.DictReader(archivo))
            self.assertEqual(len(filas), 15)
            self.assertEqual({fila["algoritmo"] for fila in filas}, set(algoritmosDisponibles))
            self.assertEqual({fila["semillaInstancia"] for fila in filas}, {"0", "1", "2"})
            self.assertIn("15 resultados guardados", proceso.stdout)

    def testCoincideConCodigoOriginal(self):
        rutaOriginal = Path(__file__).resolve().parent / "referencia" / "Untitled-1.py"
        if not rutaOriginal.exists():
            rutaOriginal = Path(__file__).resolve().parent.parent / "Untitled-1.py"
        original = runpy.run_path(str(rutaOriginal))
        for semilla in range(3):
            instanciaOriginal = original["generar_instancia"](4, 2, 40, seed=semilla)
            instancia = generarInstancia(4, 2, 40, semilla=semilla)
            self.assertEqual(instancia["opciones"], instanciaOriginal["opciones"])
            self.assertEqual(instancia["instancias"], instanciaOriginal["instancias"])
            referencias = {
                "fuerzaBruta": original["fuerza_bruta"](instanciaOriginal),
                "backtrackingSinPoda": original["backtracking"](instanciaOriginal, poda=False),
                "backtrackingConPoda": original["backtracking"](instanciaOriginal),
                "successiveHalving": original["successive_halving"](instanciaOriginal, seed=7),
                "coordinateSearch": original["coordinate_search"](instanciaOriginal, m=8, seed=7),
            }
            for algoritmo, referencia in referencias.items():
                resultado = ejecutarAlgoritmo(instancia, algoritmo, m=8, semilla=7)
                self.assertEqual(resultado["configuracion"], referencia["config"])
                self.assertEqual(resultado["precision"], referencia["precision"])
                self.assertEqual(resultado["consultasBusqueda"], referencia["consultas"])
                if algoritmo.startswith("backtracking"):
                    self.assertEqual(resultado["nodos"], referencia["nodos"])
                    self.assertEqual(resultado["podados"], referencia["podados"])


if __name__ == "__main__":
    unittest.main()
