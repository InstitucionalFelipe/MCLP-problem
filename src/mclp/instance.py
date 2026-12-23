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
from functools import cached_property
from pathlib import Path

import numpy as np
from scipy import sparse

EARTH_RADIUS_M = 6_378_100.0
"""Radio terrestre (m) que usa el benchmark de Wang y Zhou para las instancias de Máximo."""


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

    @cached_property
    def coverage_csc(self) -> sparse.csc_matrix:
        """Cobertura como matriz dispersa (n, m) de 0/1 en float, por columnas (sitios).

        Los algoritmos la usan para calcular ganancias con productos matriz-vector sin
        recorrer la matriz densa. Se calcula una sola vez por instancia.
        """
        return sparse.csc_matrix(self.coverage, dtype=np.float64)

    @classmethod
    def from_coordinates(
        cls,
        demand_xy: np.ndarray,
        site_xy: np.ndarray,
        weights: np.ndarray,
        radius: float,
        p: int,
        name: str = "instance",
        metric: str = "euclidean",
    ) -> MCLPInstance:
        """Construye la instancia calculando la cobertura a partir de coordenadas.

        El sitio j cubre al punto i si ``d(i, j) <= radius`` (desigualdad no estricta,
        como en la definición de N_i). Ver :func:`coverage_from_coordinates` para las
        métricas disponibles.
        """
        demand_xy = np.asarray(demand_xy, dtype=float)
        site_xy = np.asarray(site_xy, dtype=float)
        if radius < 0:
            raise ValueError("radius debe ser no negativo")
        coverage = coverage_from_coordinates(demand_xy, site_xy, radius, metric=metric)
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
    demand_xy: np.ndarray,
    site_xy: np.ndarray,
    radius: float,
    metric: str = "euclidean",
    chunk_size: int = 2048,
) -> np.ndarray:
    """Matriz booleana (n, m) con ``True`` si ``d(i, j) <= radius``.

    Métricas:

    - ``"euclidean"``: distancia en el plano (se comparan distancias al cuadrado).
    - ``"geo"``: coordenadas (latitud, longitud) en grados; distancia esférica por la
      ley de los cosenos con radio terrestre 6.378.100 m, la misma convención del
      código de Wang y Zhou (2025) para las instancias de Máximo. ``radius`` en metros.

    Se calcula por bloques de ``chunk_size`` filas para acotar la memoria temporal.
    """
    if metric not in ("euclidean", "geo"):
        raise ValueError(f"métrica desconocida: {metric!r}")
    n = demand_xy.shape[0]
    out = np.empty((n, site_xy.shape[0]), dtype=bool)
    for start in range(0, n, chunk_size):
        block = demand_xy[start : start + chunk_size]
        if metric == "euclidean":
            diff = block[:, None, :] - site_xy[None, :, :]
            dist2 = np.einsum("nmk,nmk->nm", diff, diff)
            out[start : start + len(block)] = dist2 <= radius * radius
        else:
            out[start : start + len(block)] = geo_distance_m(block, site_xy) <= radius
    return out


def geo_distance_m(a_latlon: np.ndarray, b_latlon: np.ndarray) -> np.ndarray:
    """Distancias (len(a), len(b)) en metros por la ley esférica de los cosenos.

    Replica la fórmula de ``ReadingFile.ReadCood`` del código de Wang y Zhou:
    ``acos(cos(lat1) cos(lat2) cos(lon1 - lon2) + sin(lat1) sin(lat2)) * 6378100``.
    El argumento del arcocoseno se recorta a [-1, 1] para evitar NaN por redondeo.
    """
    lat1 = np.radians(a_latlon[:, 0])[:, None]
    lat2 = np.radians(b_latlon[:, 0])[None, :]
    dlon = np.radians(a_latlon[:, 1])[:, None] - np.radians(b_latlon[:, 1])[None, :]
    cos_angle = np.cos(lat1) * np.cos(lat2) * np.cos(dlon) + np.sin(lat1) * np.sin(lat2)
    return np.arccos(np.clip(cos_angle, -1.0, 1.0)) * EARTH_RADIUS_M
