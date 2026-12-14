"""Arma el catálogo: une las notas del DOF por norma, ordena su historial y calcula su estatus.

Reglas de estatus (las mismas que explica el README, en este orden):

1. Si el archivo tiene la publicación definitiva (o de emergencia) más reciente de la serie:
   * ``cancelada`` si después se publicó su cancelación (aviso de cancelación, o una norma
     nueva que dice "cancela a" esta y ya entró en vigor), o si es de emergencia y venció.
   * ``por_entrar_en_vigor`` si su fecha de entrada en vigor es posterior a hoy.
   * ``vigente`` en otro caso.
2. Si no la tiene (la norma es anterior a 2025):
   * ``cancelada`` si el archivo trae su cancelación efectiva.
   * ``vigente`` si el archivo trae actos posteriores que la suponen en vigor (modificación,
     aclaración, prórroga, aviso de vigencia, proyecto de modificación o de cancelación,
     programas y convocatorias que la aplican) y ninguna cancelación. Confianza media.
   * ``en_proyecto`` si solo hay proyectos o respuestas a comentarios.
   * ``sin_determinar`` en cualquier otro caso.

Aparte, ``proyecto_en_curso`` dice si hay un proyecto publicado después de la última
publicación definitiva (una nueva edición, una modificación o una cancelación en trámite).
"""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import quote

from .clasifica import PROYECTOS, PUBLICACIONES, TIPOS, separa, tipo, titulo_norma
from .clave import Clave
from .etiquetas import SECTORES, dependencia, sectores
from .vigor import suma_meses

SCHEMA_VERSION = 1
ESTATUS = {
    "vigente": "Vigente",
    "por_entrar_en_vigor": "Publicada, por entrar en vigor",
    "en_proyecto": "En proyecto",
    "cancelada": "Cancelada",
    "sin_determinar": "Sin determinar",
}
# Actos que una autoridad solo publica sobre una norma que está en vigor.
EVIDENCIA = {
    "modificacion",
    "aclaracion",
    "interpretacion",
    "prorroga",
    "aviso_vigencia",
    "referencia",
    "proyecto_modificacion",
    "proyecto_cancelacion",
    "cancelacion_propuesta",
}
CATALOGO_SE = "https://platiica.economia.gob.mx/normalizacion/?s="
RADAR = "https://beg-lag.github.io/radar-energia/?q="
# radar-energia archiva notas desde este día; antes, su búsqueda no encontraría nada.
RADAR_DESDE = date(2026, 8, 20)
MESES_EMERGENCIA = 6


@dataclass
class Evento:
    fecha: date
    tipo: str
    clave: str
    edicion: str
    proyecto: bool
    titulo: str
    dependencia: str
    url: str
    nota: int | None
    derivado: bool = False
    detalle: str | None = None
    por: str | None = None
    efecto: date | None = None
    titulo_norma: str = ""
    base: str | None = None  # edición vigente que un proyecto de modificación propone cambiar

    def json(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "fecha": self.fecha.isoformat(),
            "tipo": self.tipo,
            "clave": self.clave,
            "titulo": self.titulo,
            "dependencia": self.dependencia,
            "url": self.url,
            "nota": self.nota,
            "derivado": self.derivado,
        }
        if self.detalle:
            out["detalle"] = self.detalle
        if self.por:
            out["por"] = self.por
        if self.efecto:
            out["surte_efectos"] = self.efecto.isoformat()
        return out


@dataclass
class Serie:
    serie: str
    eventos: list[Evento] = field(default_factory=list)
    autoridad: str = ""


# --------------------------------------------------------------------------- lectura


def lee_dof(dof_dir: Path) -> tuple[list[tuple[date, dict[str, Any]]], dict[str, Any]]:
    """Las notas con título (sin avisos) de dof-diario que mencionan una NOM."""
    notas: list[tuple[date, dict[str, Any]]] = []
    for archivo in sorted((dof_dir / "data").glob("[12][0-9][0-9][0-9]/[01][0-9]/*.json")):
        dia = json.loads(archivo.read_text(encoding="utf-8"))
        fecha = date.fromisoformat(dia["date"])
        for nota in dia["notes"]:
            if nota.get("aviso"):
                continue
            if "NOM" in nota["title"].upper() or "NORMA OFICIAL" in nota["title"].upper():
                notas.append((fecha, nota))
    meta = json.loads((dof_dir / "data" / "meta.json").read_text(encoding="utf-8"))
    return notas, meta


