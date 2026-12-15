"""Calcula las estadísticas agregadas que publica el tablero.

Solo salen números agregados: ninguna oferta individual se guarda ni se publica.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict

import pandas as pd

from radar.config import CATEGORIAS, MINIMO_PARA_SUELDO
from radar.normalizar import SENIORITY_ORDEN, Oferta

TOP_TECNOLOGIAS = 15
NO_TECNOLOGIAS = {"English"}  # se reporta aparte, como requisito de idioma


def a_tabla(ofertas: list[Oferta]) -> pd.DataFrame:
    filas = []
    for o in ofertas:
        fila = asdict(o)
        fila["sueldo"] = o.sueldo
        fila["pide_ingles"] = o.pide_ingles
        filas.append(fila)
    return pd.DataFrame(filas)


def _mas_frecuentes(conteo: Counter, n: int) -> list[tuple[str, int]]:
    """Las n más frecuentes; los empates se ordenan alfabéticamente para que el resultado sea estable."""
    return sorted(conteo.items(), key=lambda par: (-par[1], par[0]))[:n]


def _pct(parte: int | float, total: int | float) -> float:
    return round(100 * parte / total, 1) if total else 0.0


def _estadisticas_sueldo(serie: pd.Series) -> dict | None:
    s = serie.dropna()
    if len(s) < MINIMO_PARA_SUELDO:
        return None
    return {
        "n": int(len(s)),
        "mediana": int(round(s.median())),
        "p25": int(round(s.quantile(0.25))),
        "p75": int(round(s.quantile(0.75))),
    }


def resumir(ofertas: list[Oferta], fecha: str) -> dict:
    df = a_tabla(ofertas)
    total = len(df)
    if not total:
        raise ValueError("No hay ofertas para analizar")

    con_sueldo = df["sueldo"].notna()
    remotas = df["modalidad"].isin(["Remoto global", "Remoto local", "Remoto"])

    # Modalidad de trabajo, como partes de un todo.
    modalidades = [
        {"nombre": m, "ofertas": int(n), "pct": _pct(n, total)}
        for m, n in df["modalidad"].value_counts().items()
    ]

    # Seniority: cantidad y sueldo.
    seniority = []
    for nivel in SENIORITY_ORDEN:
        grupo = df[df["seniority"] == nivel]
        if grupo.empty:
            continue
        seniority.append(
            {
                "nombre": nivel,
                "ofertas": int(len(grupo)),
                "pct": _pct(len(grupo), total),
                "sueldo": _estadisticas_sueldo(grupo["sueldo"]),
            }
        )

    # Tecnologías más pedidas y su sueldo.
    conteo = Counter(t for ts in df["tecnologias"] for t in ts if t not in NO_TECNOLOGIAS)
    tecnologias = []
    for nombre, n in _mas_frecuentes(conteo, TOP_TECNOLOGIAS):
        grupo = df[df["tecnologias"].apply(lambda ts, nombre=nombre: nombre in ts)]
        tecnologias.append(
            {
                "nombre": nombre,
                "ofertas": int(n),
                "pct": _pct(n, total),
                "sueldo": _estadisticas_sueldo(grupo["sueldo"]),
            }
        )

    categorias = []
    for clave, nombre in CATEGORIAS.items():
        grupo = df[df["categoria"] == clave]
        if grupo.empty:
            continue
        categorias.append(
            {
                "nombre": nombre,
                "ofertas": int(len(grupo)),
                "pct": _pct(len(grupo), total),
                "sueldo": _estadisticas_sueldo(grupo["sueldo"]),
            }
        )
    categorias.sort(key=lambda c: -c["ofertas"])

    paises = [
        {"codigo": c, "ofertas": int(n), "pct": _pct(n, total)}
        for c, n in df["pais_empresa"].dropna().value_counts().head(8).items()
    ]

    # Foco en Python: qué tan pedido es y con qué tecnologías viene.
    con_python = df[df["tecnologias"].apply(lambda ts: "Python" in ts)]
    acompanan = Counter(
        t for ts in con_python["tecnologias"] for t in ts if t not in NO_TECNOLOGIAS | {"Python"}
    )
    python = {
        "ofertas": int(len(con_python)),
        "pct": _pct(len(con_python), total),
        "sueldo": _estadisticas_sueldo(con_python["sueldo"]),
        "acompanan": [
            {"nombre": t, "pct": _pct(n, len(con_python))} for t, n in _mas_frecuentes(acompanan, 8)
        ],
    }

    junior = df["seniority"].isin(["Sin experiencia", "Junior"])
    return {
        "fecha": fecha,
        "fuente": {"nombre": "Get on Board", "url": "https://www.getonbrd.com"},
        "total": total,
        "con_sueldo_pct": _pct(con_sueldo.sum(), total),
        "remoto_pct": _pct(remotas.sum(), total),
        "ingles_pct": _pct(df["pide_ingles"].sum(), total),
        "junior_pct": _pct(junior.sum(), total),
        "sueldo_general": _estadisticas_sueldo(df["sueldo"]),
        "modalidades": modalidades,
        "seniority": seniority,
        "tecnologias": tecnologias,
        "categorias": categorias,
        "paises_empresa": paises,
        "python": python,
    }
