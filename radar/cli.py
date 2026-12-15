"""Línea de comandos: python -m radar actualizar --salida docs/data"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from radar import historial
from radar.analisis import resumir
from radar.api import ClienteGetOnBoard
from radar.config import CATEGORIAS
from radar.normalizar import normalizar


def recolectar(cliente: ClienteGetOnBoard) -> list:
    ofertas, vistas = [], set()
    for categoria in CATEGORIAS:
        for crudo in cliente.ofertas_de_categoria(categoria):
            oferta = normalizar(crudo, categoria)
            if oferta.id in vistas:
                continue
            vistas.add(oferta.id)
            ofertas.append(oferta)
        print(f"  {categoria}: {sum(o.categoria == categoria for o in ofertas)} ofertas")
    return ofertas


def actualizar(salida: Path, cliente: ClienteGetOnBoard | None = None, fecha: str | None = None) -> dict:
    cliente = cliente or ClienteGetOnBoard()
    print("Recolectando ofertas publicadas en Get on Board...")
    ofertas = recolectar(cliente)
    resumen = resumir(ofertas, fecha or date.today().isoformat())
    salida.mkdir(parents=True, exist_ok=True)
    (salida / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding="utf-8")
    historial.actualizar(salida / "historial.json", resumen)
    print(f"Listo: {resumen['total']} ofertas en {cliente.pedidos} pedidos -> {salida}")
    return resumen


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="radar", description="Radar del mercado laboral tech (Get on Board)")
    sub = p.add_subparsers(dest="comando", required=True)
    a = sub.add_parser("actualizar", help="Recolecta ofertas y regenera las estadísticas")
    a.add_argument("--salida", type=Path, default=Path("docs/data"))
    args = p.parse_args(argv)
    if args.comando == "actualizar":
        actualizar(args.salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
