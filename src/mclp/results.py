"""Registro de resultados por instancia.

Cada fila identifica, como mínimo: algoritmo, instancia, semilla, valor objetivo
(recalculado por :func:`mclp.evaluation.evaluate`), factibilidad, tiempo, referencia
(óptimo o cota) y brecha respecto de la referencia. Además guarda el hash de la
configuración y el commit de git para rastrear cada fila hasta su origen.
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass, fields
from pathlib import Path

REFERENCE_TYPES = ("optimal", "best_known", "upper_bound", "none")


@dataclass
class ResultRecord:
    """Una fila de resultados: un algoritmo aplicado a una instancia."""

    run_id: str
    algorithm: str
    instance: str
    split: str
    seed: int
    n_demand: int
    n_sites: int
    p: int
    radius: float | None
    objective: float
    feasible: bool
    time_s: float
    reference: float | None
    reference_type: str
    gap_pct: float | None
    solution: str
    config_hash: str
    git_commit: str
    status: str = ""
    upper_bound: float | None = None
    reference_source: str = ""

    def __post_init__(self) -> None:
        if self.reference_type not in REFERENCE_TYPES:
            raise ValueError(f"reference_type debe ser uno de {REFERENCE_TYPES}")


RESULT_COLUMNS: list[str] = [f.name for f in fields(ResultRecord)]


def gap_pct(value: float, reference: float | None) -> float | None:
    """Brecha porcentual de un problema de maximización: 100 * (ref - valor) / ref.

    Devuelve ``None`` si no hay referencia o si la referencia es 0 (brecha indefinida).
    Una brecha negativa indica que el valor supera a la referencia (posible solo si la
    referencia no es el óptimo).
    """
    if reference is None or reference == 0:
        return None
    return 100.0 * (reference - value) / reference


def format_solution(indices) -> str:
    """Representa la solución como índices ordenados separados por espacios."""
    return " ".join(str(int(j)) for j in sorted(indices))


def write_results_csv(records: list[ResultRecord], path: str | Path) -> Path:
    """Escribe los resultados en CSV con las columnas de :data:`RESULT_COLUMNS`."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=RESULT_COLUMNS)
        writer.writeheader()
        for record in records:
            writer.writerow(asdict(record))
    return path
