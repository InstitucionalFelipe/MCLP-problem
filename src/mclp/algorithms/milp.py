"""Formulación MILP del MCLP resuelta con HiGHS.

Modelo (Church y ReVelle, 1974), idéntico a las ecuaciones 1–5 de ReCovNet:

    max  sum_i a_i y_i
    s.a. y_i - sum_{j in N_i} x_j <= 0     para todo i    (cobertura)
         sum_j x_j = p                                    (número de instalaciones)
         x_j en {0, 1},  y_i en [0, 1]

Las variables y_i se declaran continuas en [0, 1]: con x binaria, el óptimo siempre
puede tomar y_i en {0, 1} (y_i = 1 si y solo si algún sitio abierto cubre i), así que
el valor óptimo es el mismo y el solver trabaja con menos variables enteras. Con
``binary_y=True`` se declaran binarias, tal cual el paper.

Con límite de tiempo, HiGHS devuelve la mejor solución encontrada y una **cota
superior** (``mip_dual_bound``) que se usa como referencia cuando no hay óptimo.
"""

from __future__ import annotations

import numpy as np
from scipy import sparse

from mclp.algorithms import SolverOutput
from mclp.instance import MCLPInstance


def solve_milp(
    instance: MCLPInstance,
    time_limit: float | None = None,
    mip_rel_gap: float = 0.0,
    threads: int | None = None,
    seed: int = 0,
    binary_y: bool = False,
) -> SolverOutput:
    """Resuelve el MCLP con HiGHS.

    Args:
        time_limit: segundos máximos (``None``: sin límite).
        mip_rel_gap: brecha relativa para detenerse; 0 exige optimalidad probada.
        threads: hilos de HiGHS (``None``: valor por defecto del solver).
        seed: semilla aleatoria de HiGHS.
        binary_y: declarar y_i binarias en vez de continuas.

    Returns:
        ``SolverOutput`` con ``is_optimal`` si HiGHS probó optimalidad e ``info`` con
        ``status``, ``upper_bound``, ``mip_gap`` y ``nodes``.
    """
    import highspy

    n, m = instance.n_demand, instance.n_sites
    w = instance.weights
    cov = sparse.csr_matrix(instance.coverage, dtype=np.float64)

    # Variables: x_0..x_{m-1} seguidas de y_0..y_{n-1}.
    # Fila i (cobertura): y_i - sum_j cov[i, j] x_j <= 0 ; fila n: sum_j x_j = p.
    rows_cover = sparse.hstack([-cov, sparse.identity(n, format="csr")], format="csr")
    row_count = sparse.csr_matrix(np.concatenate([np.ones(m), np.zeros(n)])[None, :])
    a = sparse.vstack([rows_cover, row_count], format="csc")
    a.sort_indices()

    lp = highspy.HighsLp()
    lp.num_col_ = m + n
    lp.num_row_ = n + 1
    lp.sense_ = highspy.ObjSense.kMaximize
    lp.col_cost_ = np.concatenate([np.zeros(m), w])
    lp.col_lower_ = np.zeros(m + n)
    lp.col_upper_ = np.ones(m + n)
    lp.row_lower_ = np.concatenate([np.full(n, -highspy.kHighsInf), [instance.p]])
    lp.row_upper_ = np.concatenate([np.zeros(n), [instance.p]])
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = a.indptr
    lp.a_matrix_.index_ = a.indices
    lp.a_matrix_.value_ = a.data
    integer, continuous = highspy.HighsVarType.kInteger, highspy.HighsVarType.kContinuous
    lp.integrality_ = [integer] * m + [integer if binary_y else continuous] * n

    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("mip_rel_gap", float(mip_rel_gap))
    h.setOptionValue("random_seed", int(seed))
    if time_limit is not None:
        h.setOptionValue("time_limit", float(time_limit))
    if threads is not None:
        h.setOptionValue("threads", int(threads))
    h.passModel(lp)
    h.run()

    status = h.modelStatusToString(h.getModelStatus())
    info = h.getInfo()
    col_value = np.asarray(h.getSolution().col_value)
    if col_value.size == m + n:
        sites = np.flatnonzero(col_value[:m] > 0.5).astype(np.int64)
    else:  # sin solución factible dentro del límite
        sites = np.array([], dtype=np.int64)
    is_optimal = status == "Optimal"
    return SolverOutput(
        sites=sites,
        claimed_objective=float(info.objective_function_value) if sites.size else None,
        is_optimal=is_optimal,
        info={
            "status": status,
            "upper_bound": float(info.mip_dual_bound),
            "mip_gap": float(info.mip_gap),
            "nodes": int(info.mip_node_count),
        },
    )
