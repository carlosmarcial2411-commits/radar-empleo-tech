"""Datos de prueba inventados, con la misma forma que la API de Get on Board."""

from __future__ import annotations

import httpx
import pytest

_SEN_KEYS = {
    "Sin experiencia": "no_experience",
    "Junior": "junior",
    "Semi Senior": "semi_senior",
    "Senior": "senior",
    "Expert": "expert",
}


def oferta_api(
    id: str,
    seniority: str | None = "Senior",
    sueldo: tuple[int | None, int | None] = (None, None),
    modalidad: str | None = "hybrid",
    remoto: bool = False,
    pais: str | None = "CL",
    tags: tuple[str, ...] = (),
) -> dict:
    atributos = {
        "title": f"Oferta {id}",
        "min_salary": sueldo[0],
        "max_salary": sueldo[1],
        "remote": remoto,
        "remote_modality": modalidad,
        "published_at": 1797251986,
        "company": {"data": {"id": "empresa", "attributes": {"name": "Empresa", "country": pais}}},
        "tags": {"data": [{"id": t.lower(), "attributes": {"name": t}} for t in tags]},
    }
    if seniority:
        atributos["seniority"] = {
            "data": {"id": "1", "attributes": {"name": seniority, "locale_key": _SEN_KEYS[seniority]}}
        }
    return {"id": id, "type": "job", "attributes": atributos, "links": {"public_url": f"https://x/{id}"}}


def transporte(paginas_por_categoria: dict[str, list[list[dict]]], fallas_429: int = 0):
    """MockTransport que sirve páginas por categoría y opcionalmente responde 429 al principio."""
    estado = {"fallas": fallas_429, "pedidos": []}

    def manejar(request: httpx.Request) -> httpx.Response:
        estado["pedidos"].append(str(request.url))
        if estado["fallas"]:
            estado["fallas"] -= 1
            return httpx.Response(429, headers={"Retry-After": "1"})
        categoria = request.url.path.split("/")[-2]
        paginas = paginas_por_categoria.get(categoria, [[]])
        pagina = int(request.url.params.get("page", 1))
        return httpx.Response(
            200,
            json={"data": paginas[pagina - 1], "meta": {"page": pagina, "total_pages": len(paginas)}},
        )

    return httpx.MockTransport(manejar), estado


@pytest.fixture
def ofertas_muestra() -> list[dict]:
    return [
        oferta_api("a", "Junior", (1000, 1400), "fully_remote", True, "US", ("Python", "Django", "English")),
        oferta_api("b", "Senior", (3000, 4000), "remote_local", True, "CL", ("Python", "AWS", "Docker")),
        oferta_api("c", "Semi Senior", (None, None), "hybrid", False, "CL", ("JavaScript", "React")),
        oferta_api("d", "Senior", (2500, None), "no_remote", False, "MX", ("Java", "Docker", "English")),
    ]
