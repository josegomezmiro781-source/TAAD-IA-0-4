# Release v0.5.7 - TAAD-IA-0-4

## Resumen
Limite de tamano en bytes para payloads JSON en `ci_guard.py` para el corte `v0.5.7`, manteniendo intacta la frontera estable (`ci_check.py`, `guards=39`, `residuos=0`, `extra=OK`).

## Cambios incluidos (`a5adada`)
- `ci_guard.py`: `validar_json_tamano_bytes` con comprobacion de tipo (`bytes`/`str`), rechazo de payload vacio y tope en bytes.
- `tests_v057_guards.py`: pruebas unitarias para payload valido, vacio y exceso de tamano.

## Verificacion
- `python3 -B tests_v052_guards.py` -> `TESTS_V052: OK`
- `python3 -B tests_v053_guards.py` -> `TESTS_V053: OK`
- `python3 -B tests_v054_guards.py` -> `TESTS_V054: OK`
- `python3 -B tests_v055_guards.py` -> `TESTS_V055: OK`
- `python3 -B tests_v056_guards.py` -> `TESTS_V056: OK`
- `python3 -B tests_v057_guards.py` -> `TESTS_V057: OK`
- `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
