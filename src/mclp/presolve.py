"""Reducción exacta de una instancia antes de resolverla.

Dos transformaciones que **no cambian el valor objetivo de ninguna solución**:

1. **Puntos no cubribles:** un punto que ningún sitio cubre aporta 0 a cualquier
   solución. Se elimina y su demanda se informa como ``uncoverable_demand``.
2. **Puntos con la misma fila de cobertura:** si dos puntos son cubiertos exactamente
   por los mismos sitios, quedan cubiertos o descubiertos juntos. Se fusionan en uno
   con la suma de sus demandas.

Para cualquier conjunto de sitios S: ``objetivo_original(S) = objetivo_reducido(S)``,
porque los sitios no se tocan. Esto lo verifica ``tests/test_presolve.py``.

Es la misma idea que la "agrupación de nodos" del código de Wang y Zhou para BDS, que
además asigna a su sitio los clientes cubiertos por uno solo (no implementado aquí).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from mclp.instance import MCLPInstance


@dataclass(frozen=True)
class PresolveResult:
    """Instancia reducida y estadísticas de la reducción."""

    instance: MCLPInstance
    original_n_demand: int
    removed_uncoverable: int
    merged_duplicates: int
    uncoverable_demand: float


def reduce_instance(instance: MCLPInstance) -> PresolveResult:
    """Elimina puntos no cubribles y fusiona puntos con la misma fila de cobertura."""
    coverage = instance.coverage
    coverable = coverage.any(axis=1)
    uncoverable_demand = float(instance.weights[~coverable].sum())
    cov = coverage[coverable]
    weights = instance.weights[coverable]

    if cov.shape[0] == 0:
        reduced_cov = np.zeros((1, instance.n_sites), dtype=bool)
        reduced_w = np.zeros(1)
    else:
        packed = np.packbits(cov, axis=1)
        _, first, inverse = np.unique(packed, axis=0, return_index=True, return_inverse=True)
        inverse = inverse.ravel()
        reduced_w = np.bincount(inverse, weights=weights, minlength=first.size)
        reduced_cov = cov[first]

    reduced = MCLPInstance(
        weights=reduced_w,
        coverage=reduced_cov,
        p=instance.p,
        name=f"{instance.name}_reducida",
        site_xy=instance.site_xy,
        radius=instance.radius,
    )
    return PresolveResult(
        instance=reduced,
        original_n_demand=instance.n_demand,
        removed_uncoverable=int((~coverable).sum()),
        merged_duplicates=int(coverable.sum() - reduced_cov.shape[0]) if cov.shape[0] else 0,
        uncoverable_demand=uncoverable_demand,
    )
