"""Reglas de estatus sobre un sumario reducido con notas reales del DOF."""

from __future__ import annotations

import json
from datetime import date
from typing import Any

import jsonschema

from normas_mx.catalogo import construye, lee_dof

from .conftest import FIXTURES


def test_ciclo_completo_proyecto_respuesta_definitiva(por_serie: dict[str, Any]) -> None:
    n = por_serie["NOM-035-ENER"]
    assert [e["tipo"] for e in n["eventos"]] == [
        "proyecto",
        "respuesta_comentarios",
        "definitiva",
        "entrada_en_vigor",
    ]
    assert n["estatus"] == "vigente"
    assert n["confianza"] == "alta"
    assert n["publicada"] == "2025-08-20"
    assert n["entrada_en_vigor"] == "2026-02-16"
    assert n["brecha_de_dato"] is False
    assert n["energia"] is True
    # radar-energia archiva desde el 20-08-2026; esta norma no tiene actividad desde entonces.
    assert n["radar_energia"] is None
    assert [e["clave"] for e in n["ediciones"]] == ["PROY-NOM-035-ENER-2024", "NOM-035-ENER-2025"]


def test_por_entrar_en_vigor_antes_de_la_fecha() -> None:
    notas, meta = lee_dof(FIXTURES / "dof")
    vigor = json.loads((FIXTURES / "vigor.json").read_text(encoding="utf-8"))
    antes = {n["serie"]: n for n in construye(notas, meta, vigor, date(2026, 1, 1))["normas"]}
    assert antes["NOM-035-ENER"]["estatus"] == "por_entrar_en_vigor"
    # Antes de que NOM-019-ASEA-2024 entre en vigor, la norma que sustituye sigue vigente.
    assert antes["NOM-137-SEMARNAT"]["estatus"] == "vigente"
    assert "Será cancelada por NOM-019-ASEA-2024" in antes["NOM-137-SEMARNAT"]["estatus_detalle"]


def test_cancelacion_por_sustitucion_surte_efectos_con_la_nueva(por_serie: dict[str, Any]) -> None:
    n = por_serie["NOM-137-SEMARNAT"]
    assert n["estatus"] == "cancelada"
    assert n["estatus_regla"] == "sustitucion"
    cancelacion = next(e for e in n["eventos"] if e["tipo"] == "cancelacion")
    assert cancelacion["por"] == "NOM-019-ASEA-2024"
    assert cancelacion["surte_efectos"] == "2026-03-01"
    # El proyecto de 2025 ya la proponía cancelar.
    assert n["eventos"][0]["tipo"] == "cancelacion_propuesta"


def test_aviso_de_cancelacion(por_serie: dict[str, Any]) -> None:
    n = por_serie["NOM-022-SICT3"]
    assert (n["estatus"], n["estatus_regla"], n["confianza"]) == (
        "cancelada",
        "cancelacion",
        "alta",
    )
    assert n["clave"] == "NOM-022-SCT3-2011"  # se conserva la sigla original


def test_emergencia_vence_a_los_seis_meses_mas_prorroga(por_serie: dict[str, Any]) -> None:
    n = por_serie["NOM-EM-006-ASEA"]
    assert n["emergencia"] is True
    assert n["vence"] == "2026-10-04"
    assert n["estatus"] == "cancelada"
    assert n["estatus_regla"] == "emergencia_vencida"
    assert "[ESTIMADO]" in n["estatus_detalle"]


def test_norma_anterior_a_2025_con_actos_posteriores(por_serie: dict[str, Any]) -> None:
    n = por_serie["NOM-040-SICT2"]
    assert (n["estatus"], n["estatus_regla"], n["confianza"]) == (
        "vigente",
        "acto_posterior",
        "media",
    )
    assert n["brecha_de_dato"] is True
    assert "[SUPUESTO]" in n["estatus_detalle"]
    assert "[BRECHA DE DATO]" in n["brecha_motivo"]


def test_proyecto_de_modificacion_y_de_cancelacion(por_serie: dict[str, Any]) -> None:
    for serie in ("NOM-001-CONAGUA", "NOM-077-SSA1"):
        n = por_serie[serie]
        assert n["estatus"] == "vigente"
        assert n["proyecto_en_curso"] is True


def test_solo_proyecto(por_serie: dict[str, Any]) -> None:
    n = por_serie["NOM-264-SE"]
    assert (n["estatus"], n["proyecto_en_curso"]) == ("en_proyecto", True)
    assert "energia" in n["sectores"]  # recipientes para gas L.P., aunque la emita Economía
    assert n["radar_energia"] == "https://beg-lag.github.io/radar-energia/?q=NOM-264-SE"


def test_proyecto_que_cancela_un_proyecto_anterior(por_serie: dict[str, Any]) -> None:
    n = por_serie["NOM-211-SE/ASEA"]
    assert (n["estatus"], n["estatus_regla"]) == ("cancelada", "proyecto_cancelado")
    assert por_serie["NOM-009-SESH"]["estatus"] == "vigente"  # solo se propone cancelarla


def test_sin_texto_no_inventa_la_fecha(por_serie: dict[str, Any]) -> None:
    n = por_serie["NOM-005-STPS"]
    assert n["entrada_en_vigor"] is None
    assert n["estatus_regla"] == "publicada_sin_fecha_de_vigor"
    assert "[BRECHA DE DATO]" in n["estatus_detalle"]


def test_nota_repetida_se_cuenta_una_vez(por_serie: dict[str, Any]) -> None:
    assert len(por_serie["NOM-006-CONAGUA"]["eventos"]) == 1


def test_fixture_cumple_el_esquema(
    catalogo_fixture: dict[str, Any], schema: dict[str, Any]
) -> None:
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(
        catalogo_fixture
    )
