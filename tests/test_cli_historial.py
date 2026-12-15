import json

import httpx

from radar import historial
from radar.api import ClienteGetOnBoard
from radar.cli import actualizar
from tests.conftest import oferta_api, transporte


def test_actualizar_genera_resumen_e_historial(tmp_path, ofertas_muestra):
    paginas = {
        "programacion": [ofertas_muestra[:2], ofertas_muestra[2:]],
        # una oferta repetida en otra categoría no se cuenta dos veces
        "data-science-analytics": [[ofertas_muestra[0], oferta_api("z", tags=("SQL",))]],
    }
    t, _ = transporte(paginas)
    cliente = ClienteGetOnBoard(httpx.Client(transport=t, base_url="https://api.test"), dormir=lambda s: None)
    r = actualizar(tmp_path, cliente, fecha="2026-12-14")
    assert r["total"] == 5
    guardado = json.loads((tmp_path / "resumen.json").read_text(encoding="utf-8"))
    assert guardado["total"] == 5
    filas = json.loads((tmp_path / "historial.json").read_text(encoding="utf-8"))
    assert filas == [historial.fila_de(r)]


def test_historial_reemplaza_la_misma_fecha_y_ordena(tmp_path):
    archivo = tmp_path / "historial.json"
    base = {"total": 10, "remoto_pct": 50, "junior_pct": 10, "python": {"pct": 20}, "sueldo_general": None}
    historial.actualizar(archivo, {**base, "fecha": "2026-12-21"})
    historial.actualizar(archivo, {**base, "fecha": "2026-12-14"})
    filas = historial.actualizar(archivo, {**base, "fecha": "2026-12-21", "total": 12})
    assert [f["fecha"] for f in filas] == ["2026-12-14", "2026-12-21"]
    assert filas[-1]["total"] == 12
    assert filas[0]["sueldo_mediano"] is None
