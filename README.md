# MCLP-problem

Investigación exploratoria sobre **modelos de atención aplicados al Problema de Localización de Máxima Cobertura (MCLP)**.

> **Estado:** fase 0 (definición). Todavía no hay código: este repositorio contiene por ahora el plan de investigación, las decisiones tomadas y la bitácora de avances.

## Objetivo

Evaluar si los modelos de atención (redes *encoder–decoder* entrenadas con aprendizaje por refuerzo) aportan valor real al MCLP cuando se combinan con métodos clásicos de optimización, en lugar de usarse solos. Las dos direcciones elegidas son:

1. **Atención + mejora / búsqueda local:** la red construye una solución y luego guía intercambios o ciclos de destruir y reparar.
2. **Atención para podar + solver exacto:** la red descarta sitios candidatos poco prometedores y un solver exacto (HiGHS) resuelve el problema reducido.

Ambas se compararán contra un solver exacto, heurísticas clásicas fuertes y reimplementaciones de los modelos neuronales publicados (Attention Model y ReCovNet). El detalle está en el [plan de investigación](docs/plan-de-investigacion.md).

## Ruta de lectura recomendada

1. [Plan de investigación](docs/plan-de-investigacion.md): objetivo, preguntas, alcance y fases.
2. [Registro de decisiones](docs/decisiones.md): qué se decidió, qué alternativas había y por qué.
3. [Bitácora](bitacora/README.md): avances fechados, empezando por la [entrada de inicio](bitacora/2026-12-21_inicio.md).
4. [Estado del arte](docs/estado-del-arte.md): trabajos relevantes y qué aporta cada uno.
5. [Datos e instancias](docs/datos.md): fuentes, licencias y factibilidad.
6. [Reproducción de ReCovNet](docs/reproduccion-recovnet.md): qué se puede y qué no se puede replicar del paper base.

## Estructura

```
MCLP-problem/
├── README.md            ← este índice
├── bitacora/            ← entradas fechadas de avance (una por sesión de trabajo)
└── docs/                ← plan, decisiones, estado del arte, datos, reproducción
```

La estructura de código (`src/`, `configs/`, `experiments/`, `tests/`, `results/`) se agregará en la fase 1, como se describe en el [plan](docs/plan-de-investigacion.md#fases).

## Problema en una línea

Elegir *p* sitios entre *J* candidatos para maximizar la demanda ponderada que queda a una distancia o tiempo máximo *S* de al menos un sitio abierto (Church y ReVelle, 1974).

## Licencia

Pendiente de definir (ver [decisión D-09](docs/decisiones.md)). Hasta entonces, el contenido no tiene licencia abierta.
