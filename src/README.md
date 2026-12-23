# src/

[← Volver al índice](../README.md)

Código fuente del paquete `mclp`. Todo lo que se reutiliza entre experimentos vive aquí; los scripts que se ejecutan están en [`experiments/`](../experiments/README.md).

## Módulos

| Archivo | Qué contiene | Elemento de la formulación |
|---|---|---|
| [`mclp/instance.py`](mclp/instance.py) | `MCLPInstance`: pesos *a_i*, matriz de cobertura, *p*; cobertura euclidiana o geográfica calculada por bloques; versión dispersa (`coverage_csc`); guardar y cargar `.npz` | Parámetros *a_i*, *N_i*, *p* |
| [`mclp/evaluation.py`](mclp/evaluation.py) | `objective`, `check_feasibility`, `evaluate`: evaluación **independiente** de cualquier solución | Función objetivo y restricciones |
| [`mclp/generators.py`](mclp/generators.py) | Instancias sintéticas uniformes; semillas separadas para train / val / test | Datos de entrada |
| [`mclp/datasets/wang_zhou.py`](mclp/datasets/wang_zhou.py) | Lectores de los cuatro formatos del benchmark de Wang y Zhou (coordenadas, geográfico, grafo, BDS) | Datos de entrada |
| [`mclp/presolve.py`](mclp/presolve.py) | Reducción exacta: elimina puntos no cubribles y fusiona filas de cobertura idénticas | Reformulación equivalente |
| [`mclp/results.py`](mclp/results.py) | `ResultRecord`, cálculo de brecha, exportación a CSV | Métricas |
| [`mclp/config.py`](mclp/config.py) | Lectura de YAML y huella (hash) de la configuración | Trazabilidad |
| [`mclp/algorithms/`](mclp/algorithms/__init__.py) | Algoritmos de solución con salida común `SolverOutput` | Métodos |
| [`mclp/utils/`](mclp/utils/__init__.py) | Semillas, registro del entorno, temporizador | Reproducibilidad |

## Algoritmos

| Archivo | Algoritmo | Origen | Uso en la investigación |
|---|---|---|---|
| [`milp.py`](mclp/algorithms/milp.py) | Formulación de Church y ReVelle resuelta con HiGHS; con límite de tiempo entrega cota superior | Paper (ec. 1–5 de ReCovNet), solver abierto en vez de Gurobi | Óptimo o cota de referencia |
| [`greedy.py`](mclp/algorithms/greedy.py) | *Greedy adding* y *Lazy greedy* (misma solución, menos cálculos) | Nemhauser et al. (1978); Minoux (1978) | Línea base fuerte con garantía 1 − 1/e |
| [`local_search.py`](mclp/algorithms/local_search.py) | Intercambio de un sitio, *best improvement*, desde el *greedy* | Teitz y Bart (1968) | Línea base de mejora; punto de partida de la dirección "atención + mejora" |
| [`genetic.py`](mclp/algorithms/genetic.py) | Genético con parámetros de ReCovNet y operadores propios | ReCovNet (parámetros) + diseño propio (operadores) | Línea base del paper |
| [`brute_force.py`](mclp/algorithms/brute_force.py) | Enumeración completa de C(m, p) combinaciones | Propio | Validar otros métodos en instancias diminutas |
| [`random_baseline.py`](mclp/algorithms/random_baseline.py) | *p* sitios al azar | Propio | Piso de comparación |

## Convenciones

- Los sitios se indexan desde 0. Una solución es la lista de sitios abiertos.
- Ningún resultado usa el valor objetivo declarado por un algoritmo: siempre se recalcula con `mclp.evaluation.evaluate`.
- Las operaciones de cobertura dentro de los algoritmos usan la matriz dispersa `instance.coverage_csc`.
- Identificadores en inglés; comentarios y documentación en español.

## Relación con otras carpetas

- Las pruebas de cada módulo están en [`tests/`](../tests/README.md).
- Los parámetros de cada corrida vienen de [`configs/`](../configs/README.md).
- Los datos externos se descargan en `data/external/` (no versionado; ver [`docs/datos.md`](../docs/datos.md)).
