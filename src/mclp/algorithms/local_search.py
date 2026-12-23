"""Búsqueda local por intercambio (*vertex substitution*, al estilo Teitz y Bart, 1968).

Parte de una solución (por defecto, la del greedy) y repite: evaluar todos los
intercambios "cerrar j ∈ S, abrir k ∉ S" y aplicar el de **mayor mejora**
(*best improvement*). Se detiene cuando ningún intercambio mejora (óptimo local),
al alcanzar ``max_iterations`` o al superar ``time_limit``.

Evaluación eficiente de todos los intercambios. Sea c_i el número de sitios abiertos
que cubren al punto i. Entonces, al cerrar j y abrir k:

- se pierde ``loss_j = sum_i a_i [c_i = 1 y j cubre i]`` (puntos que solo cubría j);
- se gana ``gain0_k = sum_i a_i [c_i = 0 y k cubre i]`` (puntos descubiertos);
- se recupera ``rescue_{jk} = sum_i a_i [c_i = 1 y j cubre i y k cubre i]``.

delta(j, k) = gain0_k + rescue_{jk} - loss_j. Para cada j ∈ S, el vector rescue_{j·}
sobre todos los k es un solo producto matriz-vector disperso, así que una iteración
completa cuesta p productos.
"""

from __future__ import annotations

import time

import numpy as np

from mclp.algorithms import SolverOutput
from mclp.algorithms.greedy import solve_greedy
from mclp.instance import MCLPInstance

IMPROVEMENT_TOL = 1e-9


def solve_swap_local_search(
    instance: MCLPInstance,
    initial_sites: np.ndarray | None = None,
    max_iterations: int = 10_000,
    time_limit: float | None = None,
) -> SolverOutput:
    """Búsqueda local *best improvement* sobre intercambios de un sitio."""
    start_time = time.perf_counter()
    cov = instance.coverage_csc
    w = instance.weights.astype(float)
    if initial_sites is None:
        initial_sites = solve_greedy(instance).sites
    sites = [int(j) for j in initial_sites]
    if len(set(sites)) != instance.p:
        raise ValueError("la solución inicial debe tener exactamente p sitios distintos")
    in_solution = np.zeros(instance.n_sites, dtype=bool)
    in_solution[sites] = True
    count = np.asarray(cov[:, sites].sum(axis=1)).ravel()

    def rows_of(j: int) -> np.ndarray:
        return cov.indices[cov.indptr[j] : cov.indptr[j + 1]]

    iterations = 0
    stop_reason = "local_optimum"
    while iterations < max_iterations:
        if time_limit is not None and time.perf_counter() - start_time > time_limit:
            stop_reason = "time_limit"
            break
        gain0 = cov.T @ (w * (count == 0))
        gain0[in_solution] = -np.inf
        only_once = w * (count == 1)
        best = (IMPROVEMENT_TOL, -1, -1)  # (mejora, posición en sites, sitio k)
        for pos, j in enumerate(sites):
            exclusive = np.zeros_like(w)
            rj = rows_of(j)
            exclusive[rj] = only_once[rj]
            loss = exclusive.sum()
            delta = gain0 + cov.T @ exclusive - loss
            k = int(np.argmax(delta))
            if delta[k] > best[0]:
                best = (float(delta[k]), pos, k)
        if best[1] < 0:
            break
        _, pos, k = best
        j = sites[pos]
        count[rows_of(j)] -= 1
        count[rows_of(k)] += 1
        in_solution[j], in_solution[k] = False, True
        sites[pos] = k
        iterations += 1
    else:
        stop_reason = "max_iterations"

    value = float(w[count > 0].sum())
    return SolverOutput(
        sites=np.array(sorted(sites), dtype=np.int64),
        claimed_objective=value,
        info={"iterations": iterations, "stop_reason": stop_reason},
    )
