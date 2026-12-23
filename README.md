# MCLP-problem

Investigación exploratoria sobre **modelos de atención aplicados al Problema de Localización de Máxima Cobertura (MCLP)**.

> **Estado:** fase 1 (repositorio base). Ya existe la infraestructura verificada: instancias, evaluación independiente del objetivo y las restricciones, generación sintética reproducible, registro de resultados y pruebas automáticas. Los algoritmos de investigación empiezan en la fase 2.

## Objetivo

Evaluar si los modelos de atención (redes *encoder–decoder* entrenadas con aprendizaje por refuerzo) aportan valor real al MCLP cuando se combinan con métodos clásicos de optimización, en lugar de usarse solos. Las dos direcciones elegidas son:

1. **Atención + mejora / búsqueda local:** la red construye una solución y luego guía intercambios o ciclos de destruir y reparar.
2. **Atención para podar + solver exacto:** la red descarta sitios candidatos poco prometedores y un solver exacto (HiGHS) resuelve el problema reducido.

Ambas se compararán contra un solver exacto, heurísticas clásicas fuertes y reimplementaciones de los modelos neuronales publicados (Attention Model y ReCovNet). El detalle está en el [plan de investigación](docs/plan-de-investigacion.md).

## Inicio rápido

```bash
uv sync                                    # instala el entorno (ver docs/entorno.md)
uv run pytest                              # pruebas automáticas
uv run python experiments/smoke_test.py    # prueba rápida de toda la tubería
```

Instrucciones completas para Windows, GPU y pip en [docs/entorno.md](docs/entorno.md).

## Ruta de lectura recomendada

**Para entender la investigación:**

1. [Plan de investigación](docs/plan-de-investigacion.md): objetivo, preguntas, alcance y fases.
2. [Registro de decisiones](docs/decisiones.md): qué se decidió, qué alternativas había y por qué.
3. [Bitácora](bitacora/README.md): avances fechados.
4. [Estado del arte](docs/estado-del-arte.md), [datos e instancias](docs/datos.md) y [reproducción de ReCovNet](docs/reproduccion-recovnet.md).

**Para entender el código:**

1. [`src/mclp/instance.py`](src/mclp/instance.py): qué es una instancia (la formulación está en su encabezado).
2. [`src/mclp/evaluation.py`](src/mclp/evaluation.py): cómo se calcula el objetivo y se verifican las restricciones.
3. [`tests/conftest.py`](tests/conftest.py) y [`tests/test_evaluation.py`](tests/test_evaluation.py): ejemplo resuelto a mano.
4. [`src/mclp/generators.py`](src/mclp/generators.py): instancias sintéticas y separación de semillas.
5. [`experiments/smoke_test.py`](experiments/smoke_test.py): cómo se arma un experimento completo.

## Estructura

```
MCLP-problem/
├── README.md              ← este índice
├── pyproject.toml         ← dependencias y configuración de herramientas
├── requirements.txt       ← versiones fijadas (núcleo + desarrollo)
├── .github/workflows/     ← CI: ruff + pytest + prueba rápida en cada PR
├── bitacora/              ← entradas fechadas de avance
├── configs/               ← configuraciones YAML de experimentos
├── docs/                  ← plan, decisiones, estado del arte, datos, entorno
├── experiments/           ← scripts ejecutables
├── results/               ← salidas de experimentos (CSV, configuración, entorno)
├── src/mclp/              ← paquete: instancias, evaluación, generadores, algoritmos
└── tests/                 ← pruebas automáticas
```

Cada carpeta tiene su propio README: [bitacora](bitacora/README.md) · [configs](configs/README.md) · [docs](docs/README.md) · [experiments](experiments/README.md) · [results](results/README.md) · [src](src/README.md) · [tests](tests/README.md).

## Problema en una línea

Elegir *p* sitios entre *m* candidatos para maximizar la demanda ponderada que queda a una distancia o tiempo máximo *S* de al menos un sitio abierto (Church y ReVelle, 1974).

## Licencia

Pendiente de definir (ver [decisión D-09](docs/decisiones.md)). Hasta entonces, el contenido no tiene licencia abierta.
