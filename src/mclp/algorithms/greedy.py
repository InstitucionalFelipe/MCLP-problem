"""Heurística golosa (*greedy adding*) y su versión perezosa (*lazy greedy*).

**Greedy:** en cada uno de los p pasos abre el sitio con mayor ganancia marginal, es
decir, la demanda todavía descubierta que ese sitio cubriría. Ante empates elige el
índice menor. Como la función de cobertura es monótona y submodular, la solución vale
al menos (1 - 1/e) ≈ 63,2 % del óptimo (Nemhauser, Wolsey y Fisher, 1978).

**Lazy greedy (Minoux, 1978):** misma solución, menos cálculos. Por submodularidad, la
ganancia de un sitio solo puede bajar a medida que se abren otros, así que una
ganancia calculada antes sirve como cota superior. Se mantiene un *heap* con esas
cotas y solo se recalcula la del sitio que está arriba; si tras recalcularla sigue
arriba, es el máximo verdadero. Con el mismo criterio de desempate (índice menor) la
solución es **idéntica** a la del greedy, lo que verifican las pruebas.
"""

from __future__ import annotations

import heapq

import numpy as np

from mclp.algorithms import SolverOutput
from mclp.instance import MCLPInstance


def solve_greedy(instance: MCLPInstance) -> SolverOutput:
    """Greedy estándar: recalcula todas las ganancias en cada paso."""
    cov = instance.coverage_csc
    uncovered = instance.weights.astype(float).copy()
    selected: list[int] = []
    is_selected = np.zeros(instance.n_sites, dtype=bool)
    value = 0.0
    for _ in range(instance.p):
        gains = cov.T @ uncovered
        gains[is_selected] = -1.0
        j = int(np.argmax(gains))  # argmax devuelve el primer índice ante empates
        selected.append(j)
        is_selected[j] = True
        value += gains[j]
        uncovered[cov.indices[cov.indptr[j] : cov.indptr[j + 1]]] = 0.0
    return SolverOutput(
        sites=np.array(selected, dtype=np.int64),
        claimed_objective=float(value),
        info={"order": selected},
    )


def solve_lazy_greedy(instance: MCLPInstance) -> SolverOutput:
    """Lazy greedy con *heap* de cotas superiores; misma solución que :func:`solve_greedy`."""
    cov = instance.coverage_csc
    uncovered = instance.weights.astype(float).copy()
    initial = cov.T @ uncovered
    # Entradas (-cota, sitio, iteración en que se calculó la cota).
    heap = [(-float(g), j, 0) for j, g in enumerate(initial)]
    heapq.heapify(heap)
    selected: list[int] = []
    value = 0.0
    evaluations = instance.n_sites
    for it in range(instance.p):
        while True:
            neg_bound, j, stamp = heapq.heappop(heap)
            if stamp == it:  # cota vigente en esta iteración: es el máximo verdadero
                break
            rows = cov.indices[cov.indptr[j] : cov.indptr[j + 1]]
            gain = float(uncovered[rows].sum())
            evaluations += 1
            heapq.heappush(heap, (-gain, j, it))
        selected.append(j)
        value += -neg_bound
        uncovered[cov.indices[cov.indptr[j] : cov.indptr[j + 1]]] = 0.0
    return SolverOutput(
        sites=np.array(selected, dtype=np.int64),
        claimed_objective=float(value),
        info={"order": selected, "gain_evaluations": evaluations},
    )
