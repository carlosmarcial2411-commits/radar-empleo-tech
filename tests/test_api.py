import httpx
import pytest

from radar.api import ClienteGetOnBoard, ErrorAPI
from tests.conftest import oferta_api, transporte


def cliente_con(t) -> tuple[ClienteGetOnBoard, list[float]]:
    esperas: list[float] = []
    http = httpx.Client(transport=t, base_url="https://api.test")
    return ClienteGetOnBoard(http, pausa=0.5, dormir=esperas.append), esperas


def test_recorre_todas_las_paginas():
    t, estado = transporte({"programacion": [[oferta_api("a"), oferta_api("b")], [oferta_api("c")]]})
    cliente, esperas = cliente_con(t)
    ids = [o["id"] for o in cliente.ofertas_de_categoria("programacion")]
    assert ids == ["a", "b", "c"]
    assert len(estado["pedidos"]) == 2
    assert "page=2" in estado["pedidos"][1]
    assert esperas == [0.5]  # pausa entre pedidos, nunca antes del primero


def test_pide_tags_seniority_y_empresa():
    t, estado = transporte({"programacion": [[]]})
    cliente, _ = cliente_con(t)
    list(cliente.ofertas_de_categoria("programacion"))
    assert "expand" in estado["pedidos"][0]
    assert "tags" in httpx.URL(estado["pedidos"][0]).params["expand"]


def test_reintenta_ante_429_respetando_retry_after():
    t, estado = transporte({"programacion": [[oferta_api("a")]]}, fallas_429=2)
    cliente, esperas = cliente_con(t)
    assert [o["id"] for o in cliente.ofertas_de_categoria("programacion")] == ["a"]
    assert len(estado["pedidos"]) == 3
    assert esperas.count(1.0) == 2


def test_error_si_la_api_falla():
    t = httpx.MockTransport(lambda r: httpx.Response(404))
    cliente, _ = cliente_con(t)
    with pytest.raises(ErrorAPI):
        list(cliente.ofertas_de_categoria("no-existe"))