# --------------------------------------------------------------------------- eventos


def _evento(fecha: date, nota: dict[str, Any], t: str, c: Clave, **extra: Any) -> Evento:
    return Evento(
        fecha=fecha,
        tipo=t,
        clave=c.canonica,
        edicion=c.edicion,
        # Un proyecto de modificación o de cancelación recae sobre una norma existente: solo es
        # "proyecto" si la clave lo es.
        proyecto=c.proyecto or t in {"proyecto", "respuesta_comentarios"},
        titulo=nota["title"],
        dependencia=dependencia(nota["agency"]),
        url=nota["url"],
        nota=nota["id"],
        **extra,
    )


def eventos(notas: list[tuple[date, dict[str, Any]]]) -> dict[str, Serie]:
    series: dict[str, Serie] = {}
    vistos: set[tuple[str, str, str]] = set()

    def agrega(serie: str, autoridad: str, evento: Evento) -> None:
        llave = (serie, evento.fecha.isoformat() + evento.tipo, evento.titulo)
        if llave in vistos:  # la misma nota publicada dos veces (matutina y vespertina)
            return
        vistos.add(llave)
        s = series.setdefault(serie, Serie(serie))
        s.eventos.append(evento)
        if not s.autoridad or not evento.proyecto:
            s.autoridad = autoridad

    for fecha, nota in notas:
        objeto, canceladas = separa(nota["title"])
        if not objeto:
            continue
        t = tipo(nota["title"])
        # Si el acto menciona la edición vigente y la clave del proyecto, el proyecto manda.
        principal = next((c for c in objeto if c.proyecto), objeto[0])
        if t in PROYECTOS and not principal.proyecto:
            principal = objeto[0]
        nombre = titulo_norma(nota["title"], principal) if t != "referencia" else ""
        base = next(
            (c.edicion for c in objeto if c.serie == principal.serie and not c.proyecto), None
        )
        agrega(
            principal.serie,
            principal.autoridad,
            _evento(
                fecha,
                nota,
                t,
                principal,
                titulo_norma=nombre,
                base=base if principal.proyecto and base != principal.edicion else None,
            ),
        )
        for otra in objeto:
            if otra.serie != principal.serie:
                agrega(otra.serie, otra.autoridad, _evento(fecha, nota, "referencia", otra))
        for objetivo in canceladas:
            if t in PUBLICACIONES or (objetivo.proyecto and t in PROYECTOS):
                # Una norma definitiva que "cancela a" otra la sustituye; un proyecto que cancela
                # un proyecto anterior lo deja sin efecto desde su publicación.
                ct = "cancelacion"
            elif t in PROYECTOS:
                ct = "cancelacion_propuesta"
            else:
                continue  # la mención de "cancela a" en un programa o una convocatoria
            agrega(
                objetivo.serie,
                objetivo.autoridad,
                _evento(fecha, nota, ct, objetivo, por=principal.canonica),
            )
    for s in series.values():
        s.eventos.sort(key=lambda e: (e.fecha, e.nota or 0))
    return series


# --------------------------------------------------------------------------- estatus


def _vigor(evento: Evento, vigor: dict[str, Any]) -> tuple[date | None, bool]:
    dato = vigor.get(str(evento.nota)) or {}
    if dato.get("fecha"):
        return date.fromisoformat(dato["fecha"]), bool(dato.get("estimada"))
    return None, False


def _derivados(s: Serie, vigor: dict[str, Any], efectos: dict[str, date | None]) -> list[Evento]:
    """Entradas en vigor leídas de los transitorios y vencimientos de normas de emergencia."""
    nuevos: list[Evento] = []
    for e in s.eventos:
        if e.tipo not in PUBLICACIONES | {"modificacion"} or e.derivado:
            continue
        dato = vigor.get(str(e.nota)) or {}
        fecha, estimada = _vigor(e, vigor)
        if fecha is None:
            continue
        detalle = f"Regla: {dato.get('regla', '')}."
        if estimada:
            detalle += " [ESTIMADO]"
        if dato.get("frase"):
            detalle += f' Texto: "{dato["frase"]}"'
        nuevos.append(
            Evento(
                fecha=fecha,
                tipo="entrada_en_vigor",
                clave=e.clave,
                edicion=e.edicion,
                proyecto=False,
                titulo=e.titulo,
                dependencia=e.dependencia,
                url=e.url,
                nota=e.nota,
                derivado=True,
                detalle=("De la modificación. " if e.tipo == "modificacion" else "") + detalle,
            )
        )
    for e in s.eventos:
        if e.tipo == "cancelacion" and e.por:
            e.efecto = efectos.get(e.por) if e.por in efectos else e.fecha
            if e.efecto is None:
                e.detalle = (
                    "Cancelación por sustitución; la fecha en que surte efectos no se pudo "
                    "leer. [BRECHA DE DATO]"
                )
            else:
                e.detalle = f"Cancelación por sustitución por {e.por}."
    return nuevos


