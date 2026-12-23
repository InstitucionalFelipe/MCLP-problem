"""Carga de configuraciones YAML y su huella (hash) para trazabilidad."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import yaml


def load_config(path: str | Path) -> dict[str, Any]:
    """Lee un archivo YAML y devuelve un diccionario."""
    with Path(path).open(encoding="utf-8") as fh:
        config = yaml.safe_load(fh)
    if not isinstance(config, dict):
        raise ValueError(f"la configuración {path} debe ser un diccionario YAML")
    return config


def require_keys(config: dict[str, Any], keys: list[str], where: str = "configuración") -> None:
    """Lanza un error claro si faltan claves obligatorias."""
    missing = [k for k in keys if k not in config]
    if missing:
        raise KeyError(f"faltan claves en {where}: {missing}")


def config_hash(config: dict[str, Any]) -> str:
    """Huella SHA-256 (12 caracteres) de la configuración, independiente del orden de claves."""
    canonical = json.dumps(config, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:12]


def save_config(config: dict[str, Any], path: str | Path) -> Path:
    """Guarda la configuración usada en una corrida (para poder repetirla)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(config, fh, sort_keys=False, allow_unicode=True)
    return path
