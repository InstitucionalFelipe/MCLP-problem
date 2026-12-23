"""Función objetivo y verificación de restricciones del MCLP.

Principio de diseño: **ningún resultado se registra con el valor que declara el
algoritmo**. Toda solución se vuelve a evaluar aquí, de forma independiente, a partir
de la lista de sitios abiertos.

Una solución es la lista de índices (desde 0) de los sitios abiertos, es decir, el
conjunto {j : x_j = 1}.

Relación con la formulación:

- Dado x, la mejor elección de y es y_i = 1 si y solo si algún sitio abierto cubre a i.
  Esa elección satisface la restricción de cobertura (sum_{j in N_i} x_j >= y_i) por
  construcción, así que el objetivo de x es  sum_i a_i * [i está cubierto].
- La restricción sum_j x_j = p se verifica exigiendo exactamente p índices distintos.
- La restricción x_j en {0, 1} se verifica exigiendo índices enteros dentro de [0, m)
  y sin repeticiones (abrir dos veces el mismo sitio no tiene sentido).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np

from mclp.instance import MCLPInstance


@dataclass(frozen=True)
class FeasibilityReport:
    """Resultado de verificar las restricciones de una solución."""

    feasible: bool
    violations: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class EvaluationResult:
    """Evaluación independiente de una solución."""

    objective: float
    feasible: bool
    violations: list[str]
    n_covered: int
    covered_fraction: float


def _as_index_array(solution: Sequence[int] | np.ndarray) -> np.ndarray:
    arr = np.asarray(solution)
    if arr.ndim != 1:
        raise ValueError("la solución debe ser una lista unidimensional de índices de sitios")
    return arr


def check_feasibility(
    instance: MCLPInstance, solution: Sequence[int] | np.ndarray
) -> FeasibilityReport:
    """Verifica que la solución cumpla las restricciones del MCLP.

    Revisa, en orden:

    1. Que los índices sean enteros (x_j binaria).
    2. Que estén dentro de [0, m).
    3. Que no se repitan.
    4. Que haya exactamente p sitios abiertos (sum_j x_j = p).
    """
    arr = _as_index_array(solution)
    violations: list[str] = []

    if arr.size and not np.issubdtype(arr.dtype, np.integer):
        if np.issubdtype(arr.dtype, np.floating) and np.all(np.mod(arr, 1) == 0):
            arr = arr.astype(np.int64)
        else:
            violations.append("los índices de sitios deben ser enteros")
            return FeasibilityReport(False, violations)

    out_of_range = arr[(arr < 0) | (arr >= instance.n_sites)]
    if out_of_range.size:
        violations.append(
            f"índices fuera de rango [0, {instance.n_sites}): {sorted(set(out_of_range.tolist()))}"
        )

    unique, counts = np.unique(arr, return_counts=True)
    repeated = unique[counts > 1]
    if repeated.size:
        violations.append(f"sitios repetidos: {repeated.tolist()}")

    if unique.size != instance.p:
        violations.append(
            f"se abrieron {unique.size} sitios distintos y se requieren exactamente p={instance.p}"
        )

    return FeasibilityReport(not violations, violations)


def covered_mask(instance: MCLPInstance, solution: Sequence[int] | np.ndarray) -> np.ndarray:
    """Arreglo booleano (n,) con ``True`` para los puntos cubiertos por algún sitio abierto.

    Los índices fuera de rango se ignoran (la factibilidad se informa aparte).
    """
    arr = _as_index_array(solution).astype(np.int64, copy=False)
    valid = np.unique(arr[(arr >= 0) & (arr < instance.n_sites)])
    if valid.size == 0:
        return np.zeros(instance.n_demand, dtype=bool)
    return instance.coverage[:, valid].any(axis=1)


def objective(instance: MCLPInstance, solution: Sequence[int] | np.ndarray) -> float:
    """Demanda cubierta: sum_i a_i * [i está cubierto por algún sitio de la solución]."""
    return float(instance.weights[covered_mask(instance, solution)].sum())


def evaluate(instance: MCLPInstance, solution: Sequence[int] | np.ndarray) -> EvaluationResult:
    """Evalúa una solución: objetivo, factibilidad y cobertura."""
    report = check_feasibility(instance, solution)
    mask = covered_mask(instance, solution)
    value = float(instance.weights[mask].sum())
    total = instance.total_demand
    return EvaluationResult(
        objective=value,
        feasible=report.feasible,
        violations=report.violations,
        n_covered=int(mask.sum()),
        covered_fraction=value / total if total > 0 else 0.0,
    )


def indices_from_binary(x: Sequence[int] | np.ndarray) -> np.ndarray:
    """Convierte un vector binario x (m,) en la lista de sitios abiertos."""
    x = np.asarray(x)
    return np.flatnonzero(np.round(x) == 1)
