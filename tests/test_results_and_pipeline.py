"""Pruebas del registro de resultados, la configuración y la prueba rápida completa."""

import csv
import json
import sys
from pathlib import Path

import pytest
import yaml

from mclp.config import config_hash, load_config
from mclp.results import RESULT_COLUMNS, ResultRecord, gap_pct

REPO_ROOT = Path(__file__).resolve().parents[1]
REQUIRED_COLUMNS = {
    "algorithm",
    "instance",
    "seed",
    "objective",
    "feasible",
    "time_s",
    "reference",
    "gap_pct",
}


def test_gap_pct():
    assert gap_pct(90, 100) == pytest.approx(10.0)
    assert gap_pct(100, 100) == 0.0
    assert gap_pct(50, None) is None
    assert gap_pct(0, 0) is None


def test_result_columns_cover_requirements():
    assert REQUIRED_COLUMNS <= set(RESULT_COLUMNS)


def test_invalid_reference_type():
    with pytest.raises(ValueError):
        ResultRecord(
            *["x"] * 13,
            reference_type="guess",
            gap_pct=None,
            solution="",
            config_hash="",
            git_commit="",
        )


def test_config_hash_ignores_key_order():
    assert config_hash({"a": 1, "b": {"c": 2}}) == config_hash({"b": {"c": 2}, "a": 1})
    assert config_hash({"a": 1}) != config_hash({"a": 2})


def test_smoke_pipeline_end_to_end(tmp_path):
    """Ejecuta la prueba rápida con una salida temporal y revisa sus archivos."""
    sys.path.insert(0, str(REPO_ROOT / "experiments"))
    import smoke_test

    config = load_config(REPO_ROOT / "configs" / "smoke.yaml")
    config["output_dir"] = str(tmp_path / "out")
    config["dataset"]["n_instances"] = 2
    cfg_path = tmp_path / "smoke.yaml"
    cfg_path.write_text(yaml.safe_dump(config), encoding="utf-8")

    csv_path = smoke_test.run(cfg_path)
    run_dir = csv_path.parent
    assert (run_dir / "config.yaml").exists()
    env = json.loads((run_dir / "environment.json").read_text(encoding="utf-8"))
    assert "python" in env and "packages" in env

    with csv_path.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 4  # 2 instancias x 2 algoritmos
    assert all(row["feasible"] == "True" for row in rows)
    assert {row["algorithm"] for row in rows} == {"brute_force", "random"}
    for row in rows:
        if row["algorithm"] == "brute_force":
            assert float(row["gap_pct"]) == 0.0
