"""Solución aleatoria factible: p sitios distintos elegidos al azar.

Línea base propia (no proviene de ningún paper). Sirve como piso de comparación y
para comprobar que el registro de brechas funciona con soluciones no óptimas.
"""

from __future__ import annotations

import numpy as np

from mclp.algorithms import SolverOutput
from mclp.instance import MCLPInstance


def solve_random(instance: MCLPInstance, rng: np.random.Generator) -> SolverOutput:
    """Elige p sitios distintos de manera uniforme."""
    sites = np.sort(rng.choice(instance.n_sites, size=instance.p, replace=False))
    return SolverOutput(sites=sites.astype(np.int64))
