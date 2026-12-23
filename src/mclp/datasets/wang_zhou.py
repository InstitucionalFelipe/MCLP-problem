"""Lectores del benchmark de Wang y Zhou (2025).

Fuente: https://github.com/INFORMSJoC/2024.0611 (carpeta ``data/``), licencia
CC BY-NC-SA 4.0. El conjunto Máximo es "todos los derechos reservados" por sus
autores, y BDS tiene la licencia de https://github.com/fabiofurini/LocationCovering.
Por eso los archivos **no se versionan** en este repositorio (decisión D-10): se
descargan con ``experiments/download_benchmark.py``.

Los archivos no traen *p* ni el radio: se entregan como parámetros, igual que en el
programa original. Los lectores replican ``ReadingFile.cs`` del código original:

========== ====================================== ========== ===================================
Conjunto   Formato de cada fila                   Métrica    Escenario
========== ====================================== ========== ===================================
SJC        ``x  y  demanda``                      euclidiana I = J (cada nodo es demanda y sitio)
ZDS, PCB   ``x  y  demanda``                      euclidiana I = J
Máximo     ``latitud  longitud  demanda``         geográfica I = J; distancia en metros
G&R,       ``i  j  largo  demanda`` (aristas,     camino     I = J; la demanda del nodo k está
Beasley    índices desde 1)                       mínimo     en la fila k
BDS        ``F idx x y 1`` (sitio) /              euclidiana I ≠ J: los clientes (C) son la
           ``C idx x y demanda`` (cliente)                   demanda y los F, los sitios
========== ====================================== ========== ===================================

Diferencias documentadas respecto del código original:

- **Grafos (G&R, Beasley):** el original usa Floyd–Warshall inicializando los pares sin
  arista con 999, lo que equivale a una arista ficticia de largo 999. Aquí se usan
  caminos mínimos sobre las aristas reales (``inf`` sin arista). Ambos coinciden
  mientras el radio sea menor que 999.
- **BDS:** el original agrega previamente los clientes cubiertos por un único sitio
  (reformulación exacta). Aquí se lee el problema sin transformar; la reducción
  equivalente la hace :mod:`mclp.presolve` si se pide.
- **Geográfica:** se recorta el argumento del arcocoseno a [-1, 1]. En el original, un
  valor apenas mayor que 1 por redondeo da ``NaN`` (no cubierto) salvo en la diagonal,
  que se fuerza a cubierta; aquí esos pares quedan cubiertos (distancia 0).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import shortest_path

from mclp.instance import MCLPInstance

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "external" / "wang_zhou"

FAMILIES: dict[str, str] = {
    "SJC": "SJC",
    "ZDS": "ZDS",
    "PCB": "PCB",
    "GR": "G&R",
    "B": "Beasley",
    "Bronx": "Maximo",
    "Kings": "Maximo",
    "Manhattan": "Maximo",
    "SanFrancisco": "Maximo",
}


@dataclass(frozen=True)
class RawBenchmark:
    """Datos leídos de un archivo, antes de fijar p y el radio."""

    name: str
    kind: str  # "coords", "geo", "graph" o "bds"
    weights: np.ndarray
    demand_xy: np.ndarray | None = None
    site_xy: np.ndarray | None = None
    distances: np.ndarray | None = None  # solo grafos: matriz (n, n) de caminos mínimos

    def to_instance(self, p: int, radius: float) -> MCLPInstance:
        """Construye la instancia del MCLP para un *p* y un radio dados."""
        name = f"{self.name}_p{p}_r{radius:g}"
        if self.kind == "graph":
            coverage = self.distances <= radius
            return MCLPInstance(self.weights, coverage, p=p, name=name, radius=float(radius))
        metric = "geo" if self.kind == "geo" else "euclidean"
        site_xy = self.demand_xy if self.site_xy is None else self.site_xy
        return MCLPInstance.from_coordinates(
            demand_xy=self.demand_xy,
            site_xy=site_xy,
            weights=self.weights,
            radius=radius,
            p=p,
            name=name,
            metric=metric,
        )


def _rows(path: Path) -> list[list[str]]:
    """Filas no vacías del archivo, separadas por espacios o tabuladores (tolera CRLF)."""
    with path.open(encoding="utf-8-sig") as fh:
        return [line.split() for line in fh if line.strip()]


def family_of(stem: str) -> str:
    """Carpeta del conjunto al que pertenece un archivo (por ejemplo, ``SJC324`` -> ``SJC``)."""
    if stem.startswith("BDS"):
        return "BDS"
    # Prefijos más largos primero: "Bronx" no debe confundirse con "B" (Beasley).
    for prefix, folder in sorted(FAMILIES.items(), key=lambda kv: -len(kv[0])):
        if stem.startswith(prefix):
            return folder
    raise ValueError(f"no se reconoce el conjunto de la instancia {stem!r}")


def read_coordinates(path: Path, geographic: bool = False) -> RawBenchmark:
    """Formato ``x y demanda`` (SJC, ZDS, PCB) o ``lat lon demanda`` (Máximo)."""
    rows = _rows(path)
    n = int(rows[0][0])
    data = np.array([[float(v) for v in r[:3]] for r in rows[1 : n + 1]])
    if data.shape[0] != n:
        raise ValueError(f"{path.name}: se esperaban {n} nodos y hay {data.shape[0]}")
    return RawBenchmark(
        name=path.stem,
        kind="geo" if geographic else "coords",
        weights=data[:, 2],
        demand_xy=data[:, :2],
    )


def read_graph(path: Path) -> RawBenchmark:
    """Formato de aristas ``i j largo demanda`` (G&R, Beasley), con caminos mínimos."""
    rows = _rows(path)
    n, n_edges = int(rows[0][0]), int(rows[0][1])
    edges = rows[1 : n_edges + 1]
    if len(edges) != n_edges:
        raise ValueError(f"{path.name}: se esperaban {n_edges} aristas y hay {len(edges)}")
    i = np.array([int(r[0]) - 1 for r in edges])
    j = np.array([int(r[1]) - 1 for r in edges])
    length = np.array([float(r[2]) for r in edges])
    weights = np.array([float(r[3]) for r in edges[:n]])
    graph = sparse.coo_matrix((length, (i, j)), shape=(n, n)).tocsr()
    distances = shortest_path(graph, method="D", directed=False)
    return RawBenchmark(name=path.stem, kind="graph", weights=weights, distances=distances)


def read_bds(path: Path) -> RawBenchmark:
    """Formato BDS: filas ``F`` (sitios) y ``C`` (clientes con demanda)."""
    rows = _rows(path)
    sites = np.array([[float(r[2]), float(r[3])] for r in rows[1:] if r[0] == "F"])
    customers = [r for r in rows[1:] if r[0] == "C"]
    demand_xy = np.array([[float(r[2]), float(r[3])] for r in customers])
    weights = np.array([float(r[4]) for r in customers])
    n_sites, n_customers = int(rows[0][0]), int(rows[0][1])
    if sites.shape[0] != n_sites or demand_xy.shape[0] != n_customers:
        raise ValueError(f"{path.name}: el encabezado no coincide con las filas F y C")
    return RawBenchmark(
        name=path.stem, kind="bds", weights=weights, demand_xy=demand_xy, site_xy=sites
    )


def instance_path(stem: str, data_dir: Path | None = None) -> Path:
    """Ruta del archivo de una instancia.

    ``BDS10000A`` se busca primero en BDS y luego en BDS1000.
    """
    data_dir = Path(data_dir) if data_dir else DEFAULT_DATA_DIR
    root = data_dir / "data"
    family = family_of(stem)
    candidates = [root / family / f"{stem}.txt"]
    if family == "BDS":
        candidates.append(root / "BDS1000" / f"{stem}.txt")
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        f"no se encontró {stem}.txt en {root}. Descarga el benchmark con "
        "`uv run python experiments/download_benchmark.py`."
    )


def read_raw(stem: str, data_dir: Path | None = None, path: Path | None = None) -> RawBenchmark:
    """Lee un archivo del benchmark según su conjunto.

    ``stem`` es el nombre sin extensión (``SJC324``, ``Kings7730``, ``GR100``...). Para
    las instancias de BDS1000, que comparten nombre con las de BDS, se puede pasar
    ``path`` explícitamente.
    """
    path = Path(path) if path else instance_path(stem, data_dir)
    family = family_of(stem)
    if family in ("SJC", "ZDS", "PCB"):
        return read_coordinates(path)
    if family == "Maximo":
        return read_coordinates(path, geographic=True)
    if family in ("G&R", "Beasley"):
        return read_graph(path)
    return read_bds(path)


def load_instance(stem: str, p: int, radius: float, data_dir: Path | None = None) -> MCLPInstance:
    """Atajo: lee el archivo y construye la instancia para un *p* y un radio."""
    return read_raw(stem, data_dir).to_instance(p=p, radius=radius)
