"""Plazos de consulta pública, vigencia por fecha y feeds de alertas."""

from __future__ import annotations

import json
import xml.dom.minidom
from datetime import date
from typing import Any

import pytest

from normas_mx.catalogo import construye, lee_dof
from normas_mx.consulta import busca_plazo
from normas_mx.feeds import atom

from .conftest import FIXTURES

PUB = date(2026, 12, 8)


@pytest.mark.parametrize(
    ("texto", "hasta"),
    [
        (
            "se publica a efecto de que las personas interesadas, dentro de los 60 días naturales "
            "contados a partir de la fecha de publicación de este aviso, emitan sus comentarios",
            date(2027, 2, 5),
        ),
        (
            "dentro de los 60 días naturales siguientes a la fecha de la publicación del Aviso, "
            "presenten sus comentarios",
            date(2027, 2, 6),
        ),
        (
            "a efecto de que dentro de los siguientes 60 días naturales los interesados presenten "
            "sus comentarios ante el Comité",
            date(2027, 2, 6),
        ),
        (
            "dentro del plazo de sesenta días naturales contados a partir del día siguiente a la "
            "fecha de su publicación, presenten sus comentarios",
            date(2027, 2, 6),
        ),
    ],
)
def test_plazo_de_comentarios(texto: str, hasta: date) -> None:
    plazo = busca_plazo(texto, PUB)
    assert plazo is not None
    assert plazo.hasta == hasta


def test_plazo_que_no_es_de_comentarios() -> None:
    assert busca_plazo("deberá responder dentro de los 10 días hábiles siguientes.", PUB) is None


@pytest.fixture(scope="module")
def catalogo() -> dict[str, Any]:
    notas, meta = lee_dof(FIXTURES / "dof")
    vigor = json.loads((FIXTURES / "vigor.json").read_text(encoding="utf-8"))
    se = json.loads((FIXTURES / "catalogo_se.json").read_text(encoding="utf-8"))
    plazos = json.loads((FIXTURES / "consulta.json").read_text(encoding="utf-8"))
    return construye(notas, meta, vigor, date(2026, 12, 14), se, plazos)


@pytest.fixture(scope="module")
def serie(catalogo: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {n["serie"]: n for n in catalogo["normas"]}


def test_consulta_abierta(serie: dict[str, Any]) -> None:
    c = serie["NOM-264-SE"]["consulta"]
    assert c == {
        "clave": "PROY-NOM-264-SE-2026",
        "aviso": "2026-12-09",
        "hasta": "2027-02-06",
        "abierta": True,
        "url": "https://dof.gob.mx/nota_detalle.php?codigo=5807128&fecha=09/12/2026",
    }
    proyecto = serie["NOM-264-SE"]["eventos"][0]
    assert proyecto["comentarios_hasta"] == "2027-02-06"


def test_consulta_cerrada_y_sin_proyecto_en_curso(serie: dict[str, Any]) -> None:
    # El proyecto de NOM-035-ENER ya se publicó como norma definitiva: no hay consulta en curso.
    assert serie["NOM-035-ENER"]["consulta"] is None
    assert serie["NOM-001-CONAGUA"]["consulta"]["abierta"] is False


def test_vigencia_de_cada_edicion(serie: dict[str, Any]) -> None:
    v = serie["NOM-137-SEMARNAT"]["vigencias"]
    assert v == [
        {
            "clave": "NOM-137-SEMARNAT-2013",
            "desde": "2014-04-21",
            "desde_aproximado": False,
            "hasta": "2026-03-01",
            "motivo_fin": "cancelada por NOM-019-ASEA-2024",
            "fin_sin_fecha": False,
        }
    ]
    assert serie["NOM-019-ASEA"]["vigencias"][0]["desde"] == "2026-03-01"


def test_vigencia_de_emergencia(serie: dict[str, Any]) -> None:
    v = serie["NOM-EM-006-ASEA"]["vigencias"][0]
    assert (v["desde"], v["hasta"]) == ("2025-10-04", "2026-10-04")


def test_feed_atom_valido(catalogo: dict[str, Any]) -> None:
    texto = atom(catalogo, "energia")
    doc = xml.dom.minidom.parseString(texto.encode("utf-8"))
    titulos = [e.firstChild.data for e in doc.getElementsByTagName("title")]
    assert titulos[0] == "normas-mx · Energía"
    assert any("PROY-NOM-264-SE-2026" in t for t in titulos)
    assert "Comentarios hasta el 2027-02-06" in texto
    # Es determinista: no depende de la hora en que se genera.
    assert texto == atom(catalogo, "energia")
