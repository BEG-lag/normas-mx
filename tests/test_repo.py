"""Reglas de estilo del repositorio y del sitio."""

from __future__ import annotations

from pathlib import Path

import pytest

TEXTO = {".py", ".md", ".html", ".css", ".js", ".json", ".yml", ".yaml", ".toml", ".svg", ".csv"}
GUION_LARGO = chr(0x2014)
OMITIR = {".git", ".venv", "dof-diario", ".pytest_cache", ".ruff_cache", "__pycache__"}


def _archivos(raiz: Path) -> list[Path]:
    return [
        p
        for p in raiz.rglob("*")
        if p.is_file() and p.suffix in TEXTO and not OMITIR.intersection(p.parts)
    ]


def test_sin_guion_largo(raiz: Path) -> None:
    con_guion = [
        str(p.relative_to(raiz)) for p in _archivos(raiz) if GUION_LARGO in p.read_text("utf-8")
    ]
    assert con_guion == []


@pytest.mark.parametrize("nombre", ["README.md", "README.es.md"])
def test_readme_con_advertencia_y_logo(raiz: Path, nombre: str) -> None:
    texto = (raiz / nombre).read_text(encoding="utf-8")
    assert "assets/pivotek-logo.svg" in texto
    assert "dof.gob.mx" in texto
    assert "docs/fuentes.md" in texto


def test_sitio_con_logo_y_advertencia(raiz: Path) -> None:
    html = (raiz / "docs" / "index.html").read_text(encoding="utf-8")
    assert "assets/pivotek-logotipo-naranja.svg" in html
    assert "no constituye opinión legal" in html.lower()
    assert "radar-energia" in html
    for archivo in ("app.js", "styles.css", "data/normas.json"):
        assert (raiz / "docs" / archivo).exists()
