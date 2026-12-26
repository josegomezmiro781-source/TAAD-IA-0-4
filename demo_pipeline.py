"""
demo_pipeline.py
Demostración mínima y determinista de PipelineGuard (Python 3 puro).
"""

from pipeline_guard import PipelineGuard


def main() -> None:
    pipe = PipelineGuard(
        limite_min=-50.0,
        limite_max=50.0,
        paso_max=10.0,
        confirmaciones_rearme=2,
        ventana_historial=5,
    )

    entradas = [5.0, 30.0, 80.0, float('nan'), 20.0, 20.0, 20.0, 15.0]
    for idx, entrada in enumerate(entradas, start=1):
        rep = pipe.procesar(entrada)
        print(
            f'ciclo={idx:02d} entrada={entrada!r:>6} '
            f'salida={rep.valor_salida:6.1f} ac={rep.estado_acopladix:<12} '
            f'ag={rep.estado_agplavix:<12} sat={str(rep.saturado):<5} '
            f'rearme={rep.rearme_pendiente}'
        )


if __name__ == '__main__':
    main()
