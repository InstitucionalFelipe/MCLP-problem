"""Generación reproducible de instancias sintéticas del MCLP.

Modelo de generación (aproximación propia, no especificada en ReCovNet; ver
``docs/reproduccion-recovnet.md``):

- n puntos de demanda y m sitios candidatos con coordenadas uniformes en [0, 1]^2.
- Pesos de demanda enteros uniformes en [weight_low, weight_high].
- Cobertura por distancia euclidiana <= radius.

Semillas y separación de conjuntos
----------------------------------
Cada instancia se genera con su propio generador aleatorio, derivado de
``SeedSequence([base_seed, código_del_conjunto, índice])``. Consecuencias:

- La instancia k de un conjunto se puede regenerar sola, sin generar las anteriores.
- Los conjuntos train, val y test usan flujos aleatorios distintos aunque compartan
  ``base_seed``, lo que evita contaminación entre entrenamiento y prueba.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from mclp.instance import MCLPInstance

SPLIT_CODES: dict[str, int] = {"train": 0, "val": 1, "test": 2}


@dataclass(frozen=True)
class UniformInstanceSpec:
    """Parámetros de una familia de instancias uniformes."""

    n_demand: int
    n_sites: int
    p: int
    radius: float
    weight_low: int = 1
    weight_high: int = 100

    def __post_init__(self) -> None:
        if self.n_demand < 1 or self.n_sites < 1:
            raise ValueError("n_demand y n_sites deben ser positivos")
        if not 1 <= self.p <= self.n_sites:
            raise ValueError("p debe estar entre 1 y n_sites")
        if self.radius < 0:
            raise ValueError("radius debe ser no negativo")
        if not 0 <= self.weight_low <= self.weight_high:
            raise ValueError("se requiere 0 <= weight_low <= weight_high")


def instance_rng(base_seed: int, split: str, index: int) -> np.random.Generator:
    """Generador aleatorio de la instancia ``index`` del conjunto ``split``."""
    if split not in SPLIT_CODES:
        raise ValueError(f"split debe ser uno de {sorted(SPLIT_CODES)}; se recibió {split!r}")
    if base_seed < 0 or index < 0:
        raise ValueError("base_seed e index deben ser no negativos")
    seq = np.random.SeedSequence([base_seed, SPLIT_CODES[split], index])
    return np.random.default_rng(seq)


def generate_uniform_instance(
    spec: UniformInstanceSpec, rng: np.random.Generator, name: str = "instance"
) -> MCLPInstance:
    """Genera una instancia con puntos y sitios uniformes en el cuadrado unitario."""
    demand_xy = rng.random((spec.n_demand, 2))
    site_xy = rng.random((spec.n_sites, 2))
    weights = rng.integers(spec.weight_low, spec.weight_high + 1, size=spec.n_demand)
    return MCLPInstance.from_coordinates(
        demand_xy=demand_xy,
        site_xy=site_xy,
        weights=weights.astype(float),
        radius=spec.radius,
        p=spec.p,
        name=name,
    )


def generate_dataset(
    spec: UniformInstanceSpec, n_instances: int, split: str, base_seed: int
) -> list[MCLPInstance]:
    """Genera ``n_instances`` instancias del conjunto ``split``.

    Los nombres siguen el patrón ``{split}_{índice:05d}``.
    """
    if n_instances < 0:
        raise ValueError("n_instances debe ser no negativo")
    return [
        generate_uniform_instance(spec, instance_rng(base_seed, split, k), name=f"{split}_{k:05d}")
        for k in range(n_instances)
    ]
