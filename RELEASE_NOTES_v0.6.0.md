# Release v0.6.0 - TAAD-IA-0-4

## Resumen
Guarda combinada de esquema JSON en `ci_guard.py` para el corte `v0.6.0`, manteniendo intacta la frontera estable (`ci_check.py`, `guards=39`, `residuos=0`, `extra=OK`).

## Cambios incluidos (`7c4e511`)
- `ci_guard.py`: `validar_json_esquema_combinado` encadenando tamano en bytes, parseo JSON, limites de estructura, claves requeridas y claves permitidas.
- `tests_v060_guards.py`: pruebas unitarias para payload valido, claves faltantes, claves extra y JSON invalido.

## Verificacion
- `python3 -B tests_v052_guards.py` -> `TESTS_V052: OK`
- `python3 -B tests_v053_guards.py` -> `TESTS_V053: OK`
- `python3 -B tests_v054_guards.py` -> `TESTS_V054: OK`
- `python3 -B tests_v055_guards.py` -> `TESTS_V055: OK`
- `python3 -B tests_v056_guards.py` -> `TESTS_V056: OK`
- `python3 -B tests_v057_guards.py` -> `TESTS_V057: OK`
- `python3 -B tests_v058_guards.py` -> `TESTS_V058: OK`
- `python3 -B tests_v059_guards.py` -> `TESTS_V059: OK`
- `python3 -B tests_v060_guards.py` -> `TESTS_V060: OK`
- `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
