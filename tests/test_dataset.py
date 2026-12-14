"""Valida los datos publicados en data/ y docs/data/."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any

import jsonschema
import pytest

from normas_mx.catalogo import RADAR_DESDE
from normas_mx.cli import csv_eventos, csv_normas


@pytest.fixture(scope="module")
def catalogo(raiz: Path) -> dict[str, Any]:
    return json.loads((raiz / "data" / "normas.json").read_text(encoding="utf-8"))


def test_cumple_el_esquema(catalogo: dict[str, Any], schema: dict[str, Any]) -> None:
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(
        catalogo
    )


def test_series_unicas_y_totales(catalogo: dict[str, Any]) -> None:
    series = [n["serie"] for n in catalogo["normas"]]
    assert len(series) == len(set(series))
    t = catalogo["totales"]
    assert t["normas"] == len(series)
    assert t["eventos"] == sum(len(n["eventos"]) for n in catalogo["normas"])
    assert sum(t["por_estatus"].values()) == t["normas"]
    assert t["energia"] == sum(n["energia"] for n in catalogo["normas"])


def test_eventos_en_orden_y_dentro_de_la_cobertura(catalogo: dict[str, Any]) -> None:
    desde = catalogo["fuente"]["cobertura_desde"]
    hasta = catalogo["fuente"]["cobertura_hasta"]
    for n in catalogo["normas"]:
        fechas = [e["fecha"] for e in n["eventos"]]
        assert fechas == sorted(fechas), n["serie"]
        for e in n["eventos"]:
            if not e["derivado"] and e["fuente"] == "dof_diario":
                assert desde <= e["fecha"] <= hasta, (n["serie"], e["fecha"])


def test_reglas_de_estatus_coherentes(catalogo: dict[str, Any]) -> None:
    hoy = catalogo["estatus_al"]
    for n in catalogo["normas"]:
        if n["estatus"] == "por_entrar_en_vigor" and n["estatus_regla"] != "catalogo_se":
            assert n["entrada_en_vigor"] > hoy
        if n["estatus_regla"] == "publicada_y_en_vigor":
            assert n["entrada_en_vigor"] <= hoy
        if n["estatus"] == "en_proyecto":
            assert n["publicada"] is None
        if n["radar_energia"]:
            assert n["energia"]
            assert n["ultima_mencion"] >= RADAR_DESDE.isoformat()


def test_el_sitio_usa_los_mismos_datos(raiz: Path, catalogo: dict[str, Any]) -> None:
    sitio = json.loads((raiz / "docs" / "data" / "normas.json").read_text(encoding="utf-8"))
    assert sitio == catalogo


def test_csv_al_dia(raiz: Path, catalogo: dict[str, Any]) -> None:
    assert (raiz / "data" / "normas.csv").read_text(encoding="utf-8") == csv_normas(catalogo)
    assert (raiz / "data" / "eventos.csv").read_text(encoding="utf-8") == csv_eventos(catalogo)
    filas = list(csv.DictReader(io.StringIO(csv_normas(catalogo))))
    assert len(filas) == catalogo["totales"]["normas"]


def test_meta(raiz: Path, catalogo: dict[str, Any]) -> None:
    meta = json.loads((raiz / "data" / "meta.json").read_text(encoding="utf-8"))
    assert meta["totales"] == catalogo["totales"]
    assert meta["fuente"] == catalogo["fuente"]


def test_cache_de_vigor(raiz: Path) -> None:
    vigor = json.loads((raiz / "data" / "vigor.json").read_text(encoding="utf-8"))
    for nota, dato in vigor.items():
        assert nota.isdigit()
        assert set(dato) == {"fecha", "regla", "frase", "estimada"}
        if dato["fecha"] is None:
            assert dato["regla"] in {"sin texto", "sin frase", "sin regla"}


def test_cache_de_consulta(raiz: Path) -> None:
    consulta = json.loads((raiz / "data" / "consulta.json").read_text(encoding="utf-8"))
    for nota, dato in consulta.items():
        assert nota.isdigit()
        assert set(dato) == {"hasta", "dias", "regla", "frase", "estimada"}


def test_feeds_al_dia(raiz: Path, catalogo: dict[str, Any]) -> None:
    from normas_mx.feeds import atom

    for sector in [None, *catalogo["etiquetas"]["sectores"]]:
        archivo = raiz / "docs" / "feeds" / f"{sector or 'todas'}.xml"
        assert archivo.read_text(encoding="utf-8") == atom(catalogo, sector)
