# 2026-12-23 — Fase 2: núcleo de evaluación

**Fase:** 2 · **Rama:** `fase-2/nucleo-evaluacion` · **Código de las corridas:** commit `b91edbf` (registrado en cada fila de los CSV)

[← Volver a la bitácora](README.md) · [Entrada anterior](2026-12-23_fase1-repositorio-base.md)

## Qué se hizo

- **Cierre de la fase 1:** el PR #1 pasó los controles de GitHub Actions en Python 3.10 y 3.12 y se integró a `main`.
- **Benchmark de Wang y Zhou:** script de descarga (sin versionar los datos) y lectores para los cuatro formatos (coordenadas, geográfico, grafo y BDS), fieles a `ReadingFile.cs` del código original salvo tres diferencias documentadas ([D-23](../docs/decisiones.md)).
- **Hallazgo:** el benchmark incluye **Kings, San Francisco, Bronx y Manhattan** (conjunto Máximo). D-07 queda reemplazada por D-22.
- **Algoritmos:** MILP con HiGHS (con cota superior cuando se agota el tiempo), *greedy*, *lazy greedy*, búsqueda local por intercambio y genético con los parámetros de ReCovNet y operadores propios.
- **Presolve exacto** (no aplicado por defecto, [D-29](../docs/decisiones.md)).
- **Ejecutor de experimentos** con elección de referencia (publicada → óptimo HiGHS → cota HiGHS) y verificación de que ninguna heurística supere un óptimo.
- **Resumen automático** (`summary.md` y `gap_vs_time.png`) por corrida.
- **Pruebas:** de 48 a **137**, incluida la reproducción de óptimos publicados. CI ahora descarga el benchmark para ejecutarlas.

## Trazabilidad

Las tres corridas usan el código del commit `b91edbf`. Las de SJC y Máximo quedaron marcadas `b91edbf-dirty` porque durante su ejecución se editaron archivos de documentación, `pyproject.toml` (agregar matplotlib) y `requirements.txt`. Se verificó con `git diff b91edbf` que **ningún archivo de algoritmos, evaluación, instancias, lectores, ejecutor ni configuraciones de fase 2 cambió**.

## Validación contra resultados externos

| Verificación | Resultado |
|---|---|
| MILP = fuerza bruta en 12 instancias sintéticas | 12 / 12 |
| MILP vs. óptimos publicados de SJC (Pereira, Lorena y Senne, 2010) | **7 de 8 idénticos**. SJC500, *p* = 167, r = 150: obtenemos 19.707 y el paper reporta 19.706. Nuestra solución cubre toda la demanda del archivo (19.707), verificada de forma independiente; la diferencia probablemente viene de la versión de los datos o de la transcripción. |
| Demanda total de SJC324 y SJC818 | Coincide con el paper (12.152 y 29.168) |
| Ninguna heurística supera las mejores soluciones publicadas de Máximo | Se cumple en las 9 configuraciones |
| *Lazy greedy* = *greedy* (misma secuencia de sitios) | 20 / 20 instancias de prueba y todas las de los experimentos |

## Resultados

Entorno de desarrollo: Linux, Python 3.13, 2 núcleos de CPU, sin GPU. Genético y aleatorio: 3 repeticiones por instancia. Brecha = 100 × (referencia − objetivo) / referencia.

### Instancias sintéticas — [`results/fase2_sinteticas/`](../results/fase2_sinteticas/)

Referencia: óptimo probado por HiGHS en las 20 instancias.

| Grupo | MILP | Búsqueda local | *Greedy* | Genético | Aleatorio |
|---|---|---|---|---|---|
| Chica (200 × 100, *p* = 10) | 0 % · 0,012 s | 0,46 % · 0,6 ms | 0,51 % · 0,4 ms | 1,71 % · 0,65 s | 49,6 % |
| Mediana (1.000 × 300, *p* = 20) | 0 % · 0,041 s | 0,20 % · 1,2 ms | 0,30 % · 1,0 ms | 5,06 % · 0,74 s | 44,2 % |

### SJC — [`results/fase2_sjc/`](../results/fase2_sjc/)

18 configuraciones (3 instancias × 3 valores de *p* × radios 150 y 200). HiGHS probó el óptimo en todas, en 5 s como máximo.

| Instancia | MILP (tiempo medio) | Búsqueda local | *Greedy* | Genético |
|---|---|---|---|---|
| SJC324 | 0 % (0,26 s) | 0,72 % | 0,99 % | 5,19 % |
| SJC500 | 0 % (0,29 s) | 0,84 % | 1,12 % | 8,03 % |
| SJC818 | 0 % (1,12 s) | 1,13 % | 1,46 % | 10,69 % |

### Máximo — [`results/fase2_maximo/`](../results/fase2_maximo/)

