"""Clasifica cada nota del DOF que menciona una NOM según el acto que publica."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import replace

from .clave import Clave, busca, texto_limpio

# Tipos de evento, en el orden en que suelen ocurrir en la vida de una norma.
TIPOS = {
    "proyecto": "Proyecto o aviso de consulta pública",
    "proyecto_modificacion": "Proyecto de modificación",
    "proyecto_cancelacion": "Proyecto de cancelación",
    "respuesta_comentarios": "Respuesta a comentarios",
    "definitiva": "Publicación definitiva",
    "emergencia": "Norma de emergencia",
    "entrada_en_vigor": "Entrada en vigor",
    "modificacion": "Modificación",
    "aclaracion": "Aclaración o fe de erratas",
    "interpretacion": "Criterio de interpretación",
    "prorroga": "Prórroga o ampliación de plazo",
    "aviso_vigencia": "Aviso de que sigue vigente",
    "cancelacion": "Cancelación",
    "cancelacion_propuesta": "Cancelación propuesta en un proyecto",
    "referencia": "Otra publicación que la aplica o la cita",
}

PROYECTOS = {"proyecto", "proyecto_modificacion", "proyecto_cancelacion", "respuesta_comentarios"}
PUBLICACIONES = {"definitiva", "emergencia"}


def plano(texto: str) -> str:
    """Minúsculas y sin acentos, para comparar."""
    sin = unicodedata.normalize("NFD", texto)
    sin = "".join(c for c in sin if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", sin.lower()).strip()


_NORMA = r"(?:norma oficial mexicana|nom-)"
_MODIFICA = re.compile(
    r"^(?:modificacion (?:de|a|al) (?:diversos puntos|los? numeral\w*|la)[^.]*?" + _NORMA + r")"
    r"|^acuerdo[^.]*?(?:por el que se modifica\w*|de modificacion)[^.]*?" + _NORMA
)
_PRORROGA = re.compile(
    r"prorroga[^.]{0,80}vigencia de la " + _NORMA + r"|ampl[i]a el plazo[^.]*" + _NORMA
)


def tipo(titulo: str) -> str:
    """El tipo de acto que publica la nota, a partir de su título."""
    t = plano(texto_limpio(titulo))
    if t.startswith("aviso de cancelacion"):
        return "cancelacion"
    if "proyecto de cancelacion" in t:
        return "proyecto_cancelacion"
    if t.startswith("respuesta") and "comentarios" in t:
        return "respuesta_comentarios"
    if t.startswith(("nota aclaratoria", "fe de erratas", "aclaracion")):
        return "aclaracion"
    if t.startswith("criterio de interpretacion"):
        return "interpretacion"
    if _PRORROGA.search(t):
        return "prorroga"
    if "proyecto de modificacion" in t[:160]:
        return "proyecto_modificacion"
    if _MODIFICA.search(t):
        return "modificacion"
    if (
        t.startswith("proyecto de norma oficial mexicana")
        or "consulta publica del proyecto" in t[:80]
        or t.startswith("proy-nom")
    ):
        return "proyecto"
    if t.startswith("norma oficial mexicana de emergencia"):
        return "emergencia"
    if t.startswith(("norma oficial mexicana", "nom-")):
        return "definitiva"
    if "permanece vigente" in t:
        return "aviso_vigencia"
    return "referencia"


def separa(titulo: str) -> tuple[list[Clave], list[Clave]]:
    """Divide las claves del título en las que son objeto del acto y las que se cancelan.

    En "NOM-019-ASEA-2024, ... (cancela a la NOM-137-SEMARNAT-2013, ...)" la primera es el
    objeto y la segunda es la norma que deja de existir. Sin "cancela", todas son objeto.
    """
    limpio = texto_limpio(titulo)
    claves = busca(limpio)
    corte = _posicion_cancela(limpio)
    objeto = [c for c in claves if c.inicio < corte]
    canceladas = [
        # "cancela al Proyecto de Norma Oficial Mexicana NOM-007-TUR-2018": un proyecto, aunque
        # la clave no lleve el prefijo PROY.
        replace(c, proyecto=True)
        if "proyecto" in plano(limpio[max(0, c.inicio - 50) : c.inicio])
        else c
        for c in claves
        if c.inicio >= corte
    ]
    if not objeto:
        return claves, []
    return objeto, canceladas


def _posicion_cancela(texto: str) -> int:
    # "cancela a la", "cancela el", "cancelará a la", "cancela y sustituye"; nunca "cancelación".
    m = re.search(r"\b[Cc]ancela(?:r[aá])?\b", texto)
    return m.start() if m else len(texto)


def titulo_norma(titulo: str, clave: Clave) -> str:
    """El nombre de la norma: lo que sigue a la clave, sin notas de cancelación ni fechas."""
    limpio = texto_limpio(titulo)
    pos = limpio.find(clave.original)
    if pos < 0:
        return ""
    resto = limpio[pos + len(clave.original) :].lstrip(" ,.")
    for corte in (
        " (cancela",
        " (Cancela",
        " (cancelará",
        ", para quedar como",
        ", publicad",
        " publicad",
        ", denominado",
        ", permanece vigente",
    ):
        i = resto.find(corte)
        if i > 0:
            resto = resto[:i]
    resto = re.sub(r"\s+", " ", resto).strip().rstrip(",;")
    if resto and not resto.endswith("."):
        resto += "."
    return resto
