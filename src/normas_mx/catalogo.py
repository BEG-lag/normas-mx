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

El Catálogo Mexicano de Normas de la Secretaría de Economía completa lo anterior a 2025: aporta
las publicaciones de cada ficha (con su liga al DOF), la fecha de entrada en vigor, las claves que
cada norma canceló y el estado que la Secretaría le asigna. Cuando el estatus que sale del DOF es
de confianza media o baja, manda el estado del Catálogo; cuando es de confianza alta y no coincide,
se conserva y se anota la discrepancia.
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
from .clave import Clave, busca
from .etiquetas import SECTORES, dependencia, sectores
from .vigor import suma_meses

SCHEMA_VERSION = 1
INICIOS = {"proyecto", "proyecto_modificacion", "proyecto_cancelacion"}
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
    fuente: str = "dof_diario"  # o "catalogo_se"
    vigor: date | None = None  # entrada en vigor según el Catálogo, si el DOF no la dio
    comentarios_hasta: date | None = None  # último día de la consulta pública de un proyecto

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
            "fuente": self.fuente,
        }
        if self.detalle:
            out["detalle"] = self.detalle
        if self.por:
            out["por"] = self.por
        if self.efecto:
            out["surte_efectos"] = self.efecto.isoformat()
        if self.comentarios_hasta:
            out["comentarios_hasta"] = self.comentarios_hasta.isoformat()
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
    if evento.vigor:
        return evento.vigor, False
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
        if dato.get("fecha"):
            detalle = f"Regla: {dato.get('regla', '')}."
            if estimada:
                detalle += " [ESTIMADO]"
            if dato.get("frase"):
                detalle += f' Texto: "{dato["frase"]}"'
        else:
            detalle = "Fecha tomada de la ficha del Catálogo Mexicano de Normas."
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
                fuente=e.fuente if not dato.get("fecha") else "dof_diario",
            )
        )
    for e in s.eventos:
        if e.tipo == "cancelacion" and e.por and e.fuente == "catalogo_se":
            e.detalle = (
                f"Según la ficha del Catálogo Mexicano de Normas de {e.por}, que la cancela."
                + (
                    f" Surte efectos con su entrada en vigor, el {e.efecto.isoformat()}."
                    if e.efecto
                    else ""
                )
            )
        elif e.tipo == "cancelacion" and e.por:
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
        nuevos = [e for e in proyectos if baja and e.fecha > baja.fecha and e.proyecto]
        if baja and nuevos:
            # La edición se canceló y después se publicó el proyecto de una nueva.
            return (
                resultado
                | {"clave": nuevos[-1].clave}
                | _r(
                    "en_proyecto",
                    "solo_proyecto",
                    "alta",
                    f"{ultima.clave} se canceló ({baja.fecha.isoformat()}); "
                    f"hay un proyecto posterior: {_paso(nuevos[-1])}.",
                )
            )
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
        nuevos = [e for e in s.eventos if baja and e.proyecto and e.fecha > baja.fecha]
        if baja and nuevos:
            return (
                resultado
                | {"clave": nuevos[-1].clave}
                | _r(
                    "en_proyecto",
                    "solo_proyecto",
                    "alta",
                    f"{ultima_ed} se canceló ({baja.fecha.isoformat()}); "
                    f"hay un proyecto posterior: {_paso(nuevos[-1])}.",
                )
            )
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


def _paso(e: Evento) -> str:
    return f"{TIPOS[e.tipo].lower()}, {e.fecha.isoformat()}"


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


# --------------------------------------------------------------- Catálogo de la Secretaría


def _nota_de(url: str | None) -> int | None:
    if url and "codigo=" in url:
        return int(url.split("codigo=")[1].split("&")[0])
    return None


def fichas_por_serie(catalogo: dict[str, Any] | None) -> dict[str, list[dict[str, Any]]]:
    """Las fichas del Catálogo agrupadas por serie, sin claves repetidas."""
    por_clave: dict[str, dict[str, Any]] = {}
    for f in (catalogo or {}).get("normas", []):
        previa = por_clave.get(f["clave"])
        if previa is None or (f.get("modificada") or "") > (previa.get("modificada") or ""):
            por_clave[f["clave"]] = f
    grupos: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for f in por_clave.values():
        claves = busca(f["clave"])
        if claves:
            grupos[claves[0].serie].append(f)
    for lista in grupos.values():
        lista.sort(key=lambda f: (f.get("publicada") or "", f["clave"]))
    return grupos