def _ultima_publicacion(s: Serie) -> Evento | None:
    pubs = [e for e in s.eventos if e.tipo in PUBLICACIONES]
    return pubs[-1] if pubs else None


def estatus(s: Serie, vigor: dict[str, Any], hoy: date) -> dict[str, Any]:
    ultima = _ultima_publicacion(s)
    cancelaciones = [e for e in s.eventos if e.tipo == "cancelacion"]
    resultado: dict[str, Any] = {"proyecto_en_curso": False}

    def cancelada_en(edicion: str, desde: date) -> Evento | None:
        for e in cancelaciones:
            if e.edicion == edicion and e.fecha >= desde:
                efecto = e.efecto or (None if e.por else e.fecha)
                if efecto is not None and efecto <= hoy:
                    return e
        return None

    def pendiente(edicion: str, desde: date) -> Evento | None:
        for e in cancelaciones:
            if e.edicion == edicion and e.fecha >= desde and (e.efecto is None or e.efecto > hoy):
                return e
        return None

    if ultima is not None:
        entra, estimada = _vigor(ultima, vigor)
        resultado.update(
            publicada=ultima.fecha,
            entrada_en_vigor=entra,
            entrada_en_vigor_estimada=estimada,
            clave=ultima.clave,
        )
        baja = cancelada_en(ultima.edicion, ultima.fecha)
        proyectos = [
            e
            for e in s.eventos
            if e.tipo in PROYECTOS and e.fecha > ultima.fecha and not e.derivado
        ]
        resultado["proyecto_en_curso"] = bool(proyectos)
        if baja:
            return resultado | _r(
                "cancelada",
                "cancelacion" if not baja.por else "sustitucion",
                "alta",
                f"Cancelada: {TIPOS[baja.tipo].lower()} publicada el {baja.fecha.isoformat()}"
                + (f" ({baja.por})." if baja.por else "."),
            )
        if ultima.tipo == "emergencia":
            inicio = entra or ultima.fecha
            prorrogas = [
                e
                for e in s.eventos
                if e.tipo == "prorroga" and e.edicion == ultima.edicion and e.fecha > ultima.fecha
            ]
            vence = suma_meses(inicio, MESES_EMERGENCIA * (1 + min(len(prorrogas), 1)))
            resultado["vence"] = vence
            if vence <= hoy:
                return resultado | _r(
                    "cancelada",
                    "emergencia_vencida",
                    "media",
                    f"Norma de emergencia: seis meses de vigencia"
                    f"{' más una prórroga' if prorrogas else ''}; venció el "
                    f"{vence.isoformat()}. [ESTIMADO]",
                )
        if entra is None:
            return resultado | _r(
                "vigente",
                "publicada_sin_fecha_de_vigor",
                "media",
                "Publicada en el DOF; la fecha de entrada en vigor no se pudo leer del texto. "
                "[BRECHA DE DATO]",
            )
        if entra > hoy:
            return resultado | _r(
                "por_entrar_en_vigor",
                "publicada",
                "media" if estimada else "alta",
                f"Publicada el {ultima.fecha.isoformat()}; entra en vigor el "
                f"{entra.isoformat()}." + (" [ESTIMADO]" if estimada else ""),
            )
        aviso = pendiente(ultima.edicion, ultima.fecha)
        nota = f" Será cancelada por {aviso.por}." if aviso and aviso.por else ""
        return resultado | _r(
            "vigente",
            "publicada_y_en_vigor",
            "media" if estimada else "alta",
            f"Publicada el {ultima.fecha.isoformat()}; en vigor desde el {entra.isoformat()}."
            + (" [ESTIMADO]" if estimada else "")
            + nota,
        )

    # Sin publicación definitiva en el archivo: la norma es anterior a 2025 o solo es proyecto.
    citadas = [e for e in s.eventos if (not e.proyecto or e.base) and not e.derivado]
    resultado["proyecto_en_curso"] = any(e.tipo in PROYECTOS for e in s.eventos)
    if citadas:
        ultima_ed = max((_ed(e) for e in citadas), key=lambda ed: ed[-4:])
        resultado["clave"] = ultima_ed
        baja = cancelada_en(ultima_ed, date.min)
        if baja:
            return resultado | _r(
                "cancelada",
                "cancelacion" if not baja.por else "sustitucion",
                "alta" if not baja.por else "media",
                f"Publicada antes de 2025. {TIPOS[baja.tipo]} publicada el "
                f"{baja.fecha.isoformat()}" + (f" ({baja.por})." if baja.por else "."),
            )
        actos = [e for e in citadas if e.tipo in EVIDENCIA and _ed(e) == ultima_ed]
        if actos:
            ultimo = actos[-1]
            aviso = pendiente(ultima_ed, date.min)
            nota = f" Será cancelada por {aviso.por}." if aviso and aviso.por else ""
            return resultado | _r(
                "vigente",
                "acto_posterior",
                "media",
                "Publicada antes de 2025 (fuera del archivo). El DOF registra después actos que "
                f"la suponen en vigor (el último: {TIPOS[ultimo.tipo].lower()}, "
                f"{ultimo.fecha.isoformat()}) y ninguna cancelación. [SUPUESTO]" + nota,
            )
    proyectos = [e for e in s.eventos if e.proyecto and not e.derivado]
    if proyectos:
        ultimo = proyectos[-1]
        canc = [e for e in cancelaciones if e.edicion == ultimo.edicion and e.proyecto]
        resultado["clave"] = ultimo.clave
        if canc:
            resultado["proyecto_en_curso"] = False
            return resultado | _r(
                "cancelada",
                "proyecto_cancelado",
                "media",
                f"Proyecto dejado sin efecto por {canc[-1].por} el {canc[-1].fecha.isoformat()}.",
            )
        return resultado | _r(
            "en_proyecto",
            "solo_proyecto",
            "alta",
            f"Último paso: {TIPOS[ultimo.tipo].lower()}, {ultimo.fecha.isoformat()}. "
            "No hay publicación definitiva en el archivo.",
        )
    resultado["clave"] = s.eventos[-1].clave
    return resultado | _r(
        "sin_determinar",
        "sin_evidencia",
        "baja",
        "El archivo solo la menciona; no basta para saber si está vigente. [BRECHA DE DATO]",
    )


