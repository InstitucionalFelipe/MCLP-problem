"""Resume un ``results.csv``: tabla por grupo y algoritmo, y gráfico brecha vs. tiempo.

Escribe en la misma carpeta de la corrida:

- ``summary.md``: brecha media y máxima, tiempo medio, factibilidad y número de filas por
  grupo de instancias y algoritmo;
- ``gap_vs_time.png``: brecha media contra tiempo medio (escala logarítmica), un punto
  por algoritmo y grupo.

Uso::

    uv run python experiments/summarize.py results/fase2_sjc/<corrida>/results.csv
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

ALGORITHM_ORDER = ["milp", "local_search", "greedy", "lazy_greedy", "genetic", "random"]


def instance_group(name: str) -> str:
    """Grupo de una instancia.

    ``chica_test_00003`` -> ``chica``; ``SJC324_p20_r150`` -> ``SJC324``.
    """
    synthetic = re.match(r"(.+?)_(train|val|test)_\d+$", name)
    return synthetic.group(1) if synthetic else name.split("_p")[0]


def load_rows(csv_path: Path) -> list[dict]:
    with csv_path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def summarize(rows: list[dict]) -> list[dict]:
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        groups[(instance_group(r["instance"]), r["algorithm"])].append(r)
    table = []
    for (group, algo), items in groups.items():
        gaps = [float(r["gap_pct"]) for r in items if r["gap_pct"] not in ("", "None")]
        table.append(
            {
                "group": group,
                "algorithm": algo,
                "n": len(items),
                "feasible": sum(r["feasible"] == "True" for r in items),
                "gap_mean": mean(gaps) if gaps else None,
                "gap_max": max(gaps) if gaps else None,
                "time_mean": mean(float(r["time_s"]) for r in items),
                "ref_types": ",".join(sorted({r["reference_type"] for r in items})),
            }
        )
    order = {a: i for i, a in enumerate(ALGORITHM_ORDER)}
    table.sort(key=lambda t: (t["group"], order.get(t["algorithm"], 99)))
    return table


def to_markdown(table: list[dict], title: str) -> str:
    def fmt(x, digits=3):
        return "—" if x is None else f"{x:.{digits}f}"

    lines = [
        f"# {title}",
        "",
        "Brecha = 100 × (referencia − objetivo) / referencia. Tiempo en segundos.",
        "",
        "| Grupo | Algoritmo | Filas | Factibles | Brecha media % | Brecha máx. % "
        "| Tiempo medio s | Referencia |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for t in table:
        lines.append(
            f"| {t['group']} | {t['algorithm']} | {t['n']} | {t['feasible']} | "
            f"{fmt(t['gap_mean'])} | {fmt(t['gap_max'])} | {fmt(t['time_mean'], 4)} | "
            f"{t['ref_types']} |"
        )
    return "\n".join(lines) + "\n"


def plot(table: list[dict], path: Path) -> Path | None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib no está instalado: se omite el gráfico.")
        return None
    fig, ax = plt.subplots(figsize=(7, 4.5))
    markers = dict(zip(ALGORITHM_ORDER, "osD^vx", strict=False))
    groups = sorted({t["group"] for t in table})
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    for t in table:
        if t["gap_mean"] is None:
            continue
        ax.scatter(
            max(t["time_mean"], 1e-4),
            t["gap_mean"],
            marker=markers.get(t["algorithm"], "o"),
            color=colors[groups.index(t["group"]) % len(colors)],
            s=45,
        )
    for algo, mk in markers.items():
        ax.scatter([], [], marker=mk, color="gray", label=algo)
    for i, g in enumerate(groups):
        ax.scatter([], [], marker="s", color=colors[i % len(colors)], label=g)
    ax.set_xscale("log")
    ax.set_xlabel("Tiempo medio por instancia (s, escala log)")
    ax.set_ylabel("Brecha media respecto de la referencia (%)")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, ncol=2, frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resume un results.csv.")
    parser.add_argument("csv", type=Path)
    args = parser.parse_args(argv)
    rows = load_rows(args.csv)
    table = summarize(rows)
    title = f"Resumen de {args.csv.parent.name}"
    out_md = args.csv.parent / "summary.md"
    out_md.write_text(to_markdown(table, title), encoding="utf-8")
    plot(table, args.csv.parent / "gap_vs_time.png")
    print(out_md.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
