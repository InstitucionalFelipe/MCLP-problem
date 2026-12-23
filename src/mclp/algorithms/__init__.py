"""Algoritmos de solución del MCLP.

Contrato común: cada algoritmo recibe una :class:`mclp.instance.MCLPInstance` y
devuelve un :class:`SolverOutput` con los sitios abiertos. El valor objetivo que el
algoritmo declare es solo informativo: los experimentos recalculan objetivo y
factibilidad con :func:`mclp.evaluation.evaluate`.

Disponibles en la fase 1 (herramientas de validación, no métodos de investigación):

- :func:`brute_force.solve_brute_force`: óptimo exacto por enumeración, para instancias diminutas.
- :func:`random_baseline.solve_random`: solución factible aleatoria, como piso de comparación.

En la fase 2 se agregan MILP (HiGHS), Greedy, Lazy Greedy, búsqueda local y genético.
"""

from dataclasses import dataclass, field

import numpy as np


@dataclass
class SolverOutput:
    """Salida de un algoritmo."""

    sites: np.ndarray
    claimed_objective: float | None = None
    is_optimal: bool = False
    info: dict = field(default_factory=dict)


__all__ = ["SolverOutput"]