def _ed(e: Evento) -> str:
    """La edición vigente a la que se refiere un acto (la base, si es un proyecto de cambio)."""
    return e.base if e.proyecto and e.base else e.edicion


def _r(estatus_: str, regla: str, confianza: str, detalle: str) -> dict[str, Any]:
    return {
        "estatus": estatus_,
        "estatus_regla": regla,
        "confianza": confianza,
        "estatus_detalle": detalle,
    }


# --------------------------------------------------------------------------- catálogo


def _titulo(s: Serie) -> str:
    preferidos = [e for e in s.eventos if e.titulo_norma and e.tipo in PUBLICACIONES]
    otros = [e for e in s.eventos if e.titulo_norma]
    elegido = (preferidos or otros or [None])[-1]
    return elegido.titulo_norma if elegido else ""


def _brecha(s: Serie) -> tuple[bool, str]:
    ultima = _ultima_publicacion(s)
    inicio = {"proyecto", "proyecto_modificacion", "proyecto_cancelacion"}
    if ultima is not None:
        previos = [e for e in s.eventos if e.tipo in inicio and e.fecha <= ultima.fecha]
        if previos:
            return False, ""
        return True, (
            "El proyecto que dio origen a la publicación definitiva es anterior a 2025 y no está "
            "en el archivo. [BRECHA DE DATO]"
        )
    if any(e.tipo in inicio for e in s.eventos):
        return False, ""
    return True, (
        "La norma se publicó antes de 2025; su proyecto, publicación y entrada en vigor no "
        "están en el archivo. [BRECHA DE DATO]"
    )


