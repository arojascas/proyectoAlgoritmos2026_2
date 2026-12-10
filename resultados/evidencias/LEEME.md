# Evidencias de la corrida del oráculo

Capturas de la corrida real en Colab con `Qwen/Qwen3-1.7B` en una T4.
El cuaderno no se incluye en el repositorio. Los datos completos están en
[../corridaOraculo.md](../corridaOraculo.md).

- [Evidencia1.png](Evidencia1.png): salida final de la celda 4 y curva de mejor
  precisión. 92 evaluaciones, 9 200 consultas, 18.0 %.
- [Evidencia2.png](Evidencia2.png): primeras trazas de fallo del mejor prompt.
- [Evidencia3.png](Evidencia3.png): validación con `n=30` (26.7 %) y
  restricciones que más fallaron.
- [Evidencia4.png](Evidencia4.png): validación completa con `n=None`,
  87 instancias, 24.1 %.
