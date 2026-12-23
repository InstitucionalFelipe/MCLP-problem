"""Instancias compartidas por las pruebas."""

import numpy as np
import pytest

from mclp.instance import MCLPInstance


@pytest.fixture
def toy_instance() -> MCLPInstance:
    """Ejemplo calculable a mano (el mismo de la explicación inicial del MCLP).

    Puntos de demanda A..E con demandas 100, 80, 60, 50, 40.
    Sitio 0 cubre {A, B} = 180 · sitio 1 cubre {B, C, D} = 190 · sitio 2 cubre {C, D, E} = 150.

    Óptimos conocidos:
      p = 1 -> sitio 1, objetivo 190.
      p = 2 -> sitios {0, 2}, objetivo 330 (toda la demanda). {0, 1} = 290 y {1, 2} = 230.
    El ejemplo sirve además para mostrar que un greedy elegiría primero el sitio 1 y
    terminaría en 290, no en 330.
    """
    coverage = np.array(
        [
            # s0     s1     s2
            [True, False, False],  # A
            [True, True, False],  # B
            [False, True, True],  # C
            [False, True, True],  # D
            [False, False, True],  # E
        ]
    )
    return MCLPInstance(
        weights=np.array([100, 80, 60, 50, 40], dtype=float),
        coverage=coverage,
        p=2,
        name="toy",
    )
