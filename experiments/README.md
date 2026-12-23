# experiments/

[← Volver al índice](../README.md)

Scripts ejecutables. Cada uno lee una configuración de [`configs/`](../configs/README.md), usa el paquete de [`src/`](../src/README.md) y escribe en [`results/`](../results/README.md).

| Script | Qué hace | Comando |
|---|---|---|
| [`smoke_test.py`](smoke_test.py) | Prueba rápida de toda la tubería con instancias diminutas | `uv run python experiments/smoke_test.py` |
| [`download_benchmark.py`](download_benchmark.py) | Descarga el benchmark de Wang y Zhou en `data/external/wang_zhou/` (no versionado) | `uv run python experiments/download_benchmark.py` |
| [`run_experiment.py`](run_experiment.py) | Corre los algoritmos de una configuración sobre sus instancias, recalcula objetivo y factibilidad, elige la referencia y exporta CSV | `uv run python experiments/run_experiment.py --config configs/fase2_sjc.yaml` |
| [`summarize.py`](summarize.py) | Tabla por grupo y algoritmo (`summary.md`) y gráfico brecha vs. tiempo (`gap_vs_time.png`) | `uv run python experiments/summarize.py results/fase2_sjc/<corrida>/results.csv` |

## Reproducir los experimentos de la fase 2

```bash
uv run python experiments/download_benchmark.py
uv run python experiments/run_experiment.py --config configs/fase2_sinteticas.yaml   # ~1 min
uv run python experiments/run_experiment.py --config configs/fase2_sjc.yaml          # ~3 min
uv run python experiments/run_experiment.py --config configs/fase2_maximo.yaml       # ~1 h (MILP con 300 s por instancia)
```

Los tiempos son los del entorno de desarrollo (2 núcleos de CPU). Los tiempos medidos dependen del equipo: para comparar algoritmos, todos deben correr en la misma máquina y en la misma corrida.

## Qué produce cada corrida

Una carpeta `results/<experimento>/<fecha>_<hash>/` con:

| Archivo | Contenido |
|---|---|
| `config.yaml` | Configuración exacta usada |
| `environment.json` | Python, sistema operativo, versiones de paquetes, GPU y commit de git |
| `results.csv` | Una fila por algoritmo, instancia y repetición (columnas en [`results/README.md`](../results/README.md)) |
| `summary.md`, `gap_vs_time.png` | Resumen generado por `summarize.py` |
