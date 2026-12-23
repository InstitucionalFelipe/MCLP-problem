"""Fijación de semillas aleatorias.

Fija las semillas de ``random``, NumPy y, si está instalado, PyTorch (CPU y CUDA).
Las instancias sintéticas no dependen de esta función: usan su propio generador
derivado de la semilla (ver :mod:`mclp.generators`). Esta función controla el azar
de los algoritmos y del entrenamiento.
"""

from __future__ import annotations

import os
import random

import numpy as np


def set_global_seed(seed: int, deterministic_torch: bool = False) -> None:
    """Fija las semillas globales.

    Args:
        seed: semilla entera no negativa.
        deterministic_torch: si es ``True`` y PyTorch está instalado, pide algoritmos
            deterministas (más lento; útil para depurar el entrenamiento).
    """
    if seed < 0:
        raise ValueError("seed debe ser no negativa")
    random.seed(seed)
    np.random.seed(seed % (2**32))
    os.environ["PYTHONHASHSEED"] = str(seed)
    try:
        import torch
    except ImportError:
        return
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    if deterministic_torch:
        torch.use_deterministic_algorithms(True)
        torch.backends.cudnn.benchmark = False
