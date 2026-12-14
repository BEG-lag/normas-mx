"""Reconoce y normaliza claves de NOM tal como aparecen en los títulos del DOF.

Los títulos traen la clave con muchas variantes de captura: ``PROY-NOM035ENER2024``,
``NOM- 059-SSA1-2015``, ``NOM-022-SCT3- 2011``, ``NOM-021/3- SCT3-2010``,
``PROY-NOM-011-SICT2/2025`` o ``NOM-040-SCT-2-2012``. Este módulo las lleva a una forma
canónica (``NOM-059-SSA1-2015``) y calcula la *serie* a la que pertenecen (número más
autoridad, sin año), que es lo que une un proyecto con su norma definitiva.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Una autoridad se escribe como siglas con un dígito opcional (SSA1, SCT3, SICT2) y puede ser
# conjunta, con diagonal o con guion (ENER/SE, SCFI/SSA1, SAG-ZOO, SCT-SEMAR-ARTF). "SCT-2" es
# una variante vieja de "SCT2".
_SIGLA = r"[A-Z]{2,12}\d?(?:-\d(?=[-/]))?"
_CODE = rf"{_SIGLA}(?:[-/]{_SIGLA})*"

_CLAVE_RE = re.compile(
    r"(?<![A-Z0-9])"
    r"(?P<proy>PROY-?)?"
    r"NOM-?(?P<em>EM-?)?"
    # La parte de una norma va con guion o diagonal: NOM-036-1-STPS-2018, NOM-021/3-SCT3-2010.
    r"(?P<num>\d{1,3}(?:[/-]\d{1,2}(?=-[A-Z]))?)-?"
    rf"(?P<code>{_CODE})"
    r"[-/]?(?P<year>(?:19|20)\d{2})(?!\d)"
)

# Las dependencias cambiaron de siglas sin cambiar la numeración de sus normas. Para unir las
# ediciones de una misma serie se usa la sigla actual. La clave original se conserva siempre.
ALIAS = {
    "SCFI": "SE",
    "SCT": "SICT",
    "SCT1": "SICT1",
    "SCT2": "SICT2",
    "SCT3": "SICT3",
    "SCT4": "SICT4",
    "SAGARPA": "SAG",
    "SAGAR": "SAG",
    "SECOFI": "SE",
}


@dataclass(frozen=True)
class Clave:
    """Una clave de NOM reconocida en un texto."""

    proyecto: bool
    emergencia: bool
    numero: str
    autoridad: str
    anio: int
    original: str
    inicio: int

    @property
    def canonica(self) -> str:
        prefix = "PROY-NOM-" if self.proyecto else "NOM-"
        if self.emergencia:
            prefix += "EM-"
        return f"{prefix}{self.numero}-{self.autoridad}-{self.anio}"

    @property
    def edicion(self) -> str:
        """La clave sin el prefijo de proyecto: identifica la edición de la norma."""
        prefix = "NOM-EM-" if self.emergencia else "NOM-"
        return f"{prefix}{self.numero}-{self.autoridad}-{self.anio}"

    @property
    def serie(self) -> str:
        """Número y autoridad, sin año: une proyectos, ediciones y modificaciones."""
        prefix = "NOM-EM-" if self.emergencia else "NOM-"
        return f"{prefix}{self.numero}-{serie_autoridad(self.autoridad)}"


def _numero(raw: str) -> str:
    base, _, sub = raw.replace("/", "-").partition("-")
    base = base.zfill(3)
    return f"{base}-{sub}" if sub else base


def _autoridad(raw: str) -> str:
    # "SCT-2" (con guion) es la grafía antigua de "SCT2"; las autoridades conjuntas se unen con
    # diagonal, como las escribe el DOF desde 2025 (ENER/SE).
    raw = re.sub(r"-(\d)(?=$|[-/])", r"\1", raw)
    return "/".join(p for p in re.split(r"[-/]", raw) if p)


def serie_autoridad(autoridad: str) -> str:
    return "/".join(ALIAS.get(part, part) for part in autoridad.split("/"))


def _limpia(texto: str) -> str:
    """Quita los espacios que la captura del DOF mete dentro de las claves."""
    texto = texto.replace("‐", "-").replace("‑", "-").replace("–", "-")
    texto = texto.replace(chr(0xAD), "")  # guion suave
    # "NOM- 059", "SCT3- 2011", "SEMARNAT -2025", "Auto- tanque": junta guion y palabra.
    texto = re.sub(r"(?<=[A-Z0-9])\s*-\s+(?=[A-Z0-9])", "-", texto)
    texto = re.sub(r"(?<=[A-Z0-9])\s+-(?=[A-Z0-9])", "-", texto)
    return texto


def busca(texto: str) -> list[Clave]:
    """Todas las claves de NOM del texto, en orden de aparición y sin repetir."""
    limpio = _limpia(texto)
    vistas: set[str] = set()
    claves: list[Clave] = []
    for m in _CLAVE_RE.finditer(limpio):
        clave = Clave(
            proyecto=bool(m.group("proy")),
            emergencia=bool(m.group("em")),
            numero=_numero(m.group("num")),
            autoridad=_autoridad(m.group("code")),
            anio=int(m.group("year")),
            original=m.group(0),
            inicio=m.start(),
        )
        if clave.canonica in vistas:
            continue
        vistas.add(clave.canonica)
        claves.append(clave)
    return claves


def texto_limpio(texto: str) -> str:
    return _limpia(texto)
