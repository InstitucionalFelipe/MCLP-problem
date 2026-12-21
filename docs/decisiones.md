# Registro de decisiones

[← Volver al índice](../README.md)

Cada decisión tiene un identificador para poder citarla desde la [bitácora](../bitacora/README.md) y el código. Una decisión se puede revisar: en ese caso se agrega una nueva fila que la reemplaza, y la anterior queda marcada como *reemplazada*.

| ID | Fecha | Decisión | Alternativas consideradas | Motivo | Estado |
|---|---|---|---|---|---|
| D-01 | 2026-12-21 | Proyecto de tipo **exploratorio (curso)** | Tesis de magíster, doctorado, paper | Definido por el investigador | Vigente |
| D-02 | 2026-12-21 | Direcciones de contribución: **atención + mejora/búsqueda local** y **atención para podar + solver exacto** | Mejor entrenamiento (POMO, LEHD); variantes del MCLP | Son los huecos más claros de la literatura y no dependen de que la red gane sola | Vigente |
| D-03 | 2026-12-21 | Solver exacto: **HiGHS** | Gurobi (comercial), soportar ambos | Sin licencia de Gurobi; HiGHS es abierto y suficiente para instancias medianas | Vigente |
| D-04 | 2026-12-21 | Modelos neuronales en **PyTorch propio**, simple y legible | RL4CO | Facilita entender y modificar cada línea, prioridad en un proyecto exploratorio | Vigente |
| D-05 | 2026-12-21 | Entrenamiento en la **GPU NVIDIA del investigador**; el entorno de desarrollo (2 núcleos, sin GPU) solo para pruebas pequeñas | Entrenar en CPU, Colab, clúster | Entrenar a la escala de los papers en CPU tomaría días | Vigente (falta modelo de GPU y sistema operativo) |
| D-06 | 2026-12-21 | Instancias: **sintéticas** desde el inicio + **benchmark de Wang y Zhou (2025)** en la fase 2 (SJC, GR, Beasley para validar; BDS para escala grande) | Kings / San Francisco / Bronx; caso Santiago desde el inicio | Todo es generable o público; cubre entrenamiento y evaluación comparable. Ver [datos](datos.md) | Vigente |
| D-07 | 2026-12-21 | **Kings / San Francisco / Bronx** quedan pospuestas | Incluirlas desde el inicio | Su disponibilidad pública no está verificada | Vigente |
| D-08 | 2026-12-21 | **Caso real de Santiago** como fase 5 opcional; caso recomendado: urgencia primaria (SAPU/SAR) con población del Censo 2024 | Carteles al estilo ReCovNet, bomberos, CESFAM a pie | Todos los datos son oficiales y abiertos; no hay datos abiertos de tráfico para el caso de carteles | Vigente |
| D-09 | 2026-12-21 | **Licencia del repositorio: pendiente** | MIT, Apache-2.0, GPL-3.0; CC BY 4.0 para documentación | Debe decidirla el investigador | Abierta |
| D-10 | 2026-12-21 | Los datos de terceros **no se versionan** en el repo; se incluyen scripts de descarga | Copiar los datos al repo | El benchmark de Wang y Zhou es CC BY-NC-SA 4.0 y OSM es ODbL; mezclar licencias en un repo público es problemático | Vigente |
| D-11 | 2026-12-21 | La reproducción de ReCovNet es **parcial y documentada** (ver [reproducción](reproduccion-recovnet.md)) | Intentar una réplica exacta | No hay código, pesos ni datos reales públicos, y el paper omite detalles de arquitectura y entrenamiento | Vigente |
| D-12 | 2026-12-21 | Bitácora en **markdown dentro del repo**, una entrada por sesión | Claude Doc, GitHub Issues | Queda versionada junto al código y enlazada a commits | Vigente |
