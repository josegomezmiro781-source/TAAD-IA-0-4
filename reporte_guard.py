from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

class ReporteGuard:
    def __init__(self, ruta: Path) -> None:
        self.ruta = Path(ruta)

    def guardar_resumen(
        self,
        banco: str,
        ok: int,
        total: int,
        resultados: list[dict[str, Any]],
        meta: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        estado = "PASA" if ok == total else "FALLA"
        reg = {
            "ts_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "banco": banco,
            "estado": estado,
            "ok": ok,
            "total": total,
            "resultados": resultados,
            "latencia_media_ms": round(
                sum(float(r.get("ms", 0.0)) for r in resultados) / len(resultados),
                3,
            ) if resultados else 0.0,
            "meta": meta or {},
        }
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta.open("a", encoding="utf-8") as f:
            f.write(json.dumps(reg, ensure_ascii=False) + "\n")
        self.recortar_lineas()
        return reg

    def leer_ultimos(self, limite: int = 10) -> list[dict[str, Any]]:
        if not self.ruta.exists():
            return []
        lineas = self.ruta.read_text(encoding="utf-8").splitlines()
        return [json.loads(x) for x in lineas[-limite:] if x.strip()]

    def validar_jsonl(self) -> dict[str, int]:
        if not self.ruta.exists():
            return {"total": 0, "validos": 0, "corruptos": 0}
        validos = 0
        corruptos = 0
        for linea in self.ruta.read_text(encoding="utf-8").splitlines():
            if not linea.strip():
                continue
            try:
                obj = json.loads(linea)
                if isinstance(obj, dict) and {"estado", "ok", "total"} <= set(obj.keys()):
                    validos += 1
                else:
                    corruptos += 1
            except json.JSONDecodeError:
                corruptos += 1
        return {"total": validos + corruptos, "validos": validos, "corruptos": corruptos}

    def recortar_lineas(self, max_lineas: int = 200) -> int:
        if max_lineas < 1 or not self.ruta.exists():
            return 0
        lineas = [x for x in self.ruta.read_text(encoding="utf-8").splitlines() if x.strip()]
        if len(lineas) <= max_lineas:
            return 0
        eliminadas = len(lineas) - max_lineas
        self.ruta.write_text("\n".join(lineas[-max_lineas:]) + "\n", encoding="utf-8")
        return eliminadas
