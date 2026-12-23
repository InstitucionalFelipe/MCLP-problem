# experiments/

[← Volver al índice](../README.md)

Scripts ejecutables. Cada uno lee una configuración de [`configs/`](../configs/README.md), usa el paquete de [`src/`](../src/README.md) y escribe en [`results/`](../results/README.md).

| Script | Qué hace | Comando |
|---|---|---|
| [`smoke_test.py`](smoke_test.py) | Prueba rápida de toda la tubería: genera instancias, resuelve, recalcula objetivo y factibilidad, calcula brechas y exporta CSV. Falla si alguna solución es infactible o si la referencia es inconsistente. | `uv run python experiments/smoke_test.py` |

## Qué produce cada corrida

Una carpeta `results/<experimento>/<fecha>_<hash>/` con:

| Archivo | Contenido |
|---|---|
| `config.yaml` | Configuración exacta usada |
| `environment.json` | Python, sistema operativo, versiones de paquetes, GPU y commit de git |
| `results.csv` | Una fila por algoritmo e instancia (ver columnas en [`results/README.md`](../results/README.md)) |
