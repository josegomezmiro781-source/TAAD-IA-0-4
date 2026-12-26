# Release v0.6.4 - TAAD-IA-0-4

## Resumen
Pruebas de frontera para `max_bytes` en `validar_json_esquema_combinado` (cargas `str` y `bytes` UTF-8 multibyte en el limite exacto y un byte por encima), manteniendo `guards=39`, `residuos=0` y `extra=OK`.

## Cambios incluidos
- `tests_v064_limite_bytes.py`: validacion de bordes exactos de `max_bytes` y rechazo por exceso de 1 byte.

## Verificacion
- `python3 -B tests_v064_limite_bytes.py` -> `TESTS_V064_LIMITE_BYTES: OK`
- `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
