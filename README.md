
# TAAD

Security and stability software. Bench test phase completed.

Looking for collaborators or laboratories for hardware validation. If you are interested in coordinating a test, please get in touch.


# TAAD-IA-0-4

Banco de pruebas, auditoría JSONL y rotación segura para `banco_pruebas.py`.

## Uso rápido

```bash
python ejecutar_suite.py
python ejecutar_suite.py --json
python ejecutar_suite.py --umbral-rotacion 200
python banco_pruebas.py --umbral-ms 50.0 --tolerancia-delta-ms 0.05 --json
python resumen_jsonl.py --ultimas 10
python rotar_jsonl.py --conservar 200
python rotar_jsonl.py --conservar 200 --aplicar
```

## Aviso de rotación en `ejecutar_suite.py`

- `--umbral-rotacion N` (por defecto `200`): comprueba cuántas líneas no vacías tiene `reportes_banco.jsonl`.
- Si se supera `N`, el paso `aviso_rotacion` muestra `AVISO` sin alterar el código de salida (`rc=0`), para que puedas rotar con `rotar_jsonl.py` cuando convenga.

## Códigos de salida de `banco_pruebas.py`

- `0`: todas las piezas pasan y sin alertas.
- `1`: fallo en alguna pieza.
- `2`: alerta de umbral de latencia.
- `3`: historial JSONL con líneas corruptas.
