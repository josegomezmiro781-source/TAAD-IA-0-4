# Release v0.5.5 - TAAD-IA-0-4

## Resumen
Validacion minima de tipos en esquemas JSON en `ci_guard.py` para el corte `v0.5.5`, manteniendo intacta la frontera estable (`ci_check.py`, `guards=39`, `residuos=0`, `extra=OK`).

## Cambios incluidos (`79aeda5`)
- `ci_guard.py`: `validar_json_esquema_minimo` con verificacion de diccionario, claves requeridas, rechazo de `bool` en campos no booleanos y comprobacion de tipos.
- `tests_v055_guards.py`: pruebas unitarias para esquema valido, rechazo de `bool` y tipo incompatible.

## Verificacion
- `python3 -B tests_v052_guards.py` -> `TESTS_V052: OK`
- `python3 -B tests_v053_guards.py` -> `TESTS_V053: OK`
- `python3 -B tests_v054_guards.py` -> `TESTS_V054: OK`
- `python3 -B tests_v055_guards.py` -> `TESTS_V055: OK`
- `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
