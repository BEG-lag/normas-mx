"""Lee el Catálogo Mexicano de Normas de la Secretaría de Economía (plataforma PLATIICA).

El Catálogo publica una ficha por norma en un sitio WordPress cuya API REST es pública
(``/normalizacion/wp-json/wp/v2/posts``) y que ``robots.txt`` no excluye. De cada ficha se
toman solo **hechos** sobre las Normas Oficiales Mexicanas (clave, título, estado, fechas,
dependencia, comité, producto, publicaciones en el DOF y claves canceladas); nunca el texto de
una norma, ni bibliografía, ni nada de las Normas Mexicanas (NMX). Cada dato conserva la liga a
su ficha y la fecha de consulta, como piden los términos de gob.mx. El fundamento está en
``DATA-LICENSE.md`` y ``docs/fuentes.md``.
"""

from __future__ import annotations

import html
import re
import time
from datetime import date
from typing import Any

import httpx

from . import __version__
from .clave import busca

API = "https://platiica.economia.gob.mx/normalizacion/wp-json/wp/v2/posts"
CATEGORIA_NORMAS = 328
FICHA = "https://platiica.economia.gob.mx/normalizacion/{slug}/"
USER_AGENT = f"normas-mx/{__version__} (+https://github.com/BEG-lag/normas-mx)"

ESTADOS = {
    "vigente": "vigente",
    "pendiente": "pendiente",
    "cancelada": "cancelada",
    "cancelado": "cancelada",
    "en proyecto": "proyecto",
    "proyecto": "proyecto",
}


def descarga(*, delay: float = 1.5, por_pagina: int = 100, timeout: float = 90.0) -> list[dict]:
    """Todas las fichas de la categoría Normas, una página a la vez y con pausa."""
    fichas: list[dict] = []
    pagina = 1
    total_paginas = 1
    with httpx.Client(
        timeout=httpx.Timeout(timeout, connect=15.0),
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        follow_redirects=True,
    ) as http:
        while pagina <= total_paginas:
            params = {
                "per_page": por_pagina,
                "page": pagina,
                "categories": CATEGORIA_NORMAS,
                "orderby": "id",
                "order": "asc",
                "_fields": "id,slug,modified,title,content",
            }
            for intento in range(4):
                try:
                    r = http.get(API, params=params)
                    if r.status_code in {429, 500, 502, 503, 504}:
                        raise httpx.HTTPStatusError("reintento", request=r.request, response=r)
                    r.raise_for_status()
                    break
                except (httpx.TransportError, httpx.HTTPStatusError):
                    if intento == 3:
                        raise
                    time.sleep(delay * 4 * (intento + 1))
            total_paginas = int(r.headers.get("X-WP-TotalPages", "1"))
            fichas.extend(r.json())
            pagina += 1
            time.sleep(delay)
    return fichas


# --------------------------------------------------------------------------- lectura


def _texto(fragmento: str) -> str:
    sin = re.sub(r"(?s)<[^>]+>", " ", fragmento)
    return re.sub(r"\s+", " ", html.unescape(sin)).strip()


def _campo(contenido: str, etiqueta: str) -> str | None:
    m = re.search(
        rf"<strong>\s*{re.escape(etiqueta)}\s*:?\s*</strong>(.*?)(?=<strong>|<h3|</p>\s*<h3|$)",
        contenido,
        re.S,
    )
    if not m:
        return None
    valor = _texto(m.group(1)).strip(" :")
    return valor or None


def _fecha(valor: str | None) -> str | None:
    if not valor:
        return None
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", valor.strip())
    if not m:
        return None
    try:
        return date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def _seccion(contenido: str, titulo: str) -> str:
    m = re.search(
        rf"<h3[^>]*>\s*{re.escape(titulo)}\s*</h3>(.*?)(?=<h3|<!-- wp:buttons|$)", contenido, re.S
    )
    return m.group(1) if m else ""


