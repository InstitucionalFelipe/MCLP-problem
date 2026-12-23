"""Prueba rápida de la tubería completa del proyecto.

Qué hace:

1. Lee la configuración YAML y fija la semilla global.
2. Crea una carpeta de corrida ``<output_dir>/<fecha>_<hash>/`` con la configuración
   usada (``config.yaml``) y el entorno (``environment.json``).
3. Genera instancias sintéticas reproducibles.
4. Resuelve cada instancia con los algoritmos configurados.
5. Recalcula objetivo y factibilidad de cada solución de forma independiente.
6. Usa el óptimo por fuerza bruta como referencia y calcula la brecha.
7. Exporta ``results.csv`` y verifica las garantías mínimas (todas factibles, la
   fuerza bruta con brecha 0 y ningún algoritmo por encima del óptimo).

Uso (desde la raíz del repositorio)::

    uv run python experiments/smoke_test.py
    uv run python experiments/smoke_test.py --config configs/smoke.yaml
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

from mclp.algorithms.brute_force import solve_brute_force
from mclp.algorithms.random_baseline import solve_random
from mclp.config import config_hash, load_config, require_keys, save_config
from mclp.evaluation import evaluate
from mclp.generators import SPLIT_CODES, UniformInstanceSpec, generate_dataset
from mclp.results import ResultRecord, format_solution, gap_pct, write_results_csv
from mclp.utils.env_info import git_commit, save_environment
from mclp.utils.seeding import set_global_seed
from mclp.utils.timing import Timer

REPO_ROOT = Path(__file__).resolve().parents[1]
KNOWN_ALGORITHMS = ("brute_force", "random")


def run(config_path: Path) -> Path:
    config = load_config(config_path)
    require_keys(config, ["experiment", "seed", "dataset", "algorithms", "output_dir"])
    unknown = set(config["algorithms"]) - set(KNOWN_ALGORITHMS)
    if unknown:
        raise ValueError(f"algoritmos desconocidos: {sorted(unknown)}")

    seed = int(config["seed"])
    set_global_seed(seed)
    chash = config_hash(config)
    commit = git_commit()
    run_id = f"{datetime.now():%Y%m%d-%H%M%S}_{chash}"
    run_dir = REPO_ROOT / config["output_dir"] / run_id
    save_config(config, run_dir / "config.yaml")
    save_environment(run_dir / "environment.json")

    ds = dict(config["dataset"])
    split = ds.pop("split")
    n_instances = int(ds.pop("n_instances"))
    spec = UniformInstanceSpec(**ds)
    instances = generate_dataset(spec, n_instances, split, base_seed=seed)

    records: list[ResultRecord] = []
    for k, inst in enumerate(instances):
        outputs = {}
        for algo in config["algorithms"]:
            with Timer() as t:
                if algo == "brute_force":
                    out = solve_brute_force(inst)
                else:
                    # Semilla propia del algoritmo, distinta de la de generación de instancias.
                    rng = np.random.default_rng([seed, SPLIT_CODES[split], k, 99])
                    out = solve_random(inst, rng)
            outputs[algo] = (out, t.elapsed)

        reference = None
        if "brute_force" in outputs:
            reference = evaluate(inst, outputs["brute_force"][0].sites).objective

        for algo, (out, elapsed) in outputs.items():
            ev = evaluate(inst, out.sites)
            records.append(
                ResultRecord(
                    run_id=run_id,
                    algorithm=algo,
                    instance=inst.name,
                    split=split,
                    seed=seed,
                    n_demand=inst.n_demand,
                    n_sites=inst.n_sites,
                    p=inst.p,
                    radius=inst.radius,
                    objective=ev.objective,
                    feasible=ev.feasible,
                    time_s=round(elapsed, 6),
                    reference=reference,
                    reference_type="optimal" if reference is not None else "none",
                    gap_pct=gap_pct(ev.objective, reference),
                    solution=format_solution(out.sites),
                    config_hash=chash,
                    git_commit=commit,
                )
            )

    csv_path = write_results_csv(records, run_dir / "results.csv")
    _check_guarantees(records)
    _print_summary(records, csv_path)
    return csv_path


def _check_guarantees(records: list[ResultRecord]) -> None:
    """Verificaciones mínimas: si alguna falla, la prueba rápida termina con error."""
    problems = []
    for r in records:
        if not r.feasible:
            problems.append(f"{r.algorithm} en {r.instance}: solución infactible")
        if r.gap_pct is not None and r.gap_pct < -1e-9:
            problems.append(f"{r.algorithm} en {r.instance}: supera al óptimo (brecha negativa)")
        if r.algorithm == "brute_force" and r.gap_pct not in (None, 0.0):
            problems.append(f"fuerza bruta en {r.instance}: brecha distinta de 0")
    if problems:
        raise AssertionError("prueba rápida fallida:\n" + "\n".join(problems))


def _print_summary(records: list[ResultRecord], csv_path: Path) -> None:
    print(f"{'algoritmo':<12} {'instancia':<12} {'objetivo':>10} {'brecha %':>9} {'factible':>8}")
    for r in records:
        gap = "—" if r.gap_pct is None else f"{r.gap_pct:.2f}"
        print(
            f"{r.algorithm:<12} {r.instance:<12} {r.objective:>10.1f} {gap:>9} {str(r.feasible):>8}"
        )
    try:
        shown = csv_path.relative_to(REPO_ROOT)
    except ValueError:  # salida fuera del repositorio (por ejemplo, en las pruebas)
        shown = csv_path
    print(f"\nResultados: {shown}")
    print("Prueba rápida OK: todas las soluciones son factibles y la referencia es consistente.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "configs" / "smoke.yaml")
    args = parser.parse_args(argv)
    run(args.config)
    return 0


if __name__ == "__main__":
    sys.exit(main())
