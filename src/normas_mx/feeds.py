"""Alertas: un feed Atom con lo nuevo de todas las normas y uno por sector.

Cada entrada es una publicación del DOF (proyecto, respuesta a comentarios, publicación
definitiva, modificación, aclaración, prórroga, cancelación) o una entrada en vigor que ya
ocurrió, de los últimos 365 días. Los proyectos dicen hasta cuándo hay comentarios. El feed no
depende de la hora en que se genera: solo cambia cuando hay algo nuevo.
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

SITIO = "https://beg-lag.github.io/normas-mx/"
MAXIMO = 80
VENTANA = 365


def _entradas(catalogo: dict[str, Any], sector: str | None) -> list[dict[str, Any]]:
    hoy = date.fromisoformat(catalogo["estatus_al"])
    desde = (hoy - timedelta(days=VENTANA)).isoformat()
    tipos = catalogo["etiquetas"]["tipos"]
    entradas = []
    for n in catalogo["normas"]:
        if sector and sector not in n["sectores"]:
            continue
        for e in n["eventos"]:
            if e["fuente"] != "dof_diario" or not (desde <= e["fecha"] <= hoy.isoformat()):
                continue
            if e["tipo"] == "referencia":
                continue
            resumen = e["titulo"]
            if e.get("comentarios_hasta"):
                resumen = f"Comentarios hasta el {e['comentarios_hasta']}. " + resumen
            if e["derivado"]:
                resumen = f"Entró en vigor el {e['fecha']}. {e.get('detalle', '')}"
            entradas.append(
                {
                    "id": f"tag:beg-lag.github.io,2026:normas-mx/{n['serie']}/{e['tipo']}/"
                    f"{e['fecha']}/{e['nota'] or 0}",
                    "fecha": e["fecha"],
                    "titulo": f"{tipos[e['tipo']]}: {e['clave']}",
                    "liga": SITIO + "#" + n["serie"],
                    "dof": e["url"],
                    "resumen": resumen,
                    "dependencia": e["dependencia"],
                }
            )
    entradas.sort(key=lambda x: (x["fecha"], x["id"]), reverse=True)
    return entradas[:MAXIMO]


def atom(catalogo: dict[str, Any], sector: str | None = None) -> str:
    nombre = catalogo["etiquetas"]["sectores"][sector] if sector else "Todas las normas"
    archivo = f"{sector or 'todas'}.xml"
    entradas = _entradas(catalogo, sector)
    actualizado = (entradas[0]["fecha"] if entradas else catalogo["estatus_al"]) + "T12:00:00-06:00"
    partes = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="es">',
        f"  <title>normas-mx · {escape(nombre)}</title>",
        "  <subtitle>Proyectos, publicaciones, entradas en vigor y cancelaciones de Normas "
        "Oficiales Mexicanas en el DOF. No oficial; la versión válida es la del DOF.</subtitle>",
        f'  <link rel="self" href="{SITIO}feeds/{archivo}"/>',
        f'  <link rel="alternate" href="{SITIO}"/>',
        f"  <id>{SITIO}feeds/{archivo}</id>",
        f"  <updated>{actualizado}</updated>",
        "  <author><name>normas-mx (PIVOTEK)</name><uri>https://pivotek.mx</uri></author>",
    ]
    for e in entradas:
        partes += [
            "  <entry>",
            f"    <id>{escape(e['id'])}</id>",
            f"    <title>{escape(e['titulo'])}</title>",
            f'    <link rel="alternate" href="{escape(e["liga"])}"/>',
            f'    <link rel="related" href="{escape(e["dof"])}"/>',
            f"    <updated>{e['fecha']}T12:00:00-06:00</updated>",
            f"    <author><name>{escape(e['dependencia'])}</name></author>",
            f"    <summary>{escape(e['resumen'])}</summary>",
            "  </entry>",
        ]
    partes.append("</feed>")
    return "\n".join(partes) + "\n"


def escribe_feeds(catalogo: dict[str, Any], carpeta: Path) -> list[str]:
    carpeta.mkdir(parents=True, exist_ok=True)
    nombres = []
    for sector in [None, *catalogo["etiquetas"]["sectores"]]:
        archivo = f"{sector or 'todas'}.xml"
        (carpeta / archivo).write_text(atom(catalogo, sector), encoding="utf-8")
        nombres.append(archivo)
    return nombres
