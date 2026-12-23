"""Representación de una instancia del MCLP.

Formulación (Church y ReVelle, 1974), con índices desde 0:

    max  sum_i a_i * y_i
    s.a. sum_{j in N_i} x_j >= y_i     para todo i      (cobertura)
         sum_j x_j = p                                  (número de instalaciones)
         x_j, y_i en {0, 1}

donde ``N_i = {j : d_ij <= S}``. Una instancia guarda exactamente los datos que
necesita la formulación:

- ``weights``  -> a_i, la demanda de cada punto i.
- ``coverage`` -> matriz booleana C de n x m con C[i, j] = True si j pertenece a N_i.
- ``p``        -> número de instalaciones a abrir.

Las coordenadas y el radio son opcionales: sirven para generar la matriz de
cobertura y para graficar, pero la evaluación solo usa ``weights``, ``coverage`` y ``p``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True, eq=False)
class MCLPInstance:
    """Instancia del MCLP.

    Atributos:
        weights: arreglo (n,) con la demanda a_i >= 0 de cada punto.
        coverage: arreglo booleano (n, m); ``coverage[i, j]`` indica si el sitio j cubre al punto i.
        p: número de instalaciones a abrir (1 <= p <= m).
        name: identificador de la instancia.
        demand_xy: coordenadas (n, 2) de los puntos de demanda, si existen.
        site_xy: coordenadas (m, 2) de los sitios candidatos, si existen.
        radius: radio de cobertura S usado para construir ``coverage``, si existe.
    """

    weights: np.ndarray
    coverage: np.ndarray
    p: int
    name: str = "instance"
    demand_xy: np.ndarray | None = None
    site_xy: np.ndarray | None = None
    radius: float | None = None

    def __post_init__(self) -> None:
        weights = np.asarray(self.weights, dtype=float)
        coverage = np.asarray(self.coverage)
        if weights.ndim != 1:
            raise ValueError("weights debe ser un arreglo de una dimensión (n,)")
        if not np.all(np.isfinite(weights)) or np.any(weights < 0):
            raise ValueError("weights debe contener valores finitos y no negativos")
        if coverage.ndim != 2 or coverage.shape[0] != weights.shape[0]:
            raise ValueError("coverage debe tener forma (n, m), con n = len(weights)")
        if coverage.dtype != bool:
            raise ValueError("coverage debe ser booleana")
        m = coverage.shape[1]
        if not isinstance(self.p, (int, np.integer)) or not 1 <= int(self.p) <= m:
            raise ValueError(f"p debe ser un entero entre 1 y m={m}; se recibió {self.p!r}")
        if self.demand_xy is not None and np.shape(self.demand_xy) != (weights.shape[0], 2):
            raise ValueError("demand_xy debe tener forma (n, 2)")
        if self.site_xy is not None and np.shape(self.site_xy) != (m, 2):
            raise ValueError("site_xy debe tener forma (m, 2)")
        # Se guardan copias de solo lectura para que nadie modifique la instancia por accidente.
        weights = weights.copy()
        coverage = coverage.copy()
        weights.flags.writeable = False
        coverage.flags.writeable = False
        object.__setattr__(self, "weights", weights)
        object.__setattr__(self, "coverage", coverage)
        object.__setattr__(self, "p", int(self.p))

    @property
    def n_demand(self) -> int:
        """Número de puntos de demanda (n)."""
        return int(self.weights.shape[0])

    @property
    def n_sites(self) -> int:
        """Número de sitios candidatos (m)."""
        return int(self.coverage.shape[1])

    @property
    def total_demand(self) -> float:
        """Suma de toda la demanda; cota superior trivial del objetivo."""
        return float(self.weights.sum())

    @classmethod
    def from_coordinates(
        cls,
        demand_xy: np.ndarray,
        site_xy: np.ndarray,
        weights: np.ndarray,
        radius: float,
        p: int,
        name: str = "instance",
    ) -> MCLPInstance:
        """Construye la instancia calculando la cobertura con distancia euclidiana.

        El sitio j cubre al punto i si ``||demand_xy[i] - site_xy[j]|| <= radius``
        (desigualdad no estricta, como en la definición de N_i).
        """
        demand_xy = np.asarray(demand_xy, dtype=float)
        site_xy = np.asarray(site_xy, dtype=float)
        if radius < 0:
            raise ValueError("radius debe ser no negativo")
        coverage = coverage_from_coordinates(demand_xy, site_xy, radius)
        return cls(
            weights=np.asarray(weights, dtype=float),
            coverage=coverage,
            p=p,
            name=name,
            demand_xy=demand_xy,
            site_xy=site_xy,
            radius=float(radius),
        )

    def save(self, path: str | Path) -> Path:
        """Guarda la instancia en formato ``.npz`` comprimido."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        arrays: dict[str, np.ndarray] = {
            "weights": self.weights,
            "coverage": self.coverage,
            "p": np.array(self.p),
            "name": np.array(self.name),
        }
        if self.demand_xy is not None:
            arrays["demand_xy"] = np.asarray(self.demand_xy)
        if self.site_xy is not None:
            arrays["site_xy"] = np.asarray(self.site_xy)
        if self.radius is not None:
            arrays["radius"] = np.array(self.radius)
        np.savez_compressed(path, **arrays)
        return path if path.suffix == ".npz" else path.with_suffix(path.suffix + ".npz")

    @classmethod
    def load(cls, path: str | Path) -> MCLPInstance:
        """Carga una instancia guardada con :meth:`save`."""
        with np.load(Path(path), allow_pickle=False) as data:
            return cls(
                weights=data["weights"],
                coverage=data["coverage"],
                p=int(data["p"]),
                name=str(data["name"]),
                demand_xy=data["demand_xy"] if "demand_xy" in data else None,
                site_xy=data["site_xy"] if "site_xy" in data else None,
                radius=float(data["radius"]) if "radius" in data else None,
            )


def coverage_from_coordinates(
    demand_xy: np.ndarray, site_xy: np.ndarray, radius: float
) -> np.ndarray:
    """Matriz booleana (n, m) con ``True`` si la distancia euclidiana es <= radius.

    Compara distancias al cuadrado para evitar la raíz. Usa memoria O(n * m): adecuado
    para instancias de hasta decenas de miles de pares; para el benchmark grande se
    implementará una versión dispersa en la fase 2.
    """
    diff = demand_xy[:, None, :] - site_xy[None, :, :]
    dist2 = np.einsum("nmk,nmk->nm", diff, diff)
    return dist2 <= radius * radius
