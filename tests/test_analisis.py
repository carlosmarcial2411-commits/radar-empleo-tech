import pytest

from radar import analisis
from radar.analisis import resumir
from radar.normalizar import normalizar
from tests.conftest import oferta_api


def ofertas(crudas, categoria="programacion"):
    return [normalizar(c, categoria) for c in crudas]


def test_indicadores_generales(ofertas_muestra):
    r = resumir(ofertas(ofertas_muestra), "2026-12-14")
    assert r["total"] == 4
    assert r["con_sueldo_pct"] == 75.0
    assert r["remoto_pct"] == 50.0
    assert r["ingles_pct"] == 50.0
    assert r["junior_pct"] == 25.0
    assert r["fuente"]["url"] == "https://www.getonbrd.com"


def test_ingles_no_cuenta_como_tecnologia(ofertas_muestra):
    r = resumir(ofertas(ofertas_muestra), "2026-12-14")
    nombres = [t["nombre"] for t in r["tecnologias"]]
    assert "English" not in nombres
    assert nombres[:2] == ["Docker", "Python"]  # 2 ofertas cada una: empate ordenado alfabéticamente


def test_foco_python(ofertas_muestra):
    r = resumir(ofertas(ofertas_muestra), "2026-12-14")
    assert r["python"]["ofertas"] == 2
    assert r["python"]["pct"] == 50.0
    acompanan = {t["nombre"] for t in r["python"]["acompanan"]}
    assert acompanan == {"Django", "AWS", "Docker"}


def test_sueldo_solo_con_muestra_suficiente(monkeypatch, ofertas_muestra):
    r = resumir(ofertas(ofertas_muestra), "2026-12-14")
    assert r["sueldo_general"] is None  # 3 sueldos < mínimo de 8
    monkeypatch.setattr(analisis, "MINIMO_PARA_SUELDO", 3)
    r = resumir(ofertas(ofertas_muestra), "2026-12-14")
    assert r["sueldo_general"] == {"n": 3, "mediana": 2500, "p25": 1850, "p75": 3000}


def test_seniority_ordenado_de_menor_a_mayor(ofertas_muestra):
    r = resumir(ofertas(ofertas_muestra), "2026-12-14")
    assert [s["nombre"] for s in r["seniority"]] == ["Junior", "Semi Senior", "Senior"]


def test_sin_ofertas_falla():
    with pytest.raises(ValueError):
        resumir([], "2026-12-14")


def test_cuenta_modalidades():
    crudas = [oferta_api(str(i), modalidad="hybrid") for i in range(3)]
    crudas.append(oferta_api("r", modalidad="fully_remote", remoto=True))
    r = resumir(ofertas(crudas), "2026-12-14")
    assert r["modalidades"][0] == {"nombre": "Híbrido", "ofertas": 3, "pct": 75.0}
