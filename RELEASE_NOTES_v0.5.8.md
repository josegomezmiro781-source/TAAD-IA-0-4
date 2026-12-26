# Release v0.5.8 - TAAD-IA-0-4

## Resumen
Lista blanca de claves en objetos JSON en `ci_guard.py` para el corte `v0.5.8`, manteniendo intacta la frontera estable (`ci_check.py`, `guards=39`, `residuos=0`, `extra=OK`).

## Cambios incluidos (`c79e328`)
- `ci_guard.py`: `validar_json_claves_permitidas` con comprobacion de tipo `dict` y rechazo de claves fuera de la lista blanca.
- `tests_v058_guards.py`: pruebas unitarias para claves validas, claves extra y payload no objeto.

## Verificacion
- `python3 -B tests_v052_guards.py` -> `TESTS_V052: OK`
- `python3 -B tests_v053_guards.py` -> `TESTS_V053: OK`
- `python3 -B tests_v054_guards.py` -> `TESTS_V054: OK`
- `python3 -B tests_v055_guards.py` -> `TESTS_V055: OK`
- `python3 -B tests_v056_guards.py` -> `TESTS_V056: OK`
- `python3 -B tests_v057_guards.py` -> `TESTS_V057: OK`
- `python3 -B tests_v058_guards.py` -> `TESTS_V058: OK`
- `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