def integra_catalogo(
    series: dict[str, Serie], grupos: dict[str, list[dict[str, Any]]], desde: date
) -> None:
    """Agrega a cada serie lo que el Catálogo sabe de ella y el DOF archivado no tiene.

    De las series con actividad en el DOF desde ``desde`` solo se toman las publicaciones
    anteriores a esa fecha; las demás series se arman completas con las fichas. Toda
    publicación del Catálogo apunta a su nota del DOF cuando la ficha la liga.
    """

    def nueva(serie: str, autoridad: str) -> Serie:
        return series.setdefault(serie, Serie(serie, autoridad=autoridad))

    for serie, fichas in grupos.items():
        en_dof = serie in series and any(e.fuente == "dof_diario" for e in series[serie].eventos)
        for f in fichas:
            clave = busca(f["clave"])[0]
            s = nueva(serie, clave.autoridad)
            notas = {e.nota for e in s.eventos if e.nota}
            dep = (f.get("dependencias") or [""])[0] or "Sin dato"
            for h in f.get("historial", []):
                fecha = date.fromisoformat(h["fecha"])
                if (en_dof and fecha >= desde) or h["nota"] in notas:
                    continue
                objeto, _ = separa(h["titulo"])
                c = next((x for x in objeto if x.serie == serie), clave)
                t = tipo(h["titulo"])
                s.eventos.append(
                    Evento(
                        fecha=fecha,
                        tipo=t,
                        clave=c.canonica,
                        edicion=c.edicion,
                        proyecto=c.proyecto or t in {"proyecto", "respuesta_comentarios"},
                        titulo=h["titulo"],
                        dependencia=dep,
                        url=h["url"],
                        nota=h["nota"],
                        titulo_norma=titulo_norma(h["titulo"], c) if t != "referencia" else "",
                        fuente="catalogo_se",
                    )
                )
                notas.add(h["nota"])
            # La publicación de la propia edición: si el historial no la trae, se arma con la
            # ficha. Lleva la fecha de entrada en vigor que da la Secretaría.
            pubs = [e for e in s.eventos if e.tipo in PUBLICACIONES and e.edicion == clave.edicion]
            publicada = f.get("publicada") or _fecha_url(f.get("publicacion_dof"))
            if not pubs and publicada:
                url = f.get("publicacion_dof")
                if not url or f"fecha={_dma(publicada)}" not in url:
                    url = f["ficha"]
                pubs = [
                    Evento(
                        fecha=date.fromisoformat(publicada),
                        tipo="emergencia" if clave.emergencia else "definitiva",
                        clave=clave.canonica,
                        edicion=clave.edicion,
                        proyecto=False,
                        titulo=f"{clave.canonica}, {f.get('titulo') or ''}".strip(" ,"),
                        dependencia=dep,
                        url=url,
                        nota=_nota_de(url),
                        detalle="Publicación según la ficha del Catálogo Mexicano de Normas.",
                        titulo_norma=f.get("titulo") or "",
                        fuente="catalogo_se",
                    )
                ]
                s.eventos.extend(pubs)
            if f.get("entrada_en_vigor"):
                for e in pubs:
                    e.vigor = date.fromisoformat(f["entrada_en_vigor"])
            # Las claves que esta norma canceló (sección "Histórico de cancelaciones").
            for cancelada in f.get("cancela", []):
                objetivo = busca(cancelada)
                if not objetivo or objetivo[0].edicion == clave.edicion or not f.get("publicada"):
                    continue
                o = objetivo[0]
                t_s = nueva(o.serie, o.autoridad)
                if any(
                    e.tipo == "cancelacion" and e.edicion == o.edicion and e.por == clave.canonica
                    for e in t_s.eventos
                ):
                    continue
                url = f.get("publicacion_dof") or f["ficha"]
                t_s.eventos.append(
                    Evento(
                        fecha=date.fromisoformat(f["publicada"]),
                        tipo="cancelacion",
                        clave=o.canonica,
                        edicion=o.edicion,
                        proyecto=o.proyecto,
                        titulo=f"{clave.canonica}, {f.get('titulo') or ''}".strip(" ,"),
                        dependencia=dep,
                        url=url,
                        nota=_nota_de(url),
                        por=clave.canonica,
                        efecto=(
                            date.fromisoformat(f["entrada_en_vigor"])
                            if f.get("entrada_en_vigor")
                            else date.fromisoformat(f["publicada"])
                        ),
                        fuente="catalogo_se",
                    )
                )
    # Fichas sin fecha de publicación ni historial: no hay evento fechado que registrar.
    for serie in [k for k, v in series.items() if not v.eventos]:
        del series[serie]
    for s in series.values():
        if not s.autoridad:
            s.autoridad = busca(s.eventos[0].clave)[0].autoridad


def _fecha_url(url: str | None) -> str | None:
    if url and "fecha=" in url:
        d, m, a = url.split("fecha=")[1][:10].split("/")
        return f"{a}-{m}-{d}"
    return None


