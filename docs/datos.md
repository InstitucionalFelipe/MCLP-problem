# Datos e instancias

[← Volver al índice](../README.md)

Política general ([D-10](decisiones.md)): los datos de terceros **no se copian al repositorio**. Se versionan los scripts que los descargan y procesan, junto con la cita y la licencia de cada fuente.

## Fuentes previstas

| Fuente | Qué es | Tamaño | Disponibilidad | Licencia | Uso | Fase |
|---|---|---|---|---|---|---|
| **Sintéticas** | Puntos aleatorios en el cuadrado unitario con pesos aleatorios | Configurable (50 a miles de nodos) | Se generan con código | Propia | Entrenamiento y pruebas | 2 |
| **Benchmark Wang y Zhou (2025)** | Conjuntos GR, Beasley, ZDS, PCB (aleatorios), SJC y Máximo (reales), BDS y BDS1000 (grandes) | 100 a 100.000 nodos | Pública: [INFORMSJoC/2024.0611](https://github.com/INFORMSJoC/2024.0611) | CC BY-NC-SA 4.0 | Evaluación comparable con la literatura | 2 |
| **Kings / San Francisco / Bronx** | Instancias urbanas grandes (3.839 a 7.730 sitios) usadas por AILS-PR y la búsqueda local en GPU | Grandes | **No verificada** | Desconocida | Comparación con el estado del arte | Pospuesta |
| **Caso Santiago** | Población del Censo 2024 + red vial OSM + establecimientos MINSAL | A definir | Pública | Ver abajo | Caso aplicado y prueba de generalización | 5 (opcional) |
| **Datos reales de ReCovNet (NYC)** | LandScan + Uber Movement + carteles de Zhang et al. (2018) | 1.109 × 839 | No disponible ("a pedido" según el paper) | LandScan restringida | No se usará | — |

## Instancias sintéticas

Formato previsto, a confirmar en la fase 2:

- *n* puntos de demanda y *m* sitios candidatos con coordenadas uniformes en [0, 1]².
- Pesos de demanda enteros uniformes (rango a definir).
- Radio *S* expresado en la misma escala que las coordenadas.
- Cobertura por distancia euclidiana: el sitio *j* cubre el punto *i* si `d(i, j) ≤ S`.
- Separación por semilla: conjuntos de entrenamiento, validación y prueba generados con semillas disjuntas y registradas.

## Benchmark de Wang y Zhou

- Uso previsto: **SJC, GR y Beasley** para validar implementaciones (HiGHS debería alcanzar el óptimo) y **BDS** para instancias grandes, donde tienen sentido la poda y la mejora con atención.
- Los valores de *p* y del radio no vienen en los archivos: se pasan como parámetros. Hay que replicar las configuraciones del paper original para comparar.
- La licencia CC BY-NC-SA 4.0 permite uso no comercial con atribución. Por eso se descarga con script y no se versiona.

## Caso Santiago (fase 5, opcional)

Caso recomendado ([D-08](decisiones.md)): **urgencia primaria (SAPU/SAR)**, radio de 10–15 minutos en auto.

| Componente | Fuente | Licencia |
|---|---|---|
| Población por manzana | Censo 2024, INE (base manzana–entidad y cartografía, publicada en diciembre de 2025) | Pública |
| Grilla de población (alternativa) | GHS-POP R2023A, JRC (100 m) | CC BY 4.0 |
| Establecimientos de salud | Geoportal IDE-MINSAL (capa de junio de 2026) | Pública |
| Red vial | OpenStreetMap (extracto de Chile) | ODbL |

Pipeline previsto:

1. Filtrar las comunas del Gran Santiago.
2. Demanda: centroides de manzana con población como peso, agregados en hexágonos H3 (resolución 8 o 9) para controlar el tamaño.
3. Candidatos: establecimientos existentes + sitios nuevos posibles.
4. Tiempos de viaje: red OSM con `osmnx` y Dijkstra truncado en *S* minutos desde cada candidato, para obtener directamente la matriz de cobertura dispersa.
5. Separación espacial entre entrenamiento y prueba (comunas distintas).

Limitaciones conocidas: los tiempos son a flujo libre (sin congestión) y la población residente ignora la población flotante.
