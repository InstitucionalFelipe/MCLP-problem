"""Registro del entorno de ejecución (versiones, hardware y commit de git)."""

from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any

TRACKED_PACKAGES = ("numpy", "pyyaml", "highspy", "torch", "pytest")


def git_commit(short: bool = True) -> str:
    """Commit actual de git, con sufijo ``-dirty`` si hay cambios sin confirmar."""
    try:
        args = ["git", "rev-parse", "--short" if short else "--verify", "HEAD"]
        commit = subprocess.run(args, capture_output=True, text=True, check=True).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        return f"{commit}-dirty" if status else commit
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def package_versions() -> dict[str, str | None]:
    """Versión instalada de cada paquete relevante (``None`` si no está instalado)."""
    versions: dict[str, str | None] = {}
    for name in TRACKED_PACKAGES:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def gpu_info() -> dict[str, Any]:
    """Información de GPU vía PyTorch, si está disponible."""
    try:
        import torch
    except ImportError:
        return {"torch_installed": False}
    info: dict[str, Any] = {
        "torch_installed": True,
        "cuda_available": torch.cuda.is_available(),
        "torch_cuda_version": torch.version.cuda,
    }
    if torch.cuda.is_available():
        props = torch.cuda.get_device_properties(0)
        info["device_name"] = props.name
        info["total_memory_gb"] = round(props.total_memory / 1024**3, 2)
    return info


def collect_environment() -> dict[str, Any]:
    """Diccionario con todo lo necesario para describir dónde corrió un experimento."""
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_count": os.cpu_count(),
        "packages": package_versions(),
        "gpu": gpu_info(),
        "git_commit": git_commit(),
    }


def save_environment(path: str | Path) -> Path:
    """Guarda el entorno como JSON."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(collect_environment(), indent=2, ensure_ascii=False), "utf-8")
    return path
