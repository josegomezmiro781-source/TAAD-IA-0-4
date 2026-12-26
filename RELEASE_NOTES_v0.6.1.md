# Release v0.6.1 - TAAD-IA-0-4

## Resumen
Corredor unico de suites para `v0.5.2`–`v0.6.0` y comprobacion de frontera CI (`guards=39`, `residuos=0`, `extra=OK`).

## Cambios incluidos
- `run_v05x_v060_suite.py`: ejecuta `tests_v052_guards.py` a `tests_v060_guards.py` en orden y valida `ci_check.py .`.

## Verificacion
- `python3 -B run_v05x_v060_suite.py` -> `SUITE_V052_V060: OK (OK: guards=39 residuos=0 extra=OK)`
