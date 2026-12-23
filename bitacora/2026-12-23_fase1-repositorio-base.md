# 2026-12-23 — Fase 1: repositorio base

**Fase:** 1 · **Rama:** `fase-1/repositorio-base` (integrar mediante pull request)

[← Volver a la bitácora](README.md) · [Entrada anterior](2026-12-21_inicio.md)

## Qué se hizo

- **Decisiones de entorno y convenciones** (D-13 a D-21 en el [registro](../docs/decisiones.md)). Las de entorno, controles y flujo git las delegó el investigador; se tomaron las opciones recomendadas y quedan marcadas como supuestos.
- **Equipo de entrenamiento identificado:** se revisó el Panel de control de NVIDIA del equipo del investigador: GeForce RTX 5060 Laptop GPU, controlador 610.74, Windows. La memoria (8 GB según la especificación pública) no se pudo leer y queda por confirmar con `nvidia-smi`.
- **Paquete `mclp`** en `src/`:
  - `instance.py`: instancia con pesos, matriz de cobertura booleana y *p*; cobertura por distancia euclidiana `d ≤ S`; guardar y cargar `.npz`; validación de entradas.
  - `evaluation.py`: objetivo y verificación de restricciones **independientes del algoritmo** (D-19).
  - `generators.py`: instancias uniformes con semilla por instancia y separación train / val / test (D-20).
  - `results.py`: registro por instancia con todas las columnas exigidas y exportación a CSV.
  - `config.py`, `utils/`: YAML con hash, semillas globales, registro del entorno y temporizador.
  - `algorithms/`: fuerza bruta (óptimo para validar) y aleatorio (piso). Ambos son herramientas propias, no métodos de investigación.
- **Prueba rápida** `experiments/smoke_test.py` + `configs/smoke.yaml`: toda la tubería en segundos.
- **Pruebas automáticas** (`tests/`, 48 pruebas), **CI** en GitHub Actions (ruff + pytest + prueba rápida en Python 3.10 y 3.12) y `requirements.txt` con versiones fijadas.
- **Documentación:** README por carpeta, [entorno e instalación](../docs/entorno.md) y README principal actualizado con la ruta de lectura del código.

## Decisiones

- D-13 uv · D-14 RTX 5060 + PyTorch CUDA 12.8 · D-15 YAML · D-16 CSV · D-17 Actions + ruff · D-18 rama + PR · D-19 evaluación independiente · D-20 semillas por instancia · D-21 Python 3.10–3.13.
- D-09 (licencia) sigue **abierta**: es una decisión legal del autor y no se toma por defecto.

## Resultados

Ejecutados en el entorno de desarrollo (Linux, Python 3.13, 2 núcleos de CPU, sin GPU):

- `pytest`: **48 pruebas aprobadas**.
- `ruff format --check` y `ruff check` con la versión fijada (0.17.8): sin observaciones.
- Prueba rápida (`configs/smoke.yaml`, semilla 1234, 5 instancias de 30 puntos y 12 sitios, *p* = 3, radio 0,2):

| Instancia | Óptimo (fuerza bruta) | Aleatorio | Brecha del aleatorio |
|---|---|---|---|
| test_00000 | 829 | 651 | 21,47 % |
| test_00001 | 752 | 364 | 51,60 % |
| test_00002 | 728 | 384 | 47,25 % |
| test_00003 | 676 | 404 | 40,24 % |
| test_00004 | 610 | 288 | 52,79 % |

Todas las soluciones resultaron factibles. Son números de verificación de la tubería, no resultados de investigación. Las salidas de la prueba rápida no se versionan; se regeneran con el mismo comando.

## Problemas y dudas abiertas

- [ ] **CI sin verificar:** el flujo de GitHub Actions no se pudo ejecutar desde el entorno de desarrollo; se verá en el pull request.
- [ ] **`uv.lock` pendiente:** el entorno de desarrollo no tiene acceso al índice de PyTorch. Generarlo en el equipo del investigador con `uv lock` y versionarlo.
- [ ] **Memoria de la GPU por confirmar** con `nvidia-smi`.
- [ ] **Licencia (D-09)** por decidir.
- [ ] Para la fase 3 conviene trabajar desde VS Code con la extensión de Claude Code, para tener una terminal en el equipo de entrenamiento.

## Próximos pasos (fase 2)

- [ ] Script de descarga del benchmark de Wang y Zhou (sin versionar los datos, D-10) y lector de su formato.
- [ ] MILP con HiGHS, validado contra la fuerza bruta en instancias pequeñas.
- [ ] *Greedy*, *Lazy Greedy* (verificando el caso 290 vs. 330 de la instancia de juguete), búsqueda local por intercambio y algoritmo genético.
- [ ] Matriz de cobertura dispersa para instancias grandes (BDS).
- [ ] Primer experimento comparativo con CSV versionado.
