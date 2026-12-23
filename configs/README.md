# configs/

[← Volver al índice](../README.md)

Archivos YAML que definen cada experimento: instancias, algoritmos, parámetros, semilla y carpeta de salida. Un experimento se repite exactamente ejecutando el mismo script con el mismo archivo.

| Archivo | Experimento | Script |
|---|---|---|
| [`smoke.yaml`](smoke.yaml) | Prueba rápida de la tubería: 5 instancias diminutas, fuerza bruta + aleatorio | [`smoke_test.py`](../experiments/smoke_test.py) |
| [`fase2_sinteticas.yaml`](fase2_sinteticas.yaml) | 20 instancias uniformes (200 × 100 y 1.000 × 300); referencia: óptimo de HiGHS | [`run_experiment.py`](../experiments/run_experiment.py) |
| [`fase2_sjc.yaml`](fase2_sjc.yaml) | SJC324, SJC500 y SJC818 con radios 150 y 200; referencia: óptimos publicados o de HiGHS | [`run_experiment.py`](../experiments/run_experiment.py) |
| [`fase2_maximo.yaml`](fase2_maximo.yaml) | Bronx, San Francisco y Kings; referencia: mejores soluciones conocidas publicadas | [`run_experiment.py`](../experiments/run_experiment.py) |

## Estructura de una configuración de experimento

```yaml
experiment: nombre
seed: 2026                      # semilla base
stochastic_repeats: 3           # repeticiones de algoritmos aleatorios (genético, aleatorio)
instances:                      # uno o más bloques
  - source: synthetic           # instancias generadas
    label: chica
    split: test
    n_instances: 10
    spec: {n_demand: 200, n_sites: 100, p: 10, radius: 0.1, weight_low: 1, weight_high: 100}
  - source: wang_zhou           # instancias del benchmark (requiere descargarlo)
    name: SJC324
    p: [20, 40]
    radius: [150, 200]
    references:                 # opcional: valores publicados para usar como referencia
      - {p: 20, radius: 150, value: 7302, type: optimal, source: "Pereira et al. (2010)"}
algorithms: [milp, greedy, lazy_greedy, local_search, genetic, random]
params:                         # opcional, por algoritmo
  milp: {time_limit: 300}
  local_search: {time_limit: 60}
  genetic: {population_size: 50, generations: 200, crossover_prob: 0.4, mutation_prob: 0.1}
output_dir: results/nombre
```

## Convenciones

- Cada corrida guarda una copia de su configuración en su carpeta de resultados, y cada fila del CSV lleva el **hash** de esa configuración (`config_hash`).
- Para variar un experimento, se copia el YAML con otro nombre; no se edita uno que ya produjo resultados citados en la [bitácora](../bitacora/README.md).
