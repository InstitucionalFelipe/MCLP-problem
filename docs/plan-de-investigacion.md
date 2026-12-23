# Plan de investigación

[← Volver al índice](../README.md)

## Contexto

El MCLP (Church y ReVelle, 1974) busca ubicar *p* instalaciones para maximizar la demanda cubierta dentro de un estándar de servicio *S*. Desde 2023, un grupo de investigación (Shaohua Wang y colaboradores) ha propuesto resolverlo con modelos de atención entrenados por refuerzo: DeepMCLP (2023), ReCovNet (2024), SpoNet (2024) y DeepGridMCLP (2025).

Esos trabajos comparten tres debilidades que motivan esta investigación:

1. **Se comparan contra rivales débiles:** Gurobi sin límite de tiempo en instancias que resuelve en segundos, y un algoritmo genético básico. Nunca contra heurísticas fuertes del MCLP (*Lazy Greedy*, Iterated Greedy, AILS-PR, entropía cruzada).
2. **Usan instancias pequeñas** (hasta ~1.100 nodos), donde el solver exacto es perfectamente viable.
3. **Son solo constructivos:** la red elige los *p* sitios y termina, sin búsqueda posterior.

Además, un benchmark independiente (Liang y Yang, PVLDB 2024) encontró que en problemas de máxima cobertura un *Lazy Greedy* supera a todos los métodos de refuerzo profundo evaluados.

## Pregunta de investigación

> ¿En qué condiciones un modelo de atención, **combinado con un método de optimización clásico**, mejora la relación calidad–tiempo frente al solver exacto y a las heurísticas fuertes en el MCLP?

Preguntas específicas:

- **P1.** ¿Qué tan lejos quedan los modelos de atención publicados (AM, ReCovNet) de *Lazy Greedy* y de búsqueda local cuando se comparan con el mismo presupuesto de tiempo?
- **P2.** ¿Puede un modelo de atención usado como **operador de mejora** (intercambios o destruir/reparar) superar a la búsqueda local sin aprendizaje?
- **P3.** ¿Puede un modelo de atención **podar sitios candidatos** de modo que el solver exacto resuelva instancias grandes más rápido sin perder calidad apreciable?
- **P4.** ¿Cómo generalizan estos modelos a instancias más grandes o a geografías no vistas (por ejemplo, Santiago)?

## Alcance

- **Tipo de proyecto:** exploratorio (curso). Se prioriza la claridad, la reproducibilidad y conclusiones honestas por sobre la exhaustividad.
- **Problema:** MCLP clásico (número fijo de instalaciones, cobertura binaria). Las variantes (MEXCLP, cobertura gradual) quedan fuera del alcance inicial.
- **Solver exacto:** HiGHS (abierto). No se usa Gurobi.
- **Modelos neuronales:** PyTorch propio, simple y legible.
- **Cómputo:** CPU del entorno de desarrollo para pruebas; GPU NVIDIA del investigador para entrenamiento.

## Fases

| Fase | Objetivo | Entregable | Estado |
|---|---|---|---|
| **0. Definición** | Fijar objetivo, alcance y decisiones iniciales | Este plan, [registro de decisiones](decisiones.md), [bitácora](../bitacora/README.md) | Completa |
| **1. Repositorio base** | Estructura de código, entorno reproducible, pruebas automáticas, convenciones | `src/`, `configs/`, `tests/`, `requirements.txt`, comando de prueba rápida | En revisión (PR) |
| **2. Núcleo de evaluación** | Formulación MCLP, evaluador de objetivo y factibilidad, generador de instancias, MILP con HiGHS, *Greedy*, *Lazy Greedy*, búsqueda local por intercambio, algoritmo genético | Código probado con instancias de solución conocida + primeros resultados en CSV | Pendiente |
| **3. Líneas base neuronales** | Attention Model (Kool et al.) y reimplementación documentada de ReCovNet | Modelos entrenados, checkpoints, [tabla de fidelidad](reproduccion-recovnet.md) | Pendiente |
| **4. Contribución propia** | Atención + mejora (P2) y atención + poda + exacto (P3) | Métodos nuevos comparados contra todas las líneas base | Pendiente |
| **5. Experimentos y caso aplicado** | Benchmark riguroso en instancias grandes + caso real de Santiago (opcional) | Resultados, figuras, informe final | Pendiente |

## Protocolo experimental previsto

- **Mismas instancias para todos los algoritmos**, con semilla registrada.
- **Comparación con presupuesto de tiempo igual**, además de la comparación sin límite.
- **Métricas por instancia:** valor objetivo, factibilidad verificada, tiempo, referencia (óptimo o mejor cota conocida) y brecha porcentual.
- **Separación estricta entre entrenamiento, validación y prueba.** En instancias geográficas, la separación es espacial (zonas distintas).
- **Tiempo de entrenamiento reportado** aparte del tiempo de inferencia.
- **Resultados exportados a CSV** y trazables hasta su configuración y commit.

## Criterios de éxito

El proyecto es útil aunque los modelos de atención no ganen. Se considera exitoso si:

1. Existe una base de evaluación verificada que cualquier método futuro puede usar.
2. Las preguntas P1–P3 quedan respondidas con evidencia, sea positiva o negativa.
3. Las diferencias respecto a los papers publicados quedan documentadas.
