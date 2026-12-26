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