def construye(
    notas: list[tuple[date, dict[str, Any]]],
    meta_dof: dict[str, Any],
    vigor: dict[str, Any],
    hoy: date,
) -> dict[str, Any]:
    series = eventos(notas)
    # Fecha en que surte efectos cada norma que cancela a otra: su entrada en vigor.
    efectos: dict[str, date | None] = {}
    for s in series.values():
        for e in s.eventos:
            if e.tipo in PUBLICACIONES:
                efectos[e.clave] = _vigor(e, vigor)[0]
    normas = []
    for s in series.values():
        s.eventos.extend(_derivados(s, vigor, efectos))
        s.eventos.sort(key=lambda e: (e.fecha, e.derivado, e.nota or 0))
        est = estatus(s, vigor, hoy)
        titulo = _titulo(s)
        secs = sectores(s.autoridad, titulo + " " + " ".join(e.titulo for e in s.eventos))
        brecha, motivo = _brecha(s)
        ediciones: dict[str, dict[str, Any]] = {}
        for e in s.eventos:
            if e.derivado:
                continue
            ed = ediciones.setdefault(
                e.clave, {"clave": e.clave, "tipo": "proyecto" if e.proyecto else "citada"}
            )
            if e.tipo in PUBLICACIONES:
                ed["tipo"] = e.tipo
                ed["publicada"] = e.fecha.isoformat()
        reales = [e for e in s.eventos if not e.derivado]
        dep = reales[-1].dependencia
        norma = {
            "serie": s.serie,
            "clave": est.pop("clave"),
            "titulo": titulo or None,
            **{k: v for k, v in est.items() if k in {"estatus", "estatus_regla", "confianza"}},
            "estatus_detalle": est["estatus_detalle"],
            "proyecto_en_curso": est["proyecto_en_curso"],
            "emergencia": s.serie.startswith("NOM-EM-"),
            "autoridad": s.autoridad,
            "dependencia": dep,
            "sectores": secs,
            "energia": "energia" in secs,
            "publicada": _iso(est.get("publicada")),
            "entrada_en_vigor": _iso(est.get("entrada_en_vigor")),
            "entrada_en_vigor_estimada": bool(est.get("entrada_en_vigor_estimada")),
            "vence": _iso(est.get("vence")),
            "primera_mencion": reales[0].fecha.isoformat(),
            "ultima_mencion": reales[-1].fecha.isoformat(),
            "brecha_de_dato": brecha,
            "brecha_motivo": motivo or None,
            "ediciones": list(ediciones.values()),
            "eventos": [e.json() for e in s.eventos],
            "catalogo_se": CATALOGO_SE + quote(s.serie),
            "radar_energia": _radar(reales) if "energia" in secs else None,
        }
        normas.append(norma)
    normas.sort(key=lambda n: (n["ultima_mencion"], n["serie"]), reverse=True)
    conteo = defaultdict(int)
    for n in normas:
        conteo[n["estatus"]] += 1
    return {
        "schema_version": SCHEMA_VERSION,
        "estatus_al": hoy.isoformat(),
        "fuente": {
            "dof_diario": "https://github.com/BEG-lag/dof-diario",
            "cobertura_desde": meta_dof["coverage_from"],
            "cobertura_hasta": meta_dof["last_publication"],
        },
        "totales": {
            "normas": len(normas),
            "eventos": sum(len(n["eventos"]) for n in normas),
            "por_estatus": {k: conteo.get(k, 0) for k in ESTATUS},
            "energia": sum(1 for n in normas if n["energia"]),
        },
        "etiquetas": {"estatus": ESTATUS, "tipos": TIPOS, "sectores": SECTORES},
        "normas": normas,
    }


def _radar(reales: list[Evento]) -> str | None:
    """Búsqueda en radar-energia por la clave tal como la escribe el DOF, si está en su archivo."""
    recientes = [e for e in reales if e.fecha >= RADAR_DESDE]
    if not recientes:
        return None
    clave = recientes[-1].edicion.rsplit("-", 1)[0]  # sin año: abarca proyecto y definitiva
    return RADAR + quote(clave)


def _iso(valor: date | None) -> str | None:
    return valor.isoformat() if valor else None


def hoy_mx() -> date:
    from datetime import UTC, datetime

    # La Ciudad de México usa UTC-6 todo el año desde 2022.
    return (datetime.now(UTC) - timedelta(hours=6)).date()
