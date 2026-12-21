# Estado del arte (resumen)

[← Volver al índice](../README.md)

Resumen de la revisión hecha el 2026-12-19. Cada trabajo indica qué aporta a esta investigación. La revisión extendida, con fichas por trabajo, está en un documento aparte del investigador.

## Conclusiones principales

- El trabajo neuronal específico del MCLP proviene casi todo de un mismo grupo y sigue una receta común: codificador con atención, decodificador autorregresivo, REINFORCE y comparación contra Gurobi y un genético en instancias de hasta ~1.100 nodos.
- Un benchmark independiente (PVLDB 2024) mostró que *Lazy Greedy* supera a los métodos de refuerzo profundo en máxima cobertura en calidad, tiempo y memoria.
- Las heurísticas actuales (AILS-PR, entropía cruzada, búsqueda local en GPU) quedan a fracciones de punto porcentual de la mejor solución conocida en instancias de miles de sitios.
- El método exacto con descomposición de Benders resuelve instancias con millones de puntos de demanda cuando hay pocos sitios candidatos.

## Modelos de atención y refuerzo para el MCLP

| Trabajo | Aporte | Relevancia |
|---|---|---|
| [DeepMCLP (2023)](https://escholarship.org/uc/item/7tw1h2b3) | Atención + REINFORCE + decodificación golosa | Línea base neuronal mínima |
| [ReCovNet (2024)](https://doi.org/10.1016/j.jag.2024.103710) | Información de cobertura inyectada en la atención | Línea base neuronal principal; ver [reproducción](reproduccion-recovnet.md) |
| [SpoNet (2024)](https://doaj.org/article/2d3de2dd3ce246648e78277ba0272e6c) | Marco único para p-mediana, p-centro y MCLP | Tendencia a modelos generales |
| [DeepGridMCLP (2025)](https://scholarship.claremont.edu/cgu_etd/981/) | Instalaciones en regiones continuas | Revisar para no duplicar trabajo |

## Otras redes neuronales y evidencia comparativa

| Trabajo | Aporte | Relevancia |
|---|---|---|
| [Benchmark Deep-RL para máxima cobertura (PVLDB 2024)](https://arxiv.org/abs/2406.14697) | *Lazy Greedy* gana a S2V-DQN, GCOMB y LeNSE | Protocolo experimental y argumento crítico |
| [GCN-Greedy / GCN-AR-RL (iScience 2024)](https://doaj.org/article/ecca0bd3f1974809bc5065074bc14c28) | GCN como codificador para LSCP y MCLP | Alternativa al codificador de atención |
| [Swap-based DRL (Guo et al., 2023–2025)](https://arxiv.org/abs/2312.15658) | La red elige intercambios en vez de construir | Modelo para la dirección **atención + mejora** |
| [GCOMB (NeurIPS 2020)](https://arxiv.org/abs/1903.03332) | Poda de nodos con GCN + *greedy* aprendido | Modelo para la dirección **atención + poda** |
| [GNN con garantías (ICML 2026)](https://proceedings.mlr.press/v306/qian26d.html) | Red que conserva garantías de aproximación | Idea para decodificadores con garantía |

## Heurísticas y métodos exactos (líneas base)

| Trabajo | Aporte |
|---|---|
| Nemhauser, Wolsey y Fisher (1978) | *Greedy* con garantía 1 − 1/e para funciones submodulares |
| [Iterated Greedy (Rodríguez et al., 2012)](https://rd.springer.com/chapter/10.1007/978-3-642-29124-1_15) | Destruir y reconstruir con *greedy* |
| [AILS-PR (Máximo, Cordeau y Nascimento, 2023)](https://bv.fapesp.br/en/publicacao/266821) | Búsqueda local adaptativa + *path relinking* |
| [Entropía cruzada (Wang y Zhou, 2025)](https://doi.org/10.1287/ijoc.2024.0611) | Benchmark de 100 a 100.000 nodos con datos abiertos |
| [Búsqueda local en GPU (Zhang y Chen, 2026)](https://arxiv.org/abs/2611.25434) | 0,029 % de brecha media a la mejor solución conocida |
| [Benders (Cordeau, Furini y Ljubić, 2019)](https://econpapers.repec.org/RePEc:eee:ejores:v:275:y:2019:i:3:p:882-896) | Exacto para millones de puntos de demanda |

## Fundamentos de atención para optimización combinatoria

| Trabajo | Aporte |
|---|---|
| Kool, van Hoof y Welling (ICLR 2019) | Attention Model base |
| [POMO (NeurIPS 2020)](https://proceedings.neurips.cc/paper/2020/hash/f231f2107df69eab0a3862d50018a9b2-Abstract.html) | Múltiples trayectorias y línea base de baja varianza |
| [Efficient Active Search (ICLR 2022)](https://arxiv.org/abs/2106.05126) | Ajuste por instancia en tiempo de prueba |
| [LEHD (NeurIPS 2023)](https://arxiv.org/abs/2310.07985) | Decodificador pesado para generalizar a instancias grandes |
| [RL4CO (KDD 2025)](https://github.com/ai4co/rl4co) | Biblioteca de referencia |
