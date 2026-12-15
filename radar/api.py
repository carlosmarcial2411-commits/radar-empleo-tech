"""Cliente de la API pública de Get on Board.

Respeta el límite de pedidos con una pausa fija entre pedidos y, si la API
responde 429, espera lo que indique Retry-After antes de reintentar.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterator

import httpx

from radar.config import BASE_URL, PAUSA_ENTRE_PEDIDOS, POR_PAGINA, REINTENTOS, USER_AGENT

EXPAND = '["company","tags","seniority"]'


class ErrorAPI(RuntimeError):
    pass


class ClienteGetOnBoard:
    def __init__(
        self,
        cliente: httpx.Client | None = None,
        pausa: float = PAUSA_ENTRE_PEDIDOS,
        dormir: Callable[[float], None] = time.sleep,
    ) -> None:
        self._http = cliente or httpx.Client(
            base_url=BASE_URL, headers={"User-Agent": USER_AGENT}, timeout=30
        )
        self._pausa = pausa
        self._dormir = dormir
        self.pedidos = 0

    def _get(self, ruta: str, params: dict) -> dict:
        for intento in range(REINTENTOS + 1):
            if self.pedidos:
                self._dormir(self._pausa)
            self.pedidos += 1
            r = self._http.get(ruta, params=params)
            if r.status_code == 429 and intento < REINTENTOS:
                espera = float(r.headers.get("Retry-After", 5 * (intento + 1)))
                self._dormir(espera)
                continue
            if r.status_code >= 500 and intento < REINTENTOS:
                self._dormir(2 * (intento + 1))
                continue
            if r.status_code != 200:
                raise ErrorAPI(f"{ruta} respondió {r.status_code}")
            return r.json()
        raise ErrorAPI(f"{ruta}: sin respuesta válida tras {REINTENTOS} reintentos")

    def ofertas_de_categoria(self, categoria: str) -> Iterator[dict]:
        """Recorre todas las páginas de ofertas publicadas de una categoría."""
        pagina = 1
        while True:
            datos = self._get(
                f"/categories/{categoria}/jobs",
                {"per_page": POR_PAGINA, "page": pagina, "expand": EXPAND},
            )
            yield from datos.get("data", [])
            total = datos.get("meta", {}).get("total_pages", 1)
            if pagina >= total:
                break
            pagina += 1
