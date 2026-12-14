"""Línea de comandos: ``normas-mx build`` arma el catálogo desde un clon de dof-diario."""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

from .catalogo import construye, hoy_mx, lee_dof
from .catalogo_se import descarga, normaliza
from .clasifica import PUBLICACIONES, tipo
from .sidof import Sidof, SidofError
from .vigor import busca_vigor, texto_de_html

RAIZ = Path(__file__).resolve().parents[2]


def _json(ruta: Path, datos: Any, *, compacto: bool = False) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if compacto:
        texto = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    else:
        texto = json.dumps(datos, ensure_ascii=False, indent=1)
    ruta.write_text(texto + "\n", encoding="utf-8")


def lee_vigor(ruta: Path) -> dict[str, Any]:
    if ruta.exists():
        return json.loads(ruta.read_text(encoding="utf-8"))
    return {}


def actualiza_vigor(
    notas: list[tuple[date, dict[str, Any]]],
    cache: dict[str, Any],
    *,
    sidof: Sidof | None,
    limite: int,
) -> int:
    """Lee el texto de cada publicación definitiva, de emergencia o modificación aún no leída."""
    pendientes = [
        (fecha, nota)
        for fecha, nota in notas
        if str(nota["id"]) not in cache
        and tipo(nota["title"]) in PUBLICACIONES | {"modificacion"}
        and ("NOM" in nota["title"].upper())
    ]
    if not pendientes or sidof is None:
        return 0
    leidas = 0
    for fecha, nota in pendientes[:limite]:
        try:
            texto = texto_de_html(sidof.contenido(nota["id"]))
        except SidofError as exc:
            print(f"  aviso: no se pudo leer la nota {nota['id']}: {exc}", file=sys.stderr)
            continue
        leidas += 1
        resultado = busca_vigor(texto, fecha) if len(texto) > 400 else None
        if resultado is None:
            cache[str(nota["id"])] = {
                "fecha": None,
                "regla": "sin texto" if len(texto) <= 400 else "sin frase",
                "frase": None,
                "estimada": False,
            }
        else:
            cache[str(nota["id"])] = {
                "fecha": resultado.fecha.isoformat() if resultado.fecha else None,
                "regla": resultado.regla,
                "frase": resultado.frase[:400],
                "estimada": resultado.estimada,
            }
        print(f"  {fecha} {nota['id']}: {cache[str(nota['id'])]['regla']}")
    return leidas


def csv_normas(catalogo: dict[str, Any]) -> str:
    campos = [
        "serie", "clave", "titulo", "estatus", "confianza", "proyecto_en_curso", "dependencia",
        "autoridad", "sectores", "publicada", "entrada_en_vigor", "entrada_en_vigor_estimada",
        "vence", "primera_mencion", "ultima_mencion", "brecha_de_dato", "estatus_detalle",
    ]  # fmt: skip
    salida = io.StringIO()
    w = csv.DictWriter(salida, fieldnames=campos, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for n in catalogo["normas"]:
        w.writerow(n | {"sectores": "|".join(n["sectores"])})
    return salida.getvalue()


def csv_eventos(catalogo: dict[str, Any]) -> str:
    campos = ["serie", "fecha", "tipo", "clave", "derivado", "dependencia", "url", "nota", "titulo"]
    salida = io.StringIO()
    w = csv.DictWriter(salida, fieldnames=campos, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for n in catalogo["normas"]:
        for e in n["eventos"]:
            w.writerow(e | {"serie": n["serie"]})
    return salida.getvalue()


def escribe(catalogo: dict[str, Any], raiz: Path) -> None:
    datos = raiz / "data"
    _json(datos / "normas.json", catalogo)
    (datos / "normas.csv").write_text(csv_normas(catalogo), encoding="utf-8")
    (datos / "eventos.csv").write_text(csv_eventos(catalogo), encoding="utf-8")
    meta = {k: catalogo[k] for k in ("schema_version", "estatus_al", "fuente", "totales")}
    _json(datos / "meta.json", meta)
    _json(raiz / "docs" / "data" / "normas.json", catalogo, compacto=True)


def build(args: argparse.Namespace) -> int:
    raiz = Path(args.root).resolve()
    dof = Path(args.dof_dir).resolve()
    if not (dof / "data" / "meta.json").exists():
        print(f"No encuentro dof-diario en {dof} (falta data/meta.json).", file=sys.stderr)
        return 2
    notas, meta = lee_dof(dof)
    ruta_vigor = raiz / "data" / "vigor.json"
    cache = lee_vigor(ruta_vigor)
    if args.fetch:
        with Sidof(delay=args.delay) as sidof:
            leidas = actualiza_vigor(notas, cache, sidof=sidof, limite=args.limit)
        print(f"Textos leídos en SIDOF: {leidas}")
        _json(ruta_vigor, dict(sorted(cache.items())))
    hoy = date.fromisoformat(args.today) if args.today else hoy_mx()
    ruta_se = raiz / "data" / "catalogo_se.json"
    se = json.loads(ruta_se.read_text(encoding="utf-8")) if ruta_se.exists() else None
    catalogo = construye(notas, meta, cache, hoy, se)
    escribe(catalogo, raiz)
    t = catalogo["totales"]
    print(
        f"{t['normas']} normas, {t['eventos']} eventos, estatus al {hoy.isoformat()}: "
        + ", ".join(f"{k} {v}" for k, v in t["por_estatus"].items())
    )
    return 0


def catalogo_se(args: argparse.Namespace) -> int:
    """Descarga las fichas de NOM del Catálogo Mexicano de Normas a data/catalogo_se.json."""
    raiz = Path(args.root).resolve()
    posts = descarga(delay=args.delay)
    datos = normaliza(posts, hoy_mx())
    if len(datos["normas"]) < 500:
        print(
            f"Solo {len(datos['normas'])} fichas de NOM; no se reemplaza el archivo.",
            file=sys.stderr,
        )
        return 1
    _json(raiz / "data" / "catalogo_se.json", datos)
    print(f"Catálogo: {datos['fichas_leidas']} fichas leídas, {len(datos['normas'])} de NOM.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="normas-mx", description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="arma data/ y docs/data/ desde un clon de dof-diario")
    b.add_argument("--dof-dir", default=str(RAIZ.parent / "dof-diario"))
    b.add_argument("--root", default=str(RAIZ))
    b.add_argument("--today", help="fecha de corte del estatus (AAAA-MM-DD); hoy por omisión")
    b.add_argument(
        "--fetch",
        action="store_true",
        help="lee en SIDOF el texto de las publicaciones nuevas para saber cuándo entran en vigor",
    )
    b.add_argument("--limit", type=int, default=60, help="máximo de textos a leer por corrida")
    b.add_argument("--delay", type=float, default=1.0, help="segundos entre peticiones a SIDOF")
    b.set_defaults(func=build)
    c = sub.add_parser("catalogo", help="descarga las fichas de NOM del Catálogo de la SE")
    c.add_argument("--root", default=str(RAIZ))
    c.add_argument("--delay", type=float, default=1.5, help="segundos entre páginas")
    c.set_defaults(func=catalogo_se)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
