# Entorno de trabajo

[← Volver al índice](../README.md)

## Equipos

| Equipo | Uso | Hardware |
|---|---|---|
| Entorno de desarrollo (nube) | Código, pruebas, experimentos pequeños | 2 núcleos de CPU, 7 GB de RAM, sin GPU |
| Equipo del investigador | Entrenamiento de modelos de atención (fase 3 en adelante) | NVIDIA GeForce RTX 5060 Laptop GPU (8 GB según especificación pública; confirmar con `nvidia-smi`), controlador 610.74, Windows |

La RTX 5060 usa la arquitectura Blackwell, que requiere **PyTorch compilado con CUDA 12.8 o superior**. Por eso `pyproject.toml` obtiene `torch` del índice `cu128` de PyTorch en Windows y Linux.

## Instalación

Requiere Python 3.10 a 3.13 y [uv](https://docs.astral.sh/uv/).

### Windows (PowerShell)

```powershell
# 1. Instalar uv (una vez)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 2. Clonar e instalar
git clone https://github.com/InstitucionalFelipe/MCLP-problem.git
cd MCLP-problem
uv sync                      # núcleo + herramientas de desarrollo
uv sync --extra nn           # además PyTorch con CUDA 12.8 (para la fase 3)

# 3. Verificar
uv run pytest
uv run python experiments/smoke_test.py
uv run python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

### Linux / macOS

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone https://github.com/InstitucionalFelipe/MCLP-problem.git && cd MCLP-problem
uv sync && uv run pytest && uv run python experiments/smoke_test.py
```

### Sin uv (pip)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate · Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pip install -e . --no-deps
pytest
```

## Versiones fijadas

- [`requirements.txt`](../requirements.txt): versiones exactas del núcleo y de las herramientas de desarrollo, para Python 3.10–3.13 en cualquier sistema operativo. Se regenera con:
  ```bash
  uv pip compile pyproject.toml --group pyproject.toml:dev --python-version 3.10 --universal -o requirements.txt --no-header
  ```
- `uv.lock`: **pendiente**. Debe generarse en el equipo del investigador con `uv lock`, porque el entorno de desarrollo no tiene acceso al índice de PyTorch. Una vez generado, se versiona.

## Controles de calidad

| Control | Comando local | En GitHub |
|---|---|---|
| Formato | `uv run ruff format .` | `ruff format --check` en cada PR |
| Lint | `uv run ruff check --fix .` | `ruff check` en cada PR |
| Pruebas | `uv run pytest` | En Python 3.10 y 3.12 |
| Prueba rápida | `uv run python experiments/smoke_test.py` | En cada PR |