def _dma(iso: str) -> str:
    a, m, d = iso.split("-")
    return f"{d}/{m}/{a}"


_ESTADO_SE = {"vigente": "vigente", "pendiente": "por_entrar_en_vigor", "cancelada": "cancelada"}
_DEBILES = {"acto_posterior", "sin_evidencia", "publicada_sin_fecha_de_vigor"}


def ficha_de(fichas: list[dict[str, Any]], clave: str) -> dict[str, Any] | None:
    """La ficha de la edición a la que se refiere el estatus, o la más reciente de la serie."""
    if not fichas:
        return None
    edicion = clave.removeprefix("PROY-")
    for f in fichas:
        if busca(f["clave"])[0].edicion == edicion:
            return f
    return fichas[-1]


def aplica_ficha(
    est: dict[str, Any], ficha: dict[str, Any] | None, hoy: date, solo_catalogo: bool
) -> dict[str, Any]:
    """Ajusta el estatus calculado con el estado que la Secretaría da a la misma edición."""
    if ficha is None:
        return est
    misma = busca(ficha["clave"])[0].edicion == est["clave"].removeprefix("PROY-")
    estado = ficha.get("estado")
    if estado == "no vigente":
        estado = "cancelada"
    segun = _ESTADO_SE.get(estado or "")
    entra = ficha.get("entrada_en_vigor")
    if segun == "por_entrar_en_vigor" and entra and entra <= hoy.isoformat():
        segun = "vigente"
    texto = f"El Catálogo Mexicano de Normas la marca «{ficha.get('estado_texto')}»."
    if not misma or segun is None:
        return est
    if est.get("entrada_en_vigor") is None and ficha.get("entrada_en_vigor"):
        est["entrada_en_vigor"] = date.fromisoformat(ficha["entrada_en_vigor"])
    if est["estatus_regla"] in _DEBILES or solo_catalogo:
        if segun == est["estatus"]:
            est["confianza"] = "alta"
            if est["estatus_regla"] in _DEBILES:
                est["estatus_regla"] = "catalogo_se"
                est["estatus_detalle"] = (
                    texto + " " + est["estatus_detalle"].replace(" [SUPUESTO]", "")
                )
            return est
        return est | {
            "estatus": segun,
            "estatus_regla": "catalogo_se",
            "confianza": "alta",
            "estatus_detalle": texto
            + f" Lo calculado con las publicaciones era «{ESTATUS[est['estatus']]}».",
        }
    if segun != est["estatus"]:
        est["estatus_detalle"] += f" Discrepancia: {texto}"
        est["discrepancia"] = True
    return est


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
            "El proyecto que dio origen a la publicación definitiva no está en el archivo del DOF "
            "(desde 2025) ni en el historial de la ficha del Catálogo. [BRECHA DE DATO]"
        )
    if any(e.tipo in inicio for e in s.eventos):
        return False, ""
    return True, (
        "La norma se publicó antes de 2025; su proyecto y su publicación no están en el archivo "
        "del DOF ni en el historial del Catálogo. [BRECHA DE DATO]"
    )


def construye(
    notas: list[tuple[date, dict[str, Any]]],
    meta_dof: dict[str, Any],
    vigor: dict[str, Any],
    hoy: date,
    catalogo: dict[str, Any] | None = None,
    plazos: dict[str, Any] | None = None,
) -> dict[str, Any]:
    series = eventos(notas)
    _aplica_plazos(series, plazos or {})
    grupos = fichas_por_serie(catalogo)
    integra_catalogo(series, grupos, date.fromisoformat(meta_dof["coverage_from"]))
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
        fichas = grupos.get(s.serie, [])
        ficha = ficha_de(fichas, est["clave"])
        solo_catalogo = not any(e.fuente == "dof_diario" for e in s.eventos)
        est = aplica_ficha(est, ficha, hoy, solo_catalogo)
        titulo = _titulo(s) or (ficha.get("titulo") if ficha else "") or ""
        secs = sectores(s.autoridad, titulo + " " + " ".join(e.titulo for e in s.eventos))
        brecha, motivo = _brecha(s)
        rige = vigencias(s, vigor, est)
        consulta = _consulta(s, est, hoy)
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
            "discrepancia": bool(est.get("discrepancia")),
            "vigencias": rige,
            "consulta": consulta,
            "fuentes": sorted({e.fuente for e in reales}),
            "catalogo_se": _ficha_json(ficha, catalogo),
            "catalogo_se_url": ficha["ficha"] if ficha else CATALOGO_SE + quote(s.serie),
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
            "catalogo_se": (
                {
                    "url": catalogo["url"],
                    "consultado": catalogo["consultado"],
                    "fichas_nom": len(catalogo["normas"]),
                }
                if catalogo
                else None
            ),
        },
        "totales": {
            "normas": len(normas),
            "eventos": sum(len(n["eventos"]) for n in normas),
            "por_estatus": {k: conteo.get(k, 0) for k in ESTATUS},
            "energia": sum(1 for n in normas if n["energia"]),
            "con_actividad_en_dof": sum(1 for n in normas if "dof_diario" in n["fuentes"]),
            "con_ficha_se": sum(1 for n in normas if n["catalogo_se"]),
            "discrepancias": sum(1 for n in normas if n["discrepancia"]),
            "consultas_abiertas": sum(
                1 for n in normas if n["consulta"] and n["consulta"]["abierta"]
            ),
        },
        "etiquetas": {"estatus": ESTATUS, "tipos": TIPOS, "sectores": SECTORES},
        "normas": normas,
    }


