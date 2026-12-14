"""Lectura de fichas del Catálogo Mexicano de Normas y su integración al catálogo."""

from __future__ import annotations

import json
from datetime import date
from typing import Any

import jsonschema
import pytest

from normas_mx.catalogo import construye, lee_dof
from normas_mx.catalogo_se import lee_ficha, normaliza

from .conftest import FIXTURES, HOY

FICHA = {
    "id": 1,
    "slug": "nom-151-scfi-2016",
    "modified": "2026-12-04T10:00:00",
    "title": {"rendered": "NOM-151-SCFI-2016"},
    "content": {
        "rendered": """
<a class="wp-block-button__link" href="https://dof.gob.mx/nota_detalle.php?codigo=5478024&#038;fecha=30/03/2017#gsc.tab=0">Publicación en el DOF</a>
<h3 class="wp-block-heading">Información principal</h3>
<p><strong>Clave de la Norma:</strong> NOM-151-SCFI-2016</p>
<p><strong>Título de la Norma:</strong> Requisitos para la conservación de mensajes de datos.</p>
<p><strong>Estado de la Norma:</strong> Vigente</p>
<p><strong>Fecha de publicación en el DOF:</strong> 30/3/2017</p>
<p><strong>Fecha de entrada en vigor:</strong> 26/9/2017</p>
<p><strong>Producto, servicio, proceso o sistema:</strong> Mensajes de datos</p>
<p><strong>Dependencia(s):</strong> <ul><li>Secretaría de Economía</li></ul></p>
<p><strong>Comité que desarrolló la Norma:</strong> <ul><li>Comité de Economía</li></ul></p>
<p><h3>Historial Documental de la Norma</h3> <ul>
<li><p>PROYECTO de Norma Oficial Mexicana PROY-NOM-151-SCFI-2015, Requisitos.</p>
<a href="https://dof.gob.mx/nota_detalle.php?codigo=5436166&#038;fecha=06/05/2016#gsc.tab=0"> Enlace</a></li>
<li><p>RESPUESTAS a los comentarios del PROY-NOM-151-SCFI-2015.</p>
<a href="https://platiica.economia.gob.mx/wp-content/uploads/respuesta.pdf"> Enlace</a></li>
</ul></p>
<p><h3>Bibliografía</h3> <ul><li><p>Texto que no se copia.</li></ul></p>
<p><h3>Histórico de cancelaciones</h3> <ul>NOM-151-SCFI-2002</ul></p>
<!-- wp:buttons -->
"""
    },
}


def test_lee_ficha_solo_hechos() -> None:
    f = lee_ficha(FICHA)
    assert f is not None
    assert f["clave"] == "NOM-151-SCFI-2016"
    assert f["estado"] == "vigente"
    assert (f["publicada"], f["entrada_en_vigor"]) == ("2017-03-30", "2017-09-26")
    assert f["dependencias"] == ["Secretaría de Economía"]
    assert f["ficha"] == "https://platiica.economia.gob.mx/normalizacion/nom-151-scfi-2016/"
    assert (
        f["publicacion_dof"]
        == "https://dof.gob.mx/nota_detalle.php?codigo=5478024&fecha=30/03/2017"
    )
    # Solo las publicaciones con liga al DOF; el PDF de la Secretaría no trae fecha oficial.
    assert f["historial"] == [
        {
            "fecha": "2016-05-06",
            "titulo": "PROYECTO de Norma Oficial Mexicana PROY-NOM-151-SCFI-2015, Requisitos.",
            "url": "https://dof.gob.mx/nota_detalle.php?codigo=5436166&fecha=06/05/2016",
            "nota": 5436166,
        }
    ]
    assert f["cancela"] == ["NOM-151-SCFI-2002"]
    assert "Bibliografía" not in json.dumps(f, ensure_ascii=False)


def test_ignora_las_nmx() -> None:
    nmx = {**FICHA, "title": {"rendered": "NMX-AA-001-SCFI-2019"}, "content": {"rendered": ""}}
    assert lee_ficha(nmx) is None
    assert normaliza([nmx, FICHA], date(2026, 12, 14))["normas"][0]["clave"] == "NOM-151-SCFI-2016"


@pytest.fixture(scope="module")
def integrado() -> dict[str, Any]:
    notas, meta = lee_dof(FIXTURES / "dof")
    vigor = json.loads((FIXTURES / "vigor.json").read_text(encoding="utf-8"))
    se = json.loads((FIXTURES / "catalogo_se.json").read_text(encoding="utf-8"))
    return construye(notas, meta, vigor, HOY, se)


@pytest.fixture(scope="module")
def serie(integrado: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {n["serie"]: n for n in integrado["normas"]}


def test_norma_solo_en_el_catalogo(serie: dict[str, Any]) -> None:
    n = serie["NOM-151-SE"]
    assert n["fuentes"] == ["catalogo_se"]
    assert (n["estatus"], n["confianza"]) == ("vigente", "alta")
    assert n["entrada_en_vigor"] == "2017-09-26"
    assert (
        n["catalogo_se_url"] == "https://platiica.economia.gob.mx/normalizacion/nom-151-scfi-2016/"
    )
    tipos = [e["tipo"] for e in n["eventos"]]
    assert tipos[0] == "proyecto"
    assert "definitiva" in tipos
    assert "entrada_en_vigor" in tipos
    # La edición de 2002 queda cancelada por la de 2016.
    assert any(e["tipo"] == "cancelacion" and e["por"] == "NOM-151-SCFI-2016" for e in n["eventos"])


def test_el_catalogo_cierra_la_brecha_anterior_a_2025(serie: dict[str, Any]) -> None:
    n = serie["NOM-040-SICT2"]
    assert (n["estatus"], n["confianza"]) == ("vigente", "alta")
    assert n["publicada"] == "2013-03-20"
    assert n["fuentes"] == ["catalogo_se", "dof_diario"]
    assert n["catalogo_se"]["estado"] == "Vigente"


def test_lo_del_dof_desde_2025_no_se_duplica(serie: dict[str, Any]) -> None:
    n = serie["NOM-035-ENER"]
    assert [e["fuente"] for e in n["eventos"] if not e["derivado"]] == ["dof_diario"] * 3
    assert n["discrepancia"] is False


def test_estado_del_catalogo_manda_sobre_un_calculo_debil(serie: dict[str, Any]) -> None:
    n = serie["NOM-142-SE"]
    assert n["estatus"] == "por_entrar_en_vigor"
    assert n["estatus_regla"] == "catalogo_se"
    assert "Pendiente" in n["estatus_detalle"]


def test_integrado_cumple_el_esquema(integrado: dict[str, Any], schema: dict[str, Any]) -> None:
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(
        integrado
    )
    assert integrado["fuente"]["catalogo_se"]["consultado"] == "2026-12-14"
