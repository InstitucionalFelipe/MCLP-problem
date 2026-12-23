# Reproducción de ReCovNet: qué se puede y qué no

[← Volver al índice](../README.md)

Paper base: Zhong, Y., Wang, S., Liang, H. et al. (2024). *ReCovNet: Reinforcement learning with covering information for solving maximal coverage billboards location problem.* International Journal of Applied Earth Observation and Geoinformation, 128, 103710. [doi:10.1016/j.jag.2024.103710](https://doi.org/10.1016/j.jag.2024.103710)

Conclusión ([D-11](decisiones.md)): una réplica exacta **no es posible**. Se hará una reproducción parcial, documentando cada suposición.

## Lo que el paper especifica

- **Formulación (ec. 1–5):** maximizar Σᵢ gᵢYᵢ sujeto a Σⱼ aᵢⱼXⱼ ≥ Yᵢ para todo *i*, Σⱼ Xⱼ = p, con Xⱼ, Yᵢ binarias.
- **Codificador:** embedding lineal de coordenadas 2D normalizadas y capas de atención multicabeza.
- **Información de cobertura (ec. 13–15):** vectores Fᵢ y Gᵢ actualizados en cada paso de decodificación; las claves del decodificador se construyen como kᵢ = Wᵏ[Fᵢ, Gᵢ].
- **Decodificación:** puntajes q·kᵢ/√dₖ con enmascaramiento, probabilidad con tanh y softmax, selección golosa en prueba.
- **Entrenamiento:** Adam; tasa de aprendizaje escrita como "10e-4"; lote de 640; hasta 500 épocas; 128.000 instancias de entrenamiento, 2.000 de validación y 2.000 de prueba; entrenado con M = 30 y R ∈ {1000, 2000, 3000}.
- **Algoritmo genético:** población 50, 200 iteraciones, cruce 0,4, mutación 0,1.
- **Attention Model de referencia:** entrenado con 200 puntos de demanda y 100 instalaciones; decodificación golosa y *sample128*.
- **Hardware:** RTX 3090 (24 GB) para ReCovNet; i9-12900HX con 32 GB para Gurobi 10.0.0 y el genético.

## Lo que falta o es ambiguo

| Elemento | Problema | Decisión prevista |
|---|---|---|
| Código y pesos | No publicados | Reimplementación propia |
| Datos reales de NYC | Disponibles "a pedido"; LandScan con licencia restrictiva; Uber Movement de disponibilidad incierta | No se reproduce el experimento real |
| Instancias sintéticas | Se construyen sobre la grilla de LandScan (1.109 unidades) con 100 de 893 carteles | Sustituir por puntos generados; documentar la diferencia |
| Número de capas, cabezas, dimensión, feed-forward, normalización | No indicados | Usar los valores por defecto del Attention Model de Kool (supuesto propio) |
| Algoritmo de refuerzo y línea base | No indicados | REINFORCE con línea base de rollout, como Kool (supuesto propio) |
| Definición de Gᵢⱼ y dᵢⱼ en las ec. 13–14 | Imprecisa | Proponer una interpretación y documentarla |
| Definición de gᵢ | Sin fórmula explícita; mezcla población y tráfico | En instancias sintéticas, pesos generados |
| Tasa de aprendizaje "10e-4" | Literalmente 0,001; probablemente quiso decir 0,0001 | Probar ambas |
| Operadores del genético | Codificación, selección, cruce, mutación y reparación no descritos | Diseño propio implementado en la fase 2 ([`genetic.py`](../src/mclp/algorithms/genetic.py), [D-28](decisiones.md)) |
| tanh sobre puntajes enmascarados con −∞ | Da −1, no probabilidad cero, contradiciendo el enmascaramiento | Enmascarar después de tanh |

## Inconsistencias internas del paper

- Las tablas indican 839 carteles; la sección 5.1 menciona 893 candidatos.
- La Tabla 7 se rotula como datos reales, pero los valores de ReCovNet que muestra coinciden con los de la Tabla 2 (sintética).
- El abstract habla de un modelo multiobjetivo; la formulación tiene un único objetivo.

## Resultados publicados (referencia)

Valor objetivo / tiempo en segundos. Sintéticos: promedio de 2.000 instancias. Reales: el genético y ReCovNet promedian 1.000 corridas; Gurobi se ejecuta una vez.

| Datos | R | Método | M = 20 | M = 30 | M = 40 |
|---|---|---|---|---|---|
| Sintéticos | 1000 | Gurobi | 2174,5 / 4,56 | 3049,6 / 5,01 | 3710,5 / 4,12 |
| Sintéticos | 1000 | Genético | 2096 / 0,140 | 2883,2 / 0,187 | 3549 / 0,237 |
| Sintéticos | 1000 | ReCovNet | 2104 / 0,069 | 3032,6 / 0,092 | 3633,2 / 0,112 |
| Reales (NYC) | 2000 | Gurobi | 7496 / 17,0 | 10634 / 20,9 | 13318 / 20,8 |
| Reales (NYC) | 2000 | Genético | 6761 / 0,915 | 9396 / 1,371 | 11734 / 1,720 |
| Reales (NYC) | 2000 | ReCovNet | 6958 / 0,528 | 10127 / 0,586 | 12751 / 0,672 |

Las tablas completas (R = 1000, 2000, 3000 en ambos tipos de datos) se transcribirán en la fase 3, junto con la tabla de fidelidad de la reproducción.
