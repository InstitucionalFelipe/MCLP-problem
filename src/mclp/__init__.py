"""Paquete base para investigar el Problema de Localización de Máxima Cobertura (MCLP).

Módulos principales:

- :mod:`mclp.instance`: representación de una instancia (pesos, matriz de cobertura, p).
- :mod:`mclp.evaluation`: función objetivo y verificación de restricciones.
- :mod:`mclp.generators`: instancias sintéticas reproducibles por semilla.
- :mod:`mclp.results`: registro de resultados por instancia y cálculo de brechas.
- :mod:`mclp.algorithms`: algoritmos de solución.
"""

from mclp.evaluation import EvaluationResult, check_feasibility, evaluate, objective
from mclp.instance import MCLPInstance

__all__ = [
    "EvaluationResult",
    "MCLPInstance",
    "check_feasibility",
    "evaluate",
    "objective",
]

__version__ = "0.1.0"
