from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from normas_mx.catalogo import construye, lee_dof

RAIZ = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).parent / "fixtures"
HOY = date(2026, 12, 14)


@pytest.fixture(scope="session")
def raiz() -> Path:
    return RAIZ


@pytest.fixture(scope="session")
def catalogo_fixture() -> dict[str, Any]:
    notas, meta = lee_dof(FIXTURES / "dof")
    vigor = json.loads((FIXTURES / "vigor.json").read_text(encoding="utf-8"))
    return construye(notas, meta, vigor, HOY)


@pytest.fixture(scope="session")
def por_serie(catalogo_fixture: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {n["serie"]: n for n in catalogo_fixture["normas"]}


@pytest.fixture(scope="session")
def schema() -> dict[str, Any]:
    return json.loads((RAIZ / "schema" / "normas.schema.json").read_text(encoding="utf-8"))
