# TAAD-IA-0-4

Pipeline modular en Python 3 (sin dependencias externas) para auditoría, integridad SHA-256, reproducción determinista, empaquetado ZIP y retención de releases.

## Módulos

- `replay_guard.py`: reproducción de lotes y salida CLI `--json`.
- `hash_guard.py`: generación y verificación de manifiestos SHA-256.
- `zip_guard.py`: empaquetado ZIP condicionado a integridad.
- `release_guard.py`: cierre de lote, manifiesto y ZIP unificado.
- `verify_zip_guard.py`: comprobación de `sha256.json`, hashes y replay dentro del ZIP.
- `audit_report_guard.py`: informe JSON unificado para lotes y ZIPs.
- `prune_guard.py`: retención y poda con verificación previa (`--verificar-antes-de-podar`).
- `ci_guard.py`: descubrimiento `unittest` y detección de archivos residuales.

## Uso rápido

```bash
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python3 -B ci_guard.py . --json
python3 -B audit_report_guard.py release.zip --json
python3 -B prune_guard.py ./releases --conservar 3 --verificar-antes-de-podar --json
```

## Corte v0.4.1

- **Etiqueta y release:** `v0.4.1` sobre `884ba4c`.
- **Validación de esquema:** `validar_informe_ciclo(informe)` en `pipeline_cli_guard.py` comprueba `ok`, `etapa`, `verificacion`, `auditoria` y `poda`.
- **Uso CLI:**
  ```bash
  python3 -B pipeline_cli_guard.py <zip_actual> <dir_releases> --conservar 3 --validar-esquema --json
  ```
- **Salida JSON adicional con `--validar-esquema`:** incluye `esquema_ok` (`bool`) y `errores_esquema` (`list[str]`).
- **CI local:** 38 pruebas unitarias en verde con `python3 -B ci_guard.py /content/TAAD-IA-0-4 --json` y cero residuos.

## Corte v0.4.2

- **Etiqueta y release:** `v0.4.2` sobre `6127604`.
- **Validación de auditoría:** `validar_informe_auditoria(informe)` en `audit_report_guard.py` comprueba `ok`, `objetivo` y `hallazgos` con tipos estrictos.
- **Pruebas unitarias:** `test_audit_report_guard.py` integrado en el descubrimiento de `ci_guard.py`.
- **CI local:** 40 pruebas en verde con `python3 -B ci_guard.py /content/TAAD-IA-0-4 --json` y cero residuos.

## Novedades v0.5.0

- **`schema_guard.py`**: helper compartido `validar_campos_json` y `SchemaGuard` con `ValidacionEsquema` (`valido`, `motivo`, `TIPO_INVALIDO`), manteniendo compatibilidad con `pipeline_guard.py`.
- **`audit_report_guard.py`**: reutiliza `validar_campos_json` conservando CLI, `auditar_objetivo` y los códigos de error esperados (`falta:*`, `objetivo_invalido`, `hallazgos_no_lista`).
- **Rutas de pruebas**: `test_run_demos.py` y `test_ci_check.py` resuelven contra `REPO_DIR` en lugar de rutas absolutas fijadas a `/content`.
- **Verificación**: 45/45 pruebas en `unittest` (`RC: 0`), demos en `RC: 0` y `ci_guard.py` en `RC: 0` sin residuos.
- **Workflow CI pendiente**: subir `/content/ci.yml.bak` a `.github/workflows/ci.yml` desde la interfaz web de GitHub o con un token que incluya el permiso `workflow`.
