# TAAD-IA-0-4 — Mapa rápido de guardas (v0.6.8–v0.7.3)

Entrada única de comprobación (en memoria, sin tocar `.github/workflows/`):

- `run_all_checks.py`: ejecuta salud del repo + suite completa (`ALL_CHECKS_V073_OK`).
- `check_guards_health.py`: verifica archivos clave y limpieza de `.github/workflows/`.
- `run_guards_suite.py`: encadena `v0.6.8`, `v0.6.9` y `v0.7.0`.
- `tests_v068_profundidad_nodos.py`: profundidad por pila, conteo de nodos y esquema combinado.
- `tests_v069_bordes_json.py`: JSON vacío/malformado, claves faltantes y límite exacto de `max_bytes`.
- `tests_v070_integridad_repo.py`: payloads UTF-8, `None` en estructura y presencia de la suite.
