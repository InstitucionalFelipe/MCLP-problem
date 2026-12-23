# tests/

[← Volver al índice](../README.md)

Pruebas automáticas con `pytest`. Corren en cada pull request mediante GitHub Actions ([`.github/workflows/ci.yml`](../.github/workflows/ci.yml)).

```bash
uv run pytest
```

| Archivo | Qué verifica |
|---|---|
| [`conftest.py`](conftest.py) | Instancia de juguete con óptimos calculados a mano (A..E, 3 sitios) |
| [`test_instance.py`](test_instance.py) | Cobertura por distancia (incluido el borde `d = S`), validación de entradas, guardar y cargar |
| [`test_evaluation.py`](test_evaluation.py) | Objetivo con valores conocidos, sin doble conteo por solapamiento, cada tipo de infactibilidad, equivalencia con la definición del MILP |
| [`test_algorithms.py`](test_algorithms.py) | Fuerza bruta encuentra los óptimos conocidos y domina a 300 soluciones aleatorias; aleatorio es factible y reproducible |
| [`test_generators.py`](test_generators.py) | Misma semilla, mismas instancias; train / val / test sin instancias compartidas; regeneración individual |
| [`test_results_and_pipeline.py`](test_results_and_pipeline.py) | Brecha, columnas obligatorias del CSV, hash de configuración y la prueba rápida completa |
| [`test_phase2_algorithms.py`](test_phase2_algorithms.py) | MILP = fuerza bruta en 12 instancias; *lazy greedy* idéntico al *greedy*; garantía 1 − 1/e; la búsqueda local escapa de la trampa del *greedy* y entrega un óptimo local verificado por enumeración; genético factible, reproducible y elitista |
| [`test_datasets_and_presolve.py`](test_datasets_and_presolve.py) | Los cuatro formatos del benchmark con archivos de juguete; distancia geográfica; *presolve* no cambia el objetivo de ninguna solución; **reproduce 4 óptimos publicados de SJC** (se omite si el benchmark no está descargado; en CI se descarga) |

## Instancia de juguete

| Sitio | Cubre | Demanda |
|---|---|---|
| 0 | A, B | 180 |
| 1 | B, C, D | 190 |
| 2 | C, D, E | 150 |

Demandas: A = 100, B = 80, C = 60, D = 50, E = 40. Con *p* = 2 el óptimo es {0, 2} = 330; un *greedy* elegiría primero el sitio 1 y terminaría en 290. Esa propiedad servirá en la fase 2 para probar que el *greedy* se implementa tal cual (y no "por casualidad" óptimo).
