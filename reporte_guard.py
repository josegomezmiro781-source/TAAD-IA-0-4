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
            "meta": meta or {},
        }
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta.open("a", encoding="utf-8") as f:
            f.write(json.dumps(reg, ensure_ascii=False) + "\n")
        return reg

    def leer_ultimos(self, limite: int = 10) -> list[dict[str, Any]]:
        if not self.ruta.exists():
            return []
        lineas = self.ruta.read_text(encoding="utf-8").splitlines()
        return [json.loads(x) for x in lineas[-limite:] if x.strip()]
