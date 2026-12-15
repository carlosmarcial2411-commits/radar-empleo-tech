"""Guarda una fila de indicadores por semana para ver la evolución."""

from __future__ import annotations

import json
from pathlib import Path

CAMPOS = ["fecha", "total", "remoto_pct", "junior_pct", "python_pct", "sueldo_mediano"]


def fila_de(resumen: dict) -> dict:
    sueldo = resumen.get("sueldo_general") or {}
    return {
        "fecha": resumen["fecha"],
        "total": resumen["total"],
        "remoto_pct": resumen["remoto_pct"],
        "junior_pct": resumen["junior_pct"],
        "python_pct": resumen["python"]["pct"],
        "sueldo_mediano": sueldo.get("mediana"),
    }


def actualizar(archivo: Path, resumen: dict) -> list[dict]:
    """Agrega la fila de esta fecha (o la reemplaza si ya existe) y ordena por fecha."""
    filas = json.loads(archivo.read_text(encoding="utf-8")) if archivo.exists() else []
    nueva = fila_de(resumen)
    filas = [f for f in filas if f["fecha"] != nueva["fecha"]] + [nueva]
    filas.sort(key=lambda f: f["fecha"])
    archivo.write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding="utf-8")
    return filas
