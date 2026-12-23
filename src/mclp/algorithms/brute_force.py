"""Óptimo exacto por enumeración completa (solo para instancias diminutas).

Recorre las C(m, p) combinaciones de p sitios y se queda con la de mayor demanda
cubierta. Su único propósito es **validar** a los demás algoritmos (por ejemplo, el
MILP de la fase 2) en instancias donde el óptimo se puede verificar a mano o por
fuerza bruta. Ante empates conserva la primera combinación en orden lexicográfico.
"""

from __future__ import annotations

from itertools import combinations
from math import comb

import numpy as np

from mclp.algorithms import SolverOutput
from mclp.instance import MCLPInstance

DEFAULT_MAX_COMBINATIONS = 2_000_000


def solve_brute_force(
    instance: MCLPInstance, max_combinations: int = DEFAULT_MAX_COMBINATIONS
) -> SolverOutput:
    """Devuelve una solución óptima enumerando todas las combinaciones.

    Raises:
        ValueError: si C(m, p) supera ``max_combinations``.
    """
    m, p = instance.n_sites, instance.p
    total = comb(m, p)
    if total > max_combinations:
        raise ValueError(
            f"C({m}, {p}) = {total} combinaciones supera el máximo de {max_combinations}"
        )
    coverage = instance.coverage
    weights = instance.weights
    best_value = -1.0
    best_sites: tuple[int, ...] = ()
    for sites in combinations(range(m), p):
        value = float(weights[coverage[:, sites].any(axis=1)].sum())
        if value > best_value:
            best_value, best_sites = value, sites
    return SolverOutput(
        sites=np.array(best_sites, dtype=np.int64),
        claimed_objective=best_value,
        is_optimal=True,
        info={"combinations": total},
    )
