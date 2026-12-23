# Bitácora de avances

[← Volver al índice](../README.md)

Registro cronológico del trabajo. Cada sesión de trabajo agrega **un archivo** con el nombre `AAAA-MM-DD_tema.md`. Las decisiones formales se registran además en el [registro de decisiones](../docs/decisiones.md) con su identificador (D-XX).

## Entradas

| Fecha | Entrada | Fase | Resumen |
|---|---|---|---|
| 2026-12-21 | [Inicio de la investigación](2026-12-21_inicio.md) | 0 | Objetivo, alcance, deliberaciones y decisiones iniciales; creación del repositorio |
| 2026-12-23 | [Fase 1: repositorio base](2026-12-23_fase1-repositorio-base.md) | 1 | Paquete `mclp`, evaluación independiente, generador sintético, 48 pruebas, CI, prueba rápida |
| 2026-12-23 | [Fase 2: núcleo de evaluación](2026-12-23_fase2-nucleo-evaluacion.md) | 2 | MILP validado contra óptimos publicados, heurísticas, benchmark Wang y Zhou; HiGHS falla en Kings a 300 s |

## Plantilla para nuevas entradas

```markdown
# AAAA-MM-DD — Tema

**Fase:** N · **Commit de referencia:** `abc1234`

## Qué se hizo
- ...

## Decisiones
- D-XX: ... (motivo en una línea)

## Resultados
- Qué se ejecutó, con qué configuración y dónde está el CSV.
- Solo resultados realmente ejecutados; nada simulado.

## Problemas y dudas abiertas
- ...

## Próximos pasos
- [ ] ...
```

## Convenciones

- Las entradas no se reescriben después de cerradas. Si algo cambia, se corrige en una entrada nueva que enlaza a la anterior.
- Todo resultado numérico debe enlazar a su configuración y al commit que lo produjo.
- Lo que es supuesto propio (no especificado en un paper) se marca explícitamente como tal.
