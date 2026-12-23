"""Descarga el benchmark de Wang y Zhou (2025) en ``data/external/wang_zhou``.

Los datos no se versionan en este repositorio (decisión D-10): este script los clona
desde el repositorio oficial y registra el commit descargado en
``data/external/wang_zhou/DESCARGA.txt``.

Licencias: CC BY-NC-SA 4.0 para el repositorio; el conjunto Máximo es "todos los
derechos reservados" por sus autores y BDS tiene la licencia de
https://github.com/fabiofurini/LocationCovering. Uso no comercial y con atribución.

Uso::

    uv run python experiments/download_benchmark.py
    uv run python experiments/download_benchmark.py --dest otra/carpeta
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_URL = "https://github.com/INFORMSJoC/2024.0611.git"
DEFAULT_DEST = Path(__file__).resolve().parents[1] / "data" / "external" / "wang_zhou"


def download(dest: Path) -> Path:
    if (dest / "data").exists():
        print(f"Ya existe {dest}; no se vuelve a descargar.")
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "--depth", "1", REPO_URL, str(dest)], check=True)
    commit = subprocess.run(
        ["git", "-C", str(dest), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    (dest / "DESCARGA.txt").write_text(
        f"origen: {REPO_URL}\ncommit: {commit}\n"
        f"fecha_utc: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n",
        encoding="utf-8",
    )
    print(f"Benchmark descargado en {dest} (commit {commit[:10]}).")
    return dest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Descarga el benchmark de Wang y Zhou (2025).")
    parser.add_argument("--dest", type=Path, default=DEFAULT_DEST)
    args = parser.parse_args(argv)
    download(args.dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
