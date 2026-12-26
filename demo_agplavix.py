"""
demo_agplavix.py
Demostración mínima y determinista de AgplavixGuard (Python 3 puro).
"""

from agplavix_guard import AgplavixGuard


def main() -> None:
    guard = AgplavixGuard(
        limite_min=-50.0,
        limite_max=50.0,
        paso_max=10.0,
        confirmaciones_rearme=2,
        ventana_historial=5,
    )

    entradas = [5.0, 25.0, 80.0, 80.0, float('nan'), 20.0, 20.0, 20.0, 15.0]
    for idx, entrada in enumerate(entradas, start=1):
        res = guard.estabilizar(entrada)
        print(
            f'ciclo={idx:02d} entrada={entrada!r:>6} '
            f'salida={res.valor_salida:6.1f} estado={res.estado:<12} '
            f'sat={str(res.saturado):<5} rearme={res.ciclos_restantes_rearme} motivo={res.motivo}'
        )

    print('historial:', list(guard._historial))


if __name__ == '__main__':
    main()
