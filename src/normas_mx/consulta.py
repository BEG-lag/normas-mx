"""Lee el plazo de consulta pública de un proyecto de NOM y calcula hasta cuándo hay comentarios.

Los avisos de consulta pública dicen, con variaciones, que los interesados podrán comentar
"dentro de los 60 días naturales contados a partir de la fecha de publicación" del aviso. Reglas:

* "contados a partir de la fecha / del día de su publicación": el día de la publicación es el
  primero del plazo, así que el último es publicación + N - 1.
* "siguientes a la publicación" o "a partir del día siguiente": el primero es el día siguiente y
  el último es publicación + N.
* "días hábiles": se saltan sábados y domingos, no los días inhábiles oficiales: la fecha queda
  marcada como estimada.

El conteo exacto de plazos administrativos puede depender de reglas que este módulo no aplica
(días inhábiles, horarios de recepción); la fecha es una guía y debe verificarse en el aviso.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import date, timedelta

from .clasifica import plano
from .vigor import _CANTIDAD, numero, suma_habiles

_PLAZO = re.compile(
    # "dentro de los 60 días", "dentro del plazo de 60 días", "dentro de los siguientes 60 días"
    rf"dentro\s+(?:de\s+los|del\s+plazo\s+de|de\s+un\s+plazo\s+de|de)\s+(?:siguientes\s+)?({_CANTIDAD})"
    r"(?:\s*\(\s*\d+\s*\))?\s+dias\s+(naturales|habiles)([^.]{0,200})"
)


@dataclass(frozen=True)
class Plazo:
    dias: int
    habiles: bool
    hasta: date
    regla: str
    frase: str
    estimada: bool


def busca_plazo(texto: str, publicacion: date) -> Plazo | None:
    original = unicodedata.normalize("NFC", re.sub(r"\s+", " ", texto).strip())
    t = plano(original)
    fuente = original if len(original) == len(t) else t
    for m in _PLAZO.finditer(t):
        cola = m.group(3)
        if (
            "coment" not in t[m.start() : m.end() + 200]
            and "coment" not in t[m.start() - 300 : m.start()]
        ):
            continue  # otro plazo del aviso (por ejemplo, para responder solicitudes)
        n = numero(m.group(1))
        if n is None or n <= 0:
            continue
        habiles = m.group(2) == "habiles"
        desde_publicacion = (
            bool(
                re.search(
                    r"a\s+partir\s+de(?:\s+la\s+fecha|l\s+dia)\s+de\s+(?:su\s+|la\s+)?publicacion",
                    cola,
                )
            )
            and "dia siguiente" not in cola[:80]
        )
        if habiles:
            hasta = suma_habiles(
                publicacion - timedelta(days=1) if desde_publicacion else publicacion, n
            )
            regla = f"{n} días hábiles"
        elif desde_publicacion:
            hasta = publicacion + timedelta(days=n - 1)
            regla = f"{n} días naturales contados desde el día de la publicación"
        else:
            hasta = publicacion + timedelta(days=n)
            regla = f"{n} días naturales siguientes a la publicación"
        inicio = max(t.rfind(".", 0, m.start()) + 1, m.start() - 160)
        if inicio > 0 and t[inicio - 1] != ".":
            inicio = t.find(" ", inicio) + 1  # empieza en palabra completa
        frase = fuente[inicio : m.end()].strip()
        return Plazo(n, habiles, hasta, regla, frase[:400], habiles)
    return None