_DOF = re.compile(
    r"https?://(?:www\.)?dof\.gob\.mx/nota_detalle\.php\?codigo=(\d+)&(?:amp;|#038;)?fecha=(\d{2})/(\d{2})/(\d{4})"
)


def _url_dof(codigo: str, d: str, m: str, a: str) -> str:
    return f"https://dof.gob.mx/nota_detalle.php?codigo={codigo}&fecha={d}/{m}/{a}"


def lee_ficha(post: dict[str, Any]) -> dict[str, Any] | None:
    """Los hechos de una ficha de NOM; None si la ficha es de una NMX o no trae clave."""
    contenido = post.get("content", {}).get("rendered", "")
    clave = _campo(contenido, "Clave de la Norma") or _texto(
        post.get("title", {}).get("rendered", "")
    )
    claves = busca(clave or "")
    if not claves:
        return None
    estado_txt = (_campo(contenido, "Estado de la Norma") or "").strip().rstrip(".")
    dependencias = [
        _texto(li)
        for li in re.findall(r"<li>(.*?)</li>", _campo_html(contenido, "Dependencia(s)"), re.S)
    ]
    if not dependencias and (dep := _campo(contenido, "Dependencia(s)")):
        dependencias = [dep]
    historial = []
    for li in re.findall(
        r"<li>(.*?)</li>", _seccion(contenido, "Historial Documental de la Norma"), re.S
    ):
        m = _DOF.search(li)
        titulo = _texto(re.sub(r"<a[^>]*>.*?</a>", " ", li, flags=re.S))
        if not m or not titulo:
            continue  # los PDF que aloja la Secretaría no traen fecha ni son la publicación oficial
        if int(m.group(4)) < 1980:
            continue  # ligas con fecha vacía (31/12/1969): no dan la fecha de publicación
        historial.append(
            {
                "fecha": f"{m.group(4)}-{m.group(3)}-{m.group(2)}",
                "titulo": titulo,
                "url": _url_dof(m.group(1), m.group(2), m.group(3), m.group(4)),
                "nota": int(m.group(1)),
            }
        )
    canceladas = [
        c.canonica for c in busca(_texto(_seccion(contenido, "Histórico de cancelaciones")))
    ]
    dof = _DOF.search(contenido)
    return {
        "clave": claves[0].canonica,
        "ficha": FICHA.format(slug=post["slug"]),
        "modificada": str(post.get("modified", ""))[:10] or None,
        "titulo": _campo(contenido, "Título de la Norma"),
        "estado": ESTADOS.get(estado_txt.lower(), estado_txt.lower() or None),
        "estado_texto": estado_txt or None,
        "publicada": _fecha(_campo(contenido, "Fecha de publicación en el DOF")),
        "entrada_en_vigor": _fecha(_campo(contenido, "Fecha de entrada en vigor")),
        "dependencias": dependencias,
        "comite": _campo(contenido, "Comité que desarrolló la Norma"),
        "producto": _campo(contenido, "Producto, servicio, proceso o sistema"),
        "publicacion_dof": _url_dof(*dof.groups()) if dof else None,
        "historial": historial,
        "cancela": canceladas,
    }


def _campo_html(contenido: str, etiqueta: str) -> str:
    m = re.search(
        rf"<strong>\s*{re.escape(etiqueta)}\s*:?\s*</strong>(.*?)(?=<strong>|<h3)", contenido, re.S
    )
    return m.group(1) if m else ""


def normaliza(posts: list[dict[str, Any]], consultado: date) -> dict[str, Any]:
    fichas = [f for p in posts if (f := lee_ficha(p))]
    fichas.sort(key=lambda f: f["clave"])
    return {
        "fuente": "Catálogo Mexicano de Normas, Secretaría de Economía",
        "url": "https://platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/",
        "consultado": consultado.isoformat(),
        "fichas_leidas": len(posts),
        "normas": fichas,
    }
