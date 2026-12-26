# Release v0.5.6 - TAAD-IA-0-4

## Resumen
Limites de profundidad maxima y numero de nodos en estructuras JSON en `ci_guard.py` para el corte `v0.5.6`, manteniendo intacta la frontera estable (`ci_check.py`, `guards=39`, `residuos=0`, `extra=OK`).

## Cambios incluidos (`c71bed7`)
- `ci_guard.py`: `validar_json_limites_estructura` con recorrido iterativo, control de profundidad y tope de nodos.
- `tests_v056_guards.py`: pruebas unitarias para estructura valida, exceso de profundidad y exceso de nodos.

## Verificacion
- `python3 -B tests_v052_guards.py` -> `TESTS_V052: OK`
- `python3 -B tests_v053_guards.py` -> `TESTS_V053: OK`
- `python3 -B tests_v054_guards.py` -> `TESTS_V054: OK`
- `python3 -B tests_v055_guards.py` -> `TESTS_V055: OK`
- `python3 -B tests_v056_guards.py` -> `TESTS_V056: OK`
- `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
