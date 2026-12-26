# Acopladix / Agplavix

Módulos deterministas de protección y estabilización en Python 3 puro (sin dependencias externas) para software.

**Autor:** José Gómez Miró

## Módulos
- **`acopladix_guard.py` (v0.2.0):** valida entradas (`NaN`/infinitos), aplica límite de paso (`paso_max`) y saturación dura (`limite_min` / `limite_max`), y exige confirmaciones consecutivas de rearme antes de volver a `OK`.
- **`agplavix_guard.py`:** añade historial acotado (`ventana_historial`), rechazo explícito de booleanos y valores no finitos, control de `confirmaciones_rearme` y `forzar_rearme()`.
- **`demo_agplavix.py`:** ejemplo ejecutable de estabilización, fallo por `NaN`, rearme e historial.
- **`pipeline_guard.py`:** encadena `AcopladixGuard` y `AgplavixGuard` con un reporte único por ciclo (`ReportePipeline`).
- **`export_guard.py`:** exporta secuencias de `ReportePipeline` a JSON y CSV con cabecera fija.

## Ejemplo
```bash
python3 demo_agplavix.py
```

## Pruebas
```bash
python3 -m unittest discover -v
```
- **`schema_guard.py`:** valida tipos (`bool` excluido), finitud y rangos antes del pipeline (`ReporteEsquema`).
- **`run_demos.py`:** ejecuta `demo_agplavix.py` y `demo_pipeline.py` en lote y permite exportar trazas JSON/CSV.
- **`summary_guard.py`:** calcula resúmenes deterministas (`ResumenPipeline`) sobre secuencias de `ReportePipeline`.
- **`test_stress_pipeline.py`:** pruebas de racha de saturación, rearme encadenado e integridad JSON/CSV.
- **`policy_guard.py`:** perfiles de política (`ESTRICTO`, `ESTANDAR`, `TOLERANTE`) para instanciar `PipelineGuard`.
- **`audit_guard.py`:** calcula y verifica huellas SHA-256 para trazas y reportes exportados.
- **`bundle_guard.py`:** exporta JSON, CSV y `manifest.json` en un paso y verifica la integridad del lote.
- **`ci_check.py`:** ejecuta guards, demos, estrés y verificación de lotes en un comando.
