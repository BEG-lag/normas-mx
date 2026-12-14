"""Lee en el texto de una norma cuándo entra en vigor y calcula la fecha.

El sumario del DOF solo trae títulos; la entrada en vigor está en los transitorios. Este módulo
busca la frase ("entrará en vigor a los 180 días naturales contados a partir del día siguiente
de su publicación") y la convierte en fecha con reglas explícitas:

* ``N días naturales`` siguientes o contados a partir de la publicación: publicación + N días.
* ``N días hábiles``: se saltan sábados y domingos. No se descuentan días inhábiles oficiales,
  así que la fecha se marca como estimada.
* ``N meses`` o ``N años``: misma fecha del mes o año que corresponda.
* ``al día siguiente de su publicación``: publicación + 1.
* ``el día de su publicación``: la misma fecha.
* una fecha expresa ("el 1 de enero de 2027"): esa fecha.

Lo que no encaja en ninguna regla se guarda con la frase y sin fecha.
"""

from __future__ import annotations

import calendar
import html
import re
import unicodedata
from dataclasses import dataclass
from datetime import date, timedelta

from .clasifica import plano

_UNIDADES = {
    "un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6,
    "siete": 7, "ocho": 8, "nueve": 9, "diez": 10, "once": 11, "doce": 12, "trece": 13,
    "catorce": 14, "quince": 15, "dieciseis": 16, "diecisiete": 17, "dieciocho": 18,
    "diecinueve": 19, "veinte": 20, "veintiun": 21, "veintiuno": 21, "veintidos": 22,
    "veintitres": 23, "veinticuatro": 24, "veinticinco": 25, "veintiseis": 26,
    "veintisiete": 27, "veintiocho": 28, "veintinueve": 29, "treinta": 30, "cuarenta": 40,
    "cincuenta": 50, "sesenta": 60, "setenta": 70, "ochenta": 80, "noventa": 90, "cien": 100,
    "ciento": 100, "doscientos": 200, "trescientos": 300, "cuatrocientos": 400,
    "quinientos": 500, "seiscientos": 600, "setecientos": 700, "ochocientos": 800,
    "novecientos": 900,
}  # fmt: skip

_MESES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7,
    "agosto": 8, "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11,
    "diciembre": 12,
}  # fmt: skip

_NUM_PALABRAS = "|".join(sorted(_UNIDADES, key=len, reverse=True))
_CANTIDAD = rf"(?:\d{{1,4}}|(?:(?:{_NUM_PALABRAS})(?:\s+y\s+|\s+))*(?:{_NUM_PALABRAS}))"

# La frase debe hablar del propio instrumento ("La presente Norma Oficial Mexicana ... entrará en
# vigor"). El sujeto puede repetir el título completo de la norma, que trae puntos propios, así
# que se busca hacia atrás desde cada "entrará en vigor" en un tramo de hasta 800 caracteres.
_VERBO = re.compile(r"\bentra(?:ran?)?\s+en\s+vigor([^.]{0,320})")
_SUJETO = re.compile(
    r"(?:presente|esta)\s+(?:norma|nom|modificacion|aviso|acuerdo|nota|respuesta|proyecto|"
    r"instrumento|disposicion)"
)
_SUJETO_LARGO = re.compile(r"\bla\s+norma\s+oficial\s+mexicana")
_PLAZO = r"(?:(?:a\s+los|al\s+cabo\s+de|transcurridos|en\s+un\s+plazo\s+de|en)\s+)?"
_PAREN = r"(?:\s*\(\s*\d+\s*\))?"


@dataclass(frozen=True)
class Vigor:
    frase: str
    fecha: date | None
    regla: str
    estimada: bool = False


def numero(texto: str) -> int | None:
    """Convierte "180", "ciento ochenta" o "sesenta" en entero."""
    texto = texto.strip()
    if texto.isdigit():
        return int(texto)
    total = 0
    encontrado = False
    for palabra in re.split(r"\s+|\s*y\s*", texto):
        if palabra in _UNIDADES:
            total += _UNIDADES[palabra]
            encontrado = True
        elif palabra:
            return None
    return total if encontrado else None


def suma_meses(dia: date, meses: int) -> date:
    mes = dia.month - 1 + meses
    anio = dia.year + mes // 12
    mes = mes % 12 + 1
    return date(anio, mes, min(dia.day, calendar.monthrange(anio, mes)[1]))


def suma_habiles(dia: date, n: int) -> date:
    actual = dia
    while n > 0:
        actual += timedelta(days=1)
        if actual.weekday() < 5:
            n -= 1
    return actual


def texto_de_html(contenido: str) -> str:
    sin = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", contenido)
    sin = re.sub(r"(?s)<[^>]+>", " ", sin)
    sin = html.unescape(sin).replace("\xa0", " ")
    return re.sub(r"\s+", " ", sin).strip()


