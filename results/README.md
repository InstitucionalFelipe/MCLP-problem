# results/

[← Volver al índice](../README.md)

Salidas de los experimentos. Cada corrida crea `results/<experimento>/<fecha>_<hash>/` (ver [`experiments/`](../experiments/README.md)).

- Las salidas de la prueba rápida (`results/smoke/`) **no se versionan**: se regeneran en segundos.
- Los resultados que respalden conclusiones se versionarán y se citarán desde la [bitácora](../bitacora/README.md) con su commit.

## Columnas de `results.csv`

| Columna | Significado |
|---|---|
| `run_id` | Identificador de la corrida (`fecha_hash`) |
| `algorithm` | Algoritmo usado |
| `instance` | Nombre de la instancia (`split_índice`) |
| `split` | Conjunto: `train`, `val` o `test` |
| `seed` | Semilla base |
| `n_demand`, `n_sites`, `p`, `radius` | Tamaño y parámetros de la instancia |
| `objective` | Demanda cubierta, **recalculada** por `mclp.evaluation.evaluate` |
| `feasible` | Si la solución cumple todas las restricciones |
| `time_s` | Tiempo de pared del algoritmo en segundos |
| `reference` | Valor de referencia (óptimo o mejor conocido), si existe |
| `reference_type` | `optimal`, `best_known`, `upper_bound` o `none` |
| `gap_pct` | 100 × (referencia − objetivo) / referencia |
| `solution` | Sitios abiertos, ordenados |
| `config_hash` | Huella de la configuración usada |
| `git_commit` | Commit del código (`-dirty` si había cambios sin confirmar) |
