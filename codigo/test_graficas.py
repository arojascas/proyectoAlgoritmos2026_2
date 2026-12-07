import hashlib
import unittest
from pathlib import Path

from PIL import Image

from graficas import consultasTeoria, nombresFiguras, serie, trabajoTemporal


class PruebasGraficas(unittest.TestCase):
    def testOmisionesNoSonCeros(self):
        filas = [{"estado": "ejecutado", "d": 2, "v": 2},
                 {"estado": "ejecutado", "d": 2, "v": 4},
                 {"estado": "omitido", "d": 3, "v": None}]
        x, y = serie(filas, "d", lambda f: f["v"])
        self.assertEqual(x, [2])
        self.assertEqual(y, [3])

    def testIdentidadesDeConsultas(self):
        base = {"d": 6, "c": 2, "K": 64, "M": 600, "m0": 1, "m": 50, "pasadas": 3}
        esperadas = {"fuerzaBruta": 38400, "backtrackingSinPoda": 38400,
                     "backtrackingConPoda": None, "successiveHalving": 384,
                     "coordinateSearch": 1800}
        for algoritmo, esperado in esperadas.items():
            fila = dict(base, algoritmo=algoritmo)
            self.assertEqual(consultasTeoria(fila), esperado)
            if esperado is None:
                self.assertIsNone(trabajoTemporal(fila))
            else:
                self.assertGreater(trabajoTemporal(fila), 0)

    def testFigurasPublicadasAbrenYTienenResolucion(self):
        carpeta = Path(__file__).resolve().parent.parent / "resultados" / "figuras"
        for nombre in nombresFiguras:
            with Image.open(carpeta / f"{nombre}.png") as imagen:
                imagen.verify()
            with Image.open(carpeta / f"{nombre}.png") as imagen:
                self.assertGreater(imagen.width, 1500)
                self.assertGreater(imagen.height, 1000)
                self.assertAlmostEqual(imagen.info["dpi"][0], 300, places=1)
            contenido = (carpeta / f"{nombre}.pdf").read_bytes()
            self.assertTrue(contenido.startswith(b"%PDF-"))
            self.assertTrue(contenido.rstrip().endswith(b"%%EOF"))

    def testHuellasDeLosDatosGraficados(self):
        carpeta = Path(__file__).resolve().parent.parent / "resultados"
        texto = (carpeta / "figuras" / "LEEME.md").read_text(encoding="utf-8")
        for nombre in ("experimentoA.csv", "experimentoB.csv", "experimentoC.csv"):
            self.assertIn(hashlib.sha256((carpeta / nombre).read_bytes()).hexdigest(), texto)


if __name__ == "__main__":
    unittest.main()
