import argparse
import json

try:
    from .taad_capas_v070 import PipelineCincoCapasTAAD
except ImportError:
    from taad_capas_v070 import PipelineCincoCapasTAAD


def main() -> None:
    parser = argparse.ArgumentParser(description="Runner CLI TAAD 5 capas")
    parser.add_argument("--pasos", type=int, default=12)
    parser.add_argument("--cmd", type=float, default=1.0)
    parser.add_argument("--freno", type=float, default=0.5)
    parser.add_argument("--vel-rel", type=float, default=0.0)
    parser.add_argument("--retardo", type=int, default=1)
    parser.add_argument("--ruido", type=float, default=0.0)
    parser.add_argument("--salida", type=str, default="")
    args = parser.parse_args()

    pipe = PipelineCincoCapasTAAD(retardo_pasos=args.retardo, ruido_std=args.ruido)
    traza = []
    for i in range(args.pasos):
        out = pipe.paso({"cmd": args.cmd, "freno": args.freno, "vel_rel": args.vel_rel})
        traza.append({
            "paso": i,
            "cmd": out.comando_final,
            "freno": out.freno_final,
            "valor": out.estado.valor,
            "regimen": out.estado.regimen,
            "saturado": out.estado.saturado,
            "capas_ok": list(out.capas_ok),
        })

    payload = {"pasos": args.pasos, "traza": traza}
    text = json.dumps(payload, indent=2)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(text)
    print(text)


if __name__ == "__main__":
    main()
