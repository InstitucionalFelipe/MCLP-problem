# configs/

[← Volver al índice](../README.md)

Archivos YAML que definen cada experimento: datos, algoritmos, semilla y carpeta de salida. Un experimento se repite exactamente ejecutando el mismo script con el mismo archivo.

| Archivo | Experimento | Script |
|---|---|---|
| [`smoke.yaml`](smoke.yaml) | Prueba rápida de la tubería: 5 instancias diminutas, fuerza bruta + aleatorio | [`experiments/smoke_test.py`](../experiments/smoke_test.py) |

## Convenciones

- Toda configuración tiene `experiment`, `seed` y `output_dir`.
- Cada corrida guarda una copia de su configuración en su carpeta de resultados, y cada fila del CSV lleva el **hash** de esa configuración (`config_hash`), así que un resultado siempre se puede rastrear hasta sus parámetros.
- Para variar un experimento, se copia el YAML con otro nombre; no se edita uno que ya produjo resultados publicados en la [bitácora](../bitacora/README.md).
