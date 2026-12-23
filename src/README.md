# src/

[← Volver al índice](../README.md)

Código fuente del paquete `mclp`. Todo lo que se reutiliza entre experimentos vive aquí; los scripts que se ejecutan están en [`experiments/`](../experiments/README.md).

## Módulos

| Archivo | Qué contiene | Elemento de la formulación |
|---|---|---|
| [`mclp/instance.py`](mclp/instance.py) | `MCLPInstance`: pesos *a_i*, matriz de cobertura, *p*, coordenadas opcionales; guardar y cargar `.npz` | Parámetros *a_i*, *N_i*, *p* |
| [`mclp/evaluation.py`](mclp/evaluation.py) | `objective`, `check_feasibility`, `evaluate`: evaluación **independiente** de cualquier solución | Función objetivo y restricciones |
| [`mclp/generators.py`](mclp/generators.py) | Instancias sintéticas uniformes; semillas separadas para train / val / test | Datos de entrada |
| [`mclp/results.py`](mclp/results.py) | `ResultRecord`, cálculo de brecha, exportación a CSV | Métricas |
| [`mclp/config.py`](mclp/config.py) | Lectura de YAML y huella (hash) de la configuración | Trazabilidad |
| [`mclp/algorithms/`](mclp/algorithms/__init__.py) | Algoritmos de solución con salida común `SolverOutput` | Métodos |
| [`mclp/utils/`](mclp/utils/__init__.py) | Semillas, registro del entorno, temporizador | Reproducibilidad |

### Algoritmos disponibles

| Archivo | Algoritmo | Origen | Uso |
|---|---|---|---|
| [`brute_force.py`](mclp/algorithms/brute_force.py) | Enumeración completa de C(m, p) combinaciones | Propio | Óptimo de referencia en instancias diminutas, para validar otros métodos |
| [`random_baseline.py`](mclp/algorithms/random_baseline.py) | *p* sitios al azar | Propio | Piso de comparación |

En la fase 2 se agregan MILP (HiGHS), *Greedy*, *Lazy Greedy*, búsqueda local y algoritmo genético.

## Convenciones

- Los sitios se indexan desde 0. Una solución es la lista de sitios abiertos.
- Ningún resultado usa el valor objetivo declarado por un algoritmo: siempre se recalcula con `mclp.evaluation.evaluate`.
- Identificadores en inglés; comentarios y documentación en español.

## Relación con otras carpetas

- Las pruebas de cada módulo están en [`tests/`](../tests/README.md).
- Los parámetros de cada corrida vienen de [`configs/`](../configs/README.md).
