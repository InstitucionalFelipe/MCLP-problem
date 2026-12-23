"""Medición de tiempo de pared con ``time.perf_counter``."""

from __future__ import annotations

import time


class Timer:
    """Context manager que mide segundos transcurridos.

    Ejemplo::

        with Timer() as t:
            resolver(instancia)
        print(t.elapsed)
    """

    def __init__(self) -> None:
        self.elapsed: float = 0.0
        self._start: float | None = None

    def __enter__(self) -> Timer:
        self._start = time.perf_counter()
        return self

    def __exit__(self, *exc) -> None:
        assert self._start is not None
        self.elapsed = time.perf_counter() - self._start
