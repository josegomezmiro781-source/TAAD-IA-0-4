# Release v0.6.6 - TAAD-IA-0-4

## Resumen
Pruebas de latencia para `validar_json_esquema_combinado` en cargas `str` y `bytes` (500 iteraciones tras calentamiento), manteniendo `guards=39`, `residuos=0` y `extra=OK`.

## Cambios incluidos
- `tests_v066_latencia_json.py`: benchmark de rendimiento con umbrales conservadores para entornos compartidos.

## Verificacion
- `python3 -B tests_v066_latencia_json.py` -> `TESTS_V066_LATENCIA_JSON: OK (str=29.3ms/500, bytes=28.5ms/500)`
- `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
