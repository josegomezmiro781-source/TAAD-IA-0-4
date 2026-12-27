# TAAD-IA-0-4

Banco de pruebas, auditoría JSONL y rotación segura para `banco_pruebas.py`.

## Uso rápido

```bash
python ejecutar_suite.py
python ejecutar_suite.py --json
python banco_pruebas.py --umbral-ms 50.0 --tolerancia-delta-ms 0.05 --json
python resumen_jsonl.py --ultimas 10
python rotar_jsonl.py --conservar 200
python rotar_jsonl.py --conservar 200 --aplicar
```

## Códigos de salida de `banco_pruebas.py`

- `0`: todas las piezas pasan y sin alertas.
- `1`: fallo en alguna pieza.
- `2`: alerta de umbral de latencia.
- `3`: historial JSONL con líneas corruptas.
