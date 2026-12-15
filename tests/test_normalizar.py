from radar.normalizar import normalizar
from tests.conftest import oferta_api


def test_campos_basicos():
    crudo = oferta_api("a", "Junior", (1000, 1400), "fully_remote", True, "US", ("Python", "English"))
    o = normalizar(crudo, "programacion")
    assert o.id == "a"
    assert o.categoria == "programacion"
    assert o.seniority == "Junior"
    assert o.modalidad == "Remoto global"
    assert o.pais_empresa == "US"
    assert o.tecnologias == ["English", "Python"]
    assert o.pide_ingles
    assert o.publicada == "2026-12-14"


def test_sueldo_es_el_punto_medio_o_el_unico_valor():
    assert normalizar(oferta_api("a", sueldo=(1000, 1400)), "x").sueldo == 1200
    assert normalizar(oferta_api("a", sueldo=(2500, None)), "x").sueldo == 2500
    assert normalizar(oferta_api("a", sueldo=(None, None)), "x").sueldo is None
    assert normalizar(oferta_api("a", sueldo=(0, 0)), "x").sueldo is None


def test_tolera_datos_faltantes():
    crudo = oferta_api("a", seniority=None, modalidad=None, remoto=True, pais=None)
    crudo["attributes"]["tags"] = None
    o = normalizar(crudo, "x")
    assert o.seniority is None
    assert o.modalidad == "Remoto"
    assert o.pais_empresa is None
    assert o.tecnologias == []


def test_detecta_ingles_en_el_texto_de_la_oferta():
    crudo = oferta_api("a", tags=("Python",))
    assert not normalizar(crudo, "x").pide_ingles
    crudo["attributes"]["description"] = "<li>Nivel de Inglés B2 para reuniones</li>"
    assert normalizar(crudo, "x").pide_ingles
    crudo["attributes"]["description"] = "<li>Advanced English required</li>"
    assert normalizar(crudo, "x").pide_ingles


def test_no_confunde_palabras_parecidas():
    crudo = oferta_api("a")
    crudo["attributes"]["description"] = "Trabajarás con Englishtown y el equipo inglesito"
    assert not normalizar(crudo, "x").pide_ingles
