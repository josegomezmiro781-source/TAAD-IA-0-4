# Release v0.5.3 - TAAD-IA-0-4

## Resumen
Endurecimiento de lectura JSON en `ci_guard.py` para el corte `v0.5.3` (soporte UTF-8 con BOM, limite de tamano y comprobacion de enlaces simbolicos), manteniendo intacta la frontera estable (`ci_check.py` / `ejecutar_suite`, `guards=39`, `residuos=0`, `extra=OK`).

## Cambios incluidos (`1474e9b`)
- `ci_guard.py`: `validar_json_robusto` con control de enlaces simbolicos rotos, tamano maximo (`max_bytes`), decodificacion `utf-8-sig`, JSON vacio/malformado y campos requeridos.
- `tests_v053_guards.py`: pruebas unitarias para BOM, exceso de tamano y codificacion invalida.

## Verificacion
- `python3 -B tests_v052_guards.py` -> `TESTS_V052: OK`
- `python3 -B tests_v053_guards.py` -> `TESTS_V053: OK`
- `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