def _aplica_plazos(series: dict[str, Serie], plazos: dict[str, Any]) -> None:
    for s in series.values():
        for e in s.eventos:
            dato = plazos.get(str(e.nota)) if e.nota else None
            if dato and dato.get("hasta") and e.tipo in INICIOS:
                e.comentarios_hasta = date.fromisoformat(dato["hasta"])
                e.detalle = f"Comentarios hasta el {dato['hasta']} ({dato['regla']})." + (
                    " [ESTIMADO]" if dato.get("estimada") else ""
                )


def _consulta(s: Serie, est: dict[str, Any], hoy: date) -> dict[str, Any] | None:
    """La consulta pública del proyecto en trámite más reciente, si la hay."""
    if est["estatus"] != "en_proyecto" and not est["proyecto_en_curso"]:
        return None
    avisos = [e for e in s.eventos if e.tipo in INICIOS and e.comentarios_hasta]
    if not avisos:
        return None
    a = avisos[-1]
    return {
        "clave": a.clave,
        "aviso": a.fecha.isoformat(),
        "hasta": a.comentarios_hasta.isoformat(),
        "abierta": a.comentarios_hasta >= hoy,
        "url": a.url,
    }


def vigencias(s: Serie, vigor: dict[str, Any], est: dict[str, Any]) -> list[dict[str, Any]]:
    """Periodo en que rigió cada edición publicada: desde su entrada en vigor hasta el día en que
    dejó de regir (cancelación, sustitución por una edición posterior o vencimiento si es de
    emergencia). ``hasta`` es el primer día en que ya no rige; ``null`` si sigue en vigor."""
    pubs: list[Evento] = []
    for e in s.eventos:
        if (
            e.tipo in PUBLICACIONES
            and not e.derivado
            and e.edicion not in {p.edicion for p in pubs}
        ):
            pubs.append(e)
    salida = []
    for i, p in enumerate(pubs):
        desde, estimada = _vigor(p, vigor)
        aproximado = desde is None
        desde = desde or p.fecha
        fines: list[tuple[date, str]] = []
        for c in s.eventos:
            if c.tipo == "cancelacion" and c.edicion == p.edicion and c.fecha >= p.fecha:
                efecto = c.efecto or (None if c.por else c.fecha)
                if efecto:
                    fines.append((efecto, f"cancelada por {c.por}" if c.por else "cancelada"))
        for q in pubs[i + 1 :]:
            entra = _vigor(q, vigor)[0] or q.fecha
            if entra > desde:
                fines.append((entra, f"sustituida por {q.clave}"))
                break
        if p.tipo == "emergencia":
            prorrogas = [c for c in s.eventos if c.tipo == "prorroga" and c.edicion == p.edicion]
            vence = suma_meses(desde, MESES_EMERGENCIA * (1 + min(len(prorrogas), 1)))
            fines.append((vence, "venció (norma de emergencia) [ESTIMADO]"))
        hasta, motivo = min(fines) if fines else (None, None)
        sin_fin = hasta is None and i == len(pubs) - 1 and est["estatus"] == "cancelada"
        salida.append(
            {
                "clave": p.clave,
                "desde": desde.isoformat(),
                "desde_aproximado": aproximado or estimada,
                "hasta": hasta.isoformat() if hasta else None,
                "motivo_fin": motivo,
                "fin_sin_fecha": sin_fin,
            }
        )
    return salida


def _ficha_json(ficha: dict[str, Any] | None, catalogo: dict[str, Any] | None) -> Any:
    if not ficha or not catalogo:
        return None
    return {
        "clave": ficha["clave"],
        "estado": ficha.get("estado_texto"),
        "publicada": ficha.get("publicada"),
        "entrada_en_vigor": ficha.get("entrada_en_vigor"),
        "dependencia": (ficha.get("dependencias") or [None])[0],
        "comite": ficha.get("comite"),
        "producto": ficha.get("producto"),
        "ficha": ficha["ficha"],
        "consultado": catalogo["consultado"],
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
