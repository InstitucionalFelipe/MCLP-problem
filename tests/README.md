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

## Instancia de juguete

| Sitio | Cubre | Demanda |
|---|---|---|
| 0 | A, B | 180 |
| 1 | B, C, D | 190 |
| 2 | C, D, E | 150 |

Demandas: A = 100, B = 80, C = 60, D = 50, E = 40. Con *p* = 2 el óptimo es {0, 2} = 330; un *greedy* elegiría primero el sitio 1 y terminaría en 290. Esa propiedad servirá en la fase 2 para probar que el *greedy* se implementa tal cual (y no "por casualidad" óptimo).