def interpreta(frase: str, publicacion: date) -> Vigor:
    """Aplica las reglas del módulo a una frase ya normalizada con :func:`plano`."""
    f = frase.strip()
    if "escalonad" in f[:80]:
        # Entrada en vigor por etapas: se toma la primera y se avisa en la regla.
        primera = interpreta(re.sub(r"^.*?etapa\s*1\W*", "", f), publicacion)
        regla = f"escalonada; primera etapa: {primera.regla}"
        return Vigor(f, primera.fecha, regla, primera.estimada)
    m = re.search(rf"^.{{0,40}}?\b{_PLAZO}({_CANTIDAD}){_PAREN}\s+dias?\s+(naturales|habiles)", f)
    if m:
        n = numero(m.group(1))
        if n is not None:
            if m.group(2) == "habiles":
                return Vigor(f, suma_habiles(publicacion, n), f"{n} días hábiles", True)
            return Vigor(f, publicacion + timedelta(days=n), f"{n} días naturales")
    m = re.search(rf"^.{{0,40}}?\b{_PLAZO}({_CANTIDAD}){_PAREN}\s+dias?\b", f)
    if m and (n := numero(m.group(1))) is not None:
        return Vigor(f, publicacion + timedelta(days=n), f"{n} días (se leen naturales)", True)
    m = re.search(rf"^.{{0,40}}?\b{_PLAZO}({_CANTIDAD}){_PAREN}\s+(mes|meses|ano|anos)\b", f)
    if m and (n := numero(m.group(1))) is not None:
        meses = n * 12 if m.group(2).startswith("ano") else n
        return Vigor(f, suma_meses(publicacion, meses), f"{n} {m.group(2).replace('ano', 'año')}")
    m = re.search(
        r"(?:el|a partir del)\s+(\d{1,2}|primero)\s+de\s+([a-z]+)\s+(?:de|del)\s+(\d{4})", f
    )
    if m and m.group(2) in _MESES:
        dia = 1 if m.group(1) == "primero" else int(m.group(1))
        try:
            return Vigor(f, date(int(m.group(3)), _MESES[m.group(2)], dia), "fecha expresa")
        except ValueError:
            pass
    if re.search(r"dia\s+habil\s+siguiente", f[:160]):
        return Vigor(f, suma_habiles(publicacion, 1), "día hábil siguiente a la publicación", True)
    if re.search(r"dia\s+(?:natural\s+)?siguiente", f[:160]):
        return Vigor(f, publicacion + timedelta(days=1), "día siguiente a la publicación")
    if re.search(r"(?:el\s+)?(?:mismo\s+)?(?:dia|fecha)\s+de\s+su\s+publicacion", f[:120]):
        return Vigor(f, publicacion, "día de la publicación")
    return Vigor(f, None, "sin regla")


def busca_vigor(texto: str, publicacion: date) -> Vigor | None:
    """Busca la frase de entrada en vigor del propio instrumento en su texto completo."""
    original = unicodedata.normalize("NFC", re.sub(r"\s+", " ", texto).strip())
    t = plano(original)
    # plano() conserva las posiciones de un texto ya normalizado; así la frase se cita tal cual.
    fuente = original if len(original) == len(t) else t
    candidatos: list[tuple[re.Match[str], int]] = []
    fin_anterior = 0
    for m in _VERBO.finditer(t):
        desde = max(fin_anterior, m.start() - 800)
        # El sujeto más cercano ("La presente Norma ..."); si no lo hay, "La Norma Oficial
        # Mexicana de Emergencia NOM-EM-...".
        sujetos = list(_SUJETO.finditer(t, desde, m.start())) or list(
            _SUJETO_LARGO.finditer(t, desde, m.start())
        )
        if sujetos:
            candidatos.append((m, sujetos[-1].start()))
        fin_anterior = m.end()
    if not candidatos:
        return None
    # Los transitorios van al final; si hay varios candidatos se prefiere el primero que esté
    # después del último encabezado "transitorio(s)" que tenga un candidato detrás.
    encabezados = [m.start() for m in re.finditer(r"\btransitorios?\b", t)]
    elegido, sujeto = candidatos[0]
    for pos in reversed(encabezados):
        despues = [c for c in candidatos if c[0].start() > pos]
        if despues:
            elegido, sujeto = despues[0]
            break
    # La cita empieza en el artículo del sujeto: "La presente Norma ...".
    articulo = re.search(r"\b(?:la|el)\s+$", t[max(0, sujeto - 4) : sujeto])
    inicio = sujeto - len(articulo.group(0)) if articulo else sujeto
    frase = fuente[inicio : elegido.end()].strip()
    resultado = interpreta(elegido.group(1), publicacion)
    return Vigor(frase, resultado.fecha, resultado.regla, resultado.estimada)
