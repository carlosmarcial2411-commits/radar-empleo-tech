"""Convierte una oferta de la API en un registro plano para analizar."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime

SENIORITY_ORDEN = ["Sin experiencia", "Junior", "Semi Senior", "Senior", "Expert"]
_SENIORITY = {
    "no_experience": "Sin experiencia",
    "junior": "Junior",
    "semi_senior": "Semi Senior",
    "senior": "Senior",
    "expert": "Expert",
}
_INGLES = re.compile(r"\b(ingl[eé]s|english)\b", re.IGNORECASE)
_CAMPOS_TEXTO = ("title", "description", "desirable", "functions")

MODALIDADES = {
    "fully_remote": "Remoto global",
    "remote_local": "Remoto local",
    "hybrid": "Híbrido",
    "no_remote": "Presencial",
}


@dataclass
class Oferta:
    id: str
    categoria: str
    seniority: str | None
    sueldo_min: int | None
    sueldo_max: int | None
    modalidad: str
    pais_empresa: str | None
    tecnologias: list[str] = field(default_factory=list)
    publicada: str | None = None
    menciona_ingles: bool = False

    @property
    def sueldo(self) -> float | None:
        """Punto medio del rango publicado (USD brutos por mes)."""
        valores = [v for v in (self.sueldo_min, self.sueldo_max) if v]
        return sum(valores) / len(valores) if valores else None

    @property
    def pide_ingles(self) -> bool:
        """Lo pide como etiqueta o lo menciona en el título, los requisitos o las funciones."""
        return self.menciona_ingles or "English" in self.tecnologias


def _relacion(atributos: dict, clave: str) -> dict:
    valor = atributos.get(clave) or {}
    datos = valor.get("data") if isinstance(valor, dict) else None
    return datos or {}


def normalizar(oferta: dict, categoria: str) -> Oferta:
    a = oferta.get("attributes", {})
    sen = _relacion(a, "seniority").get("attributes", {})
    seniority = _SENIORITY.get(sen.get("locale_key", ""), sen.get("name"))
    empresa = _relacion(a, "company").get("attributes", {})
    tags = (a.get("tags") or {}).get("data") or []
    tecnologias = sorted({t["attributes"]["name"] for t in tags if t.get("attributes", {}).get("name")})
    modalidad = MODALIDADES.get(a.get("remote_modality") or "", "Remoto" if a.get("remote") else "Sin dato")
    publicada = None
    if a.get("published_at"):
        publicada = datetime.fromtimestamp(a["published_at"], tz=UTC).date().isoformat()

    def sueldo(v):
        return int(v) if isinstance(v, (int, float)) and v > 0 else None

    return Oferta(
        id=str(oferta.get("id")),
        categoria=categoria,
        seniority=seniority,
        sueldo_min=sueldo(a.get("min_salary")),
        sueldo_max=sueldo(a.get("max_salary")),
        modalidad=modalidad,
        pais_empresa=empresa.get("country") or None,
        tecnologias=tecnologias,
        publicada=publicada,
        menciona_ingles=any(_INGLES.search(a.get(c) or "") for c in _CAMPOS_TEXTO),
    )