Referencia: mejores soluciones conocidas de AILS-PR (vía Zhang y Chen, 2026). MILP con límite de 300 s; ninguna configuración alcanzó a probar optimalidad.

| Instancia | BKS | MILP 300 s | Cota MILP | BKS vs. cota | Búsqueda local (tiempo) | *Greedy* | Genético |
|---|---|---|---|---|---|---|---|
| Bronx, *p* = 50 | 1.205.051 | 0,12 % | 1.211.935 | 0,57 % | 1,93 % (0,2 s) | 3,41 % | 12,6 % |
| Bronx, *p* = 70 | 1.348.232 | 0,05 % | 1.354.130 | 0,44 % | 1,50 % (0,4 s) | 3,22 % | 12,3 % |
| San Francisco, *p* = 50 | 617.592 | 0,08 % | 620.998 | 0,55 % | 2,10 % (0,4 s) | 3,46 % | 14,3 % |
| San Francisco, *p* = 70 | 733.772 | **58,6 %** | 740.857 | 0,96 % | 2,45 % (0,8 s) | 4,23 % | 13,8 % |
| Kings, *p* = 50 | 2.022.077 | **55,4 %** | 2.033.665 | 0,57 % | 2,51 % (1,1 s) | 4,54 % | 14,3 % |
| Kings, *p* = 60 | 2.227.025 | **73,2 %** | 2.504.700 | 11,1 % | 2,10 % (1,5 s) | 4,48 % | 14,6 % |
| Kings, *p* = 70 | 2.380.660 | **74,5 %** | 2.504.700 | 4,95 % | 1,58 % (2,8 s) | 4,22 % | 14,4 % |
| Kings, *p* = 80 | 2.467.701 | **57,9 %** | 2.504.700 | 1,48 % | 1,77 % (3,9 s) | 3,77 % | 12,6 % |
| Kings, *p* = 90 | 2.502.669 | **33,0 %** | 2.504.700 | 0,08 % | 1,20 % (4,5 s) | 2,91 % | 10,7 % |

"BKS vs. cota" = cuánto podría estar la BKS por debajo del óptimo, según la cota de HiGHS. En Kings con *p* ≥ 60 la cota es la demanda total (no avanzó).

## Lectura de los resultados

1. **En instancias del tamaño de DeepMCLP y ReCovNet, el problema es fácil para un solver exacto:** HiGHS prueba el óptimo en milisegundos. Un modelo de atención no tiene ahí ventaja de tiempo que mostrar.
2. **El genético que usan los papers neuronales como rival es débil:** queda entre 1,7 % y 14,6 % del óptimo o la BKS, mientras un *greedy* de milisegundos queda entre 0,3 % y 4,5 %. Superar a ese genético no demuestra mucho; el rival serio es búsqueda local o *lazy greedy*.
3. **El régimen interesante existe y está identificado:** en San Francisco (*p* = 70) y Kings, HiGHS con 300 s entrega soluciones **peores que un *greedy*** (33 % a 74,5 % de brecha) y su cota no avanza. Ahí es donde la dirección "atención para podar + exacto" tiene sentido. Una línea base obvia que falta probar es HiGHS arrancando desde la solución de la búsqueda local.
4. **La búsqueda local deja espacio para mejorar:** queda a 1,2–2,5 % de la BKS de AILS-PR en menos de 5 s. Ese margen es lo que la dirección "atención + mejora" tendría que reducir.

## Decisiones

D-22 a D-29 en el [registro de decisiones](../docs/decisiones.md): inclusión de Máximo, fidelidad de los lectores, *y* continuas en el MILP, jerarquía de referencias, fuentes de valores publicados, búsqueda local *best improvement*, operadores del genético y *presolve* opcional.

## Problemas y dudas abiertas

- [ ] **Tiempos dependientes del hardware:** 2 núcleos y un solo hilo de HiGHS compartido. Los tiempos del MILP en Máximo pueden ser muy distintos en tu equipo.
- [ ] **Sin parámetros publicados verificados** para G&R, Beasley, ZDS, PCB y BDS: el paper de Wang y Zhou no fue accesible en texto completo. Los lectores están probados, pero esos conjuntos no se usaron en experimentos.
- [ ] Discrepancia de 1 unidad en SJC500 (*p* = 167): revisar si aparece el paper con la tabla completa.
- [ ] `uv.lock` y la memoria de la GPU (pendientes de la fase 1).
- [ ] Licencia (D-09).

## Próximos pasos

- [ ] Línea base adicional: MILP con arranque desde la búsqueda local (*warm start*), para medir cuánto mejora el exacto en Kings.
- [ ] Fase 3: reimplementar el Attention Model y ReCovNet en PyTorch y entrenarlos en la RTX 5060; compararlos con *lazy greedy* y búsqueda local a igual tiempo.
- [ ] Definir con más precisión el experimento de la dirección "poda + exacto" usando Kings y San Francisco como casos donde el exacto falla.
