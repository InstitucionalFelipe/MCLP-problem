# Registro de decisiones

[← Volver al índice](../README.md)

Cada decisión tiene un identificador para poder citarla desde la [bitácora](../bitacora/README.md) y el código. Una decisión se puede revisar: en ese caso se agrega una nueva fila que la reemplaza, y la anterior queda marcada como *reemplazada*.

| ID | Fecha | Decisión | Alternativas consideradas | Motivo | Estado |
|---|---|---|---|---|---|
| D-01 | 2026-12-21 | Proyecto de tipo **exploratorio (curso)** | Tesis de magíster, doctorado, paper | Definido por el investigador | Vigente |
| D-02 | 2026-12-21 | Direcciones de contribución: **atención + mejora/búsqueda local** y **atención para podar + solver exacto** | Mejor entrenamiento (POMO, LEHD); variantes del MCLP | Son los huecos más claros de la literatura y no dependen de que la red gane sola | Vigente |
| D-03 | 2026-12-21 | Solver exacto: **HiGHS** | Gurobi (comercial), soportar ambos | Sin licencia de Gurobi; HiGHS es abierto y suficiente para instancias medianas | Vigente |
| D-04 | 2026-12-21 | Modelos neuronales en **PyTorch propio**, simple y legible | RL4CO | Facilita entender y modificar cada línea, prioridad en un proyecto exploratorio | Vigente |
| D-05 | 2026-12-21 | Entrenamiento en la **GPU NVIDIA del investigador**; el entorno de desarrollo (2 núcleos, sin GPU) solo para pruebas pequeñas | Entrenar en CPU, Colab, clúster | Entrenar a la escala de los papers en CPU tomaría días | Vigente (equipo definido en D-14) |
| D-06 | 2026-12-21 | Instancias: **sintéticas** desde el inicio + **benchmark de Wang y Zhou (2025)** en la fase 2 (SJC, GR, Beasley para validar; BDS para escala grande) | Kings / San Francisco / Bronx; caso Santiago desde el inicio | Todo es generable o público; cubre entrenamiento y evaluación comparable. Ver [datos](datos.md) | Vigente |
| D-07 | 2026-12-21 | **Kings / San Francisco / Bronx** quedan pospuestas | Incluirlas desde el inicio | Su disponibilidad pública no está verificada | Reemplazada por D-22 |
| D-08 | 2026-12-21 | **Caso real de Santiago** como fase 5 opcional; caso recomendado: urgencia primaria (SAPU/SAR) con población del Censo 2024 | Carteles al estilo ReCovNet, bomberos, CESFAM a pie | Todos los datos son oficiales y abiertos; no hay datos abiertos de tráfico para el caso de carteles | Vigente |
| D-09 | 2026-12-21 | **Licencia del repositorio: pendiente** | MIT, Apache-2.0, GPL-3.0; CC BY 4.0 para documentación | Debe decidirla el investigador; el 2026-12-23 la elección se delegó, pero una licencia es una decisión legal del autor y se mantiene abierta | Abierta |
| D-10 | 2026-12-21 | Los datos de terceros **no se versionan** en el repo; se incluyen scripts de descarga | Copiar los datos al repo | El benchmark de Wang y Zhou es CC BY-NC-SA 4.0 y OSM es ODbL; mezclar licencias en un repo público es problemático | Vigente |
| D-11 | 2026-12-21 | La reproducción de ReCovNet es **parcial y documentada** (ver [reproducción](reproduccion-recovnet.md)) | Intentar una réplica exacta | No hay código, pesos ni datos reales públicos, y el paper omite detalles de arquitectura y entrenamiento | Vigente |
| D-12 | 2026-12-21 | Bitácora en **markdown dentro del repo**, una entrada por sesión | Claude Doc, GitHub Issues | Queda versionada junto al código y enlazada a commits | Vigente |
| D-13 | 2026-12-23 | Entorno con **uv**, más `requirements.txt` fijado para usar pip | venv + pip, conda | Supuesto (el investigador delegó la elección): rápido, multiplataforma y con versiones exactas | Vigente |
| D-14 | 2026-12-23 | Equipo de entrenamiento: **RTX 5060 Laptop GPU, Windows**; PyTorch desde el índice **CUDA 12.8** | Versiones de PyTorch con CUDA anterior | Blackwell (serie RTX 50) requiere CUDA ≥ 12.8. Completa D-05 | Vigente (memoria por confirmar con `nvidia-smi`) |
| D-15 | 2026-12-23 | Configuraciones en **YAML** | Dataclasses, Hydra | Elegido por el investigador | Vigente |
| D-16 | 2026-12-23 | Seguimiento: **solo CSV + gráficos propios** | TensorBoard, Weights & Biases | Elegido por el investigador; sin dependencias externas | Vigente |
| D-17 | 2026-12-23 | Controles: **GitHub Actions (pytest + prueba rápida) + ruff**; sin mypy por ahora | mypy | Supuesto (el investigador delegó la elección): máximo beneficio con mínima fricción | Vigente |
| D-18 | 2026-12-23 | Flujo git: **rama + pull request** | Commits directos a `main` | Supuesto: el investigador revisa cada bloque antes de integrarlo | Vigente |
| D-19 | 2026-12-23 | **Evaluación independiente**: todo objetivo y factibilidad se recalcula con `mclp.evaluation.evaluate`, nunca se toma el valor que declara el algoritmo | Confiar en el valor del algoritmo | Evita resultados erróneos por errores de implementación | Vigente |
| D-20 | 2026-12-23 | Semillas por instancia con `SeedSequence([semilla, conjunto, índice])` | Un único generador secuencial | Separa train / val / test sin contaminación y permite regenerar una instancia sola | Vigente |
| D-21 | 2026-12-23 | Python **3.10 a 3.13**; CI prueba 3.10 y 3.12 | Una sola versión | Compatibilidad con PyTorch y con el equipo del investigador | Vigente |
| D-22 | 2026-12-23 | Kings / San Francisco / Bronx / Manhattan **se incluyen**: vienen en el conjunto Máximo del benchmark de Wang y Zhou. Reemplaza a D-07 | Mantenerlas pospuestas | Disponibilidad verificada al descargar el benchmark | Vigente |
| D-23 | 2026-12-23 | Lectores fieles a `ReadingFile.cs` de Wang y Zhou, con tres diferencias documentadas: caminos mínimos reales en grafos (no Floyd–Warshall con 999), BDS sin agregación previa, arcocoseno recortado | Copiar el código original tal cual | Las diferencias no cambian los resultados en los radios usados y evitan artefactos | Vigente |
| D-24 | 2026-12-23 | MILP con *y_i* **continuas** en [0, 1] y `mip_rel_gap = 0` | *y_i* binarias como en el paper; brecha por defecto 1e-4 | Mismo óptimo (probado en tests) con menos enteras; brecha 0 para que "óptimo" signifique óptimo | Vigente |
| D-25 | 2026-12-23 | Referencia para la brecha, en orden: valor publicado → óptimo probado por HiGHS → cota superior de HiGHS | Usar siempre el MILP | Comparabilidad con la literatura y honestidad cuando no hay óptimo | Vigente |
| D-26 | 2026-12-23 | Valores publicados de referencia: SJC de **Pereira, Lorena y Senne (2010)**; Bronx / San Francisco / Kings: BKS de **AILS-PR** según **Zhang y Chen (2026)** | Fijar p y radio propios | Permiten validar contra resultados externos | Vigente |
| D-27 | 2026-12-23 | Búsqueda local: intercambio de un sitio, *best improvement*, desde el *greedy* | *First improvement*; arranque aleatorio | Determinista y estándar (Teitz y Bart) | Vigente |
| D-28 | 2026-12-23 | Genético: parámetros de ReCovNet (50, 200, 0,4, 0,1) con **operadores propios** (unión de padres, mutación por reemplazo, torneo binario, elitismo 1) | Otros operadores | El paper no describe los operadores; los elegidos mantienen factibilidad sin reparación | Vigente |
| D-29 | 2026-12-23 | *Presolve* exacto disponible (puntos no cubribles y filas duplicadas) pero **no se aplica por defecto** en los experimentos | Aplicarlo siempre | Mantener los tiempos comparables con la formulación original; se usará en la dirección de poda | Vigente |
