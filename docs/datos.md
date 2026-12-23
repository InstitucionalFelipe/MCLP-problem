# Datos e instancias

[← Volver al índice](../README.md)

Política general ([D-10](decisiones.md)): los datos de terceros **no se copian al repositorio**. Se versionan los scripts que los descargan y procesan, junto con la cita y la licencia de cada fuente.

## Fuentes

| Fuente | Qué es | Tamaño | Disponibilidad | Licencia | Uso | Fase |
|---|---|---|---|---|---|---|
| **Sintéticas** | Puntos y sitios uniformes en [0, 1]² con pesos enteros uniformes | Configurable | Se generan con código | Propia | Entrenamiento y pruebas | 2 en adelante |
| **Benchmark Wang y Zhou (2025)** | 8 conjuntos: G&R, Beasley, ZDS, PCB (aleatorios); SJC y Máximo (reales); BDS y BDS1000 (grandes) | 100 a 100.000 nodos | Pública: [INFORMSJoC/2024.0611](https://github.com/INFORMSJoC/2024.0611) | CC BY-NC-SA 4.0 (Máximo: todos los derechos reservados por sus autores; BDS: licencia de Furini et al.) | Evaluación comparable con la literatura | 2 en adelante |
| **Caso Santiago** | Población del Censo 2024 + red vial OSM + establecimientos MINSAL | A definir | Pública | Ver abajo | Caso aplicado | 5 (opcional) |
| **Datos reales de ReCovNet (NYC)** | LandScan + Uber Movement + carteles | 1.109 × 839 | No disponible | LandScan restringida | No se usa | — |

## Benchmark de Wang y Zhou

### Descarga

```bash
uv run python experiments/download_benchmark.py
```

Clona el repositorio oficial en `data/external/wang_zhou/` (ignorado por git) y registra el commit en `DESCARGA.txt`. Descarga usada en la fase 2: commit `3c3bbf63140c`.

### Conjuntos y formatos

Los archivos no incluyen *p* ni el radio: se pasan como parámetros. Los lectores están en [`src/mclp/datasets/wang_zhou.py`](../src/mclp/datasets/wang_zhou.py) y replican `ReadingFile.cs` del código original, con tres diferencias documentadas allí ([D-23](decisiones.md)).

| Conjunto | Instancias | Formato | Distancia | Escenario | Demanda total (verificada) |
|---|---|---|---|---|---|
| SJC | SJC324, 402, 500, 708, 818 | `x y demanda` | Euclidiana | I = J | SJC324: 12.152 · SJC500: 19.707 · SJC818: 29.168 |
| Máximo | Bronx3839, Manhattan2713, SanFrancisco5137, Kings7730 | `lat lon demanda` | Esférica en metros (R = 6.378.100 m) | I = J | Kings: 2.504.700 |
| ZDS | ZDS1800, ZDS2500 | `x y demanda` | Euclidiana | I = J | |
| PCB | PCB3038 | `x y demanda` | Euclidiana | I = J | |
| G&R | GR100, GR150 | Aristas `i j largo demanda` | Camino mínimo | I = J | |
| Beasley | B700, B900 | Aristas `i j largo demanda` | Camino mínimo | I = J | |
| BDS | BDS1000 … BDS100000E | Filas `F` (100 sitios) y `C` (clientes) | Euclidiana | I ≠ J | |
| BDS1000 | BDS10000A … BDS100000E | Igual que BDS, con 1.000 sitios | Euclidiana | I ≠ J | |

Las demandas totales de SJC324 y SJC818 coinciden con las de Pereira, Lorena y Senne (2010), lo que confirma que los archivos y el lector son los mismos que usa la literatura.

### Valores de referencia publicados

| Instancias | Parámetros | Valores | Fuente |
|---|---|---|---|
| SJC324, SJC500, SJC818 | Radios 150 y 200; *p* según la tabla del paper | Óptimos con CPLEX | Pereira, Lorena y Senne (2010), *Advances in Operations Research*, doi:10.1155/2010/120756 |
| Kings (r = 800 m, p = 50–90), San Francisco y Bronx (r = 600 m, p = 50 y 70) | Ver [`configs/fase2_maximo.yaml`](../configs/fase2_maximo.yaml) | Mejores soluciones conocidas (BKS) de AILS-PR | Zhang y Chen (2026), arXiv:2611.25434, Tabla I |

No hay valores publicados de *p* y radio para G&R, Beasley, ZDS, PCB ni BDS que hayamos podido verificar: el paper de Wang y Zhou no fue accesible en texto completo. Para esos conjuntos, la referencia será el MILP.

## Instancias sintéticas

- *n* puntos de demanda y *m* sitios candidatos con coordenadas uniformes en [0, 1]².
- Pesos de demanda enteros uniformes en [weight_low, weight_high].
- Cobertura por distancia euclidiana `d ≤ S`.
- Separación por semilla: train, val y test con flujos aleatorios distintos ([D-20](decisiones.md)).

## Caso Santiago (fase 5, opcional)

Caso recomendado ([D-08](decisiones.md)): **urgencia primaria (SAPU/SAR)**, radio de 10–15 minutos en auto.

| Componente | Fuente | Licencia |
|---|---|---|
| Población por manzana | Censo 2024, INE (base manzana–entidad y cartografía, diciembre de 2025) | Pública |
| Grilla de población (alternativa) | GHS-POP R2023A, JRC (100 m) | CC BY 4.0 |
| Establecimientos de salud | Geoportal IDE-MINSAL (capa de junio de 2026) | Pública |
| Red vial | OpenStreetMap (extracto de Chile) | ODbL |

Pipeline previsto: filtrar comunas del Gran Santiago; demanda por manzana agregada en hexágonos H3; candidatos = establecimientos existentes + sitios nuevos; tiempos de viaje con `osmnx` y Dijkstra truncado; separación espacial entre entrenamiento y prueba. Limitaciones: tiempos a flujo libre y población residente.
