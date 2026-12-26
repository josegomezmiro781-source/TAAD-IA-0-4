# Release v0.6.2 - TAAD-IA-0-4

## Resumen
Pruebas de integracion para `validar_json_esquema_combinado` con cargas reales (`str`, `bytes`, `dict`) y rechazos por tamano, profundidad, claves faltantes y claves extra, manteniendo `guards=39`, `residuos=0` y `extra=OK`.

## Cambios incluidos
- `tests_v062_esquema_real.py`: bateria de validacion con payloads realistas y casos limite.

## Verificacion
- `python3 -B tests_v062_esquema_real.py` -> `TESTS_V062_ESQUEMA_REAL: OK`
- `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
