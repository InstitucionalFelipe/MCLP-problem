"""Ejecutor genérico de experimentos comparativos.

Lee una configuración YAML (ver ``configs/fase2_*.yaml``), construye las instancias,
corre cada algoritmo y escribe una fila por (algoritmo, instancia, repetición) en
``results.csv``. Para todo resultado:

- objetivo y factibilidad se **recalculan** con :func:`mclp.evaluation.evaluate`;
- la **referencia** se elige en este orden:
  1. un valor publicado declarado en la configuración (``optimal`` o ``best_known``);
  2. el óptimo del MILP si HiGHS lo probó (``optimal``);
  3. la cota superior del MILP (``upper_bound``);
- si una heurística supera a una referencia "óptima", la corrida falla: eso indicaría
  un error de implementación.

Uso::

    uv run python experiments/run_experiment.py --config configs/fase2_sinteticas.yaml
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from mclp.algorithms import SolverOutput
from mclp.algorithms.genetic import solve_genetic
from mclp.algorithms.greedy import solve_greedy, solve_lazy_greedy
from mclp.algorithms.local_search import solve_swap_local_search
from mclp.algorithms.milp import solve_milp
from mclp.algorithms.random_baseline import solve_random
from mclp.config import config_hash, load_config, require_keys, save_config
from mclp.datasets.wang_zhou import read_raw
from mclp.evaluation import evaluate
from mclp.generators import UniformInstanceSpec, generate_dataset
from mclp.instance import MCLPInstance
from mclp.results import ResultRecord, format_solution, gap_pct, write_results_csv
from mclp.utils.env_info import git_commit, save_environment
from mclp.utils.seeding import set_global_seed
from mclp.utils.timing import Timer

REPO_ROOT = Path(__file__).resolve().parents[1]
STOCHASTIC = {"genetic", "random"}
KNOWN = {"milp", "greedy", "lazy_greedy", "local_search", "genetic", "random"}


# ---------------------------------------------------------------- instancias


def build_instances(config: dict[str, Any], seed: int) -> list[tuple[MCLPInstance, str, dict]]:
    """Devuelve tuplas (instancia, split, referencia publicada o {})."""
    out: list[tuple[MCLPInstance, str, dict]] = []
    for block in config["instances"]:
        if block["source"] == "synthetic":
            spec = UniformInstanceSpec(**block["spec"])
            split = block.get("split", "test")
            for inst in generate_dataset(spec, int(block["n_instances"]), split, seed):
                prefix = block.get("label", f"n{spec.n_demand}_m{spec.n_sites}_p{spec.p}")
                renamed = MCLPInstance(
                    inst.weights,
                    inst.coverage,
                    inst.p,
                    name=f"{prefix}_{inst.name}",
                    demand_xy=inst.demand_xy,
                    site_xy=inst.site_xy,
                    radius=inst.radius,
                )
                out.append((renamed, split, {}))
        elif block["source"] == "wang_zhou":
            raw = read_raw(block["name"])
            references = {(int(r["p"]), float(r["radius"])): r for r in block.get("references", [])}
            for radius in block["radius"]:
                for p in block["p"]:
                    ref = references.get((int(p), float(radius)), {})
                    out.append((raw.to_instance(p=int(p), radius=float(radius)), "benchmark", ref))
        else:
            raise ValueError(f"fuente de instancias desconocida: {block['source']!r}")
    return out


# ---------------------------------------------------------------- algoritmos


def run_algorithm(
    name: str, inst: MCLPInstance, params: dict[str, Any], rng: np.random.Generator
) -> SolverOutput:
    p = params.get(name, {})
    if name == "milp":
        return solve_milp(inst, time_limit=p.get("time_limit"), threads=p.get("threads"))
    if name == "greedy":
        return solve_greedy(inst)
    if name == "lazy_greedy":
        return solve_lazy_greedy(inst)
    if name == "local_search":
        return solve_swap_local_search(inst, time_limit=p.get("time_limit"))
    if name == "genetic":
        return solve_genetic(inst, rng, **p)
    if name == "random":
        return solve_random(inst, rng)
    raise ValueError(f"algoritmo desconocido: {name!r}")


def run(config_path: Path) -> Path:
    config = load_config(config_path)
    require_keys(config, ["experiment", "seed", "instances", "algorithms", "output_dir"])
    unknown = set(config["algorithms"]) - KNOWN
    if unknown:
        raise ValueError(f"algoritmos desconocidos: {sorted(unknown)}")
    seed = int(config["seed"])
    repeats = int(config.get("stochastic_repeats", 1))
    params = config.get("params", {})
    set_global_seed(seed)

    chash, commit = config_hash(config), git_commit()
    run_id = f"{datetime.now():%Y%m%d-%H%M%S}_{chash}"
    run_dir = REPO_ROOT / config["output_dir"] / run_id
    save_config(config, run_dir / "config.yaml")
    save_environment(run_dir / "environment.json")

    instances = build_instances(config, seed)
    records: list[ResultRecord] = []
    for idx, (inst, split, published) in enumerate(instances):
        rows: list[tuple[str, int, SolverOutput, float]] = []
        for algo in config["algorithms"]:
            for rep in range(repeats if algo in STOCHASTIC else 1):
                rng = np.random.default_rng([seed, idx, rep, sorted(KNOWN).index(algo)])
                with Timer() as t:
                    out = run_algorithm(algo, inst, params, rng)
                rows.append((algo, seed + rep, out, t.elapsed))

        reference, ref_type, ref_source = _choose_reference(inst, published, rows)
        for algo, run_seed, out, elapsed in rows:
            ev = evaluate(inst, out.sites)
            gap = gap_pct(ev.objective, reference)
            if ref_type == "optimal" and gap is not None and gap < -1e-6:
                raise AssertionError(
                    f"{algo} supera al óptimo en {inst.name}: {ev.objective} > {reference}"
                )
            records.append(
                ResultRecord(
                    run_id=run_id,
                    algorithm=algo,
                    instance=inst.name,
                    split=split,
                    seed=run_seed,
                    n_demand=inst.n_demand,
                    n_sites=inst.n_sites,
                    p=inst.p,
                    radius=inst.radius,
                    objective=ev.objective,
                    feasible=ev.feasible,
                    time_s=round(elapsed, 6),
                    reference=reference,
                    reference_type=ref_type,
                    gap_pct=gap,
                    solution=format_solution(out.sites),
                    config_hash=chash,
                    git_commit=commit,
                    status=str(out.info.get("status", out.info.get("stop_reason", ""))),
                    upper_bound=out.info.get("upper_bound"),
                    reference_source=ref_source,
                )
            )
        print(f"[{idx + 1}/{len(instances)}] {inst.name}: referencia {reference} ({ref_type})")

    csv_path = write_results_csv(records, run_dir / "results.csv")
    infeasible = [r for r in records if not r.feasible]
    if infeasible:
        raise AssertionError(f"{len(infeasible)} soluciones infactibles; revisar {csv_path}")
    print(f"\nResultados: {csv_path}")
    return csv_path


def _choose_reference(inst, published: dict, rows) -> tuple[float | None, str, str]:
    if published:
        return float(published["value"]), published["type"], published.get("source", "")
    milp = [out for algo, _, out, _ in rows if algo == "milp"]
    if milp:
        out = milp[0]
        if out.is_optimal:
            return evaluate(inst, out.sites).objective, "optimal", "HiGHS (óptimo probado)"
        return out.info["upper_bound"], "upper_bound", "HiGHS (cota superior)"
    return None, "none", ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ejecuta un experimento comparativo.")
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args(argv)
    run(args.config)
    return 0


if __name__ == "__main__":
    sys.exit(main())
