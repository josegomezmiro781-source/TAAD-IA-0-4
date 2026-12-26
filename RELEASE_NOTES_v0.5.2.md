# Release v0.5.2 - TAAD-IA-0-4

## Resumen
Endurecimiento de guardas de entrada en `ci_guard.py` y cobertura unitaria aislada para el corte `v0.5.2`, manteniendo intacta la frontera estable de `v0.5.1` (`ci_check.py` / `ejecutar_suite`, `guards=39`, `residuos=0`, `extra=OK`).

## Cambios incluidos (`4f75402`)
- `ci_guard.py`:
  - `validar_campos_json_seguro`: lectura controlada de JSON con manejo explicito de archivos ausentes, errores de lectura, contenido vacio, JSON malformado, raiz distinta de objeto y campos obligatorios faltantes.
  - `validar_ruta_objetivo`: verificacion previa de existencia de ruta antes de escanear.
- `tests_v052_guards.py`: bateria autocontenida para los bordes de ruta inexistente, JSON vacio, JSON roto, raiz no objeto, campos faltantes y caso valido.

## Verificacion
- Suite oficial: `python3 -B ci_check.py .` -> `OK: guards=39 residuos=0 extra=OK`
- Pruebas del corte: `python3 -B tests_v052_guards.py` -> `TESTS_V052: OK`
- Publicacion en `origin/main` sin modificar `.github/workflows/`.
