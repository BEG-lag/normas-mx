"""Nombres legibles: dependencias, sectores y autoridades normalizadoras."""

from __future__ import annotations

import re

from .clasifica import plano

_MINUSCULAS = {"de", "del", "la", "las", "los", "y", "e", "el", "para", "a", "en", "con"}
_ACENTOS = {
    "secretaria": "Secretaría", "energia": "Energía", "economia": "Economía",
    "prevision": "Previsión", "proteccion": "Protección", "comision": "Comisión",
    "credito": "Crédito", "publico": "Público", "publica": "Pública", "mexico": "México",
    "republica": "República", "gobernacion": "Gobernación", "educacion": "Educación",
    "agricultura": "Agricultura", "comunicaciones": "Comunicaciones",
    "tecnologia": "Tecnología", "innovacion": "Innovación", "nacion": "Nación",
    "regulacion": "Regulación", "electricidad": "Electricidad", "petroleos": "Petróleos",
    "agraria": "Agraria", "seguridad": "Seguridad", "informacion": "Información",
    "transformacion": "Transformación", "atencion": "Atención", "victimas": "Víctimas",
    "fisica": "Física", "estadistica": "Estadística", "geografia": "Geografía",
    "normalizacion": "Normalización", "certificacion": "Certificación",
    "hidrocarburos": "Hidrocarburos", "nucleares": "Nucleares",
}  # fmt: skip


def dependencia(nombre: str) -> str:
    """'SECRETARIA DE ENERGIA' -> 'Secretaría de Energía'."""
    palabras = []
    for i, palabra in enumerate(nombre.split()):
        limpio = plano(palabra).strip(",")
        coma = "," if palabra.endswith(",") else ""
        if i and limpio in _MINUSCULAS:
            palabras.append(limpio + coma)
        elif limpio in _ACENTOS:
            palabras.append(_ACENTOS[limpio] + coma)
        elif re.fullmatch(r"\([A-Z-]+\),?|[A-Z]+-[A-Z]+,?", palabra):
            palabras.append(palabra)  # siglas entre paréntesis o con guion: (IMSS-BIENESTAR)
        else:
            palabras.append(palabra.capitalize())
    return " ".join(palabras)


SECTORES = {
    "energia": "Energía",
    "salud": "Salud",
    "ambiente": "Medio ambiente y agua",
    "trabajo": "Trabajo",
    "transporte": "Transporte",
    "economia": "Economía e industria",
    "agro": "Agricultura y pesca",
    "turismo": "Turismo",
    "proteccion_civil": "Protección civil",
    "otros": "Otros",
}

_POR_AUTORIDAD = {
    "ENER": "energia", "ASEA": "energia", "NUCL": "energia", "CRE": "energia",
    "SESH": "energia", "SECRE": "energia", "CNH": "energia", "CNE": "energia",
    "SENER": "energia", "PEMEX": "energia", "CFE": "energia",
    "SSA": "salud", "SSA1": "salud", "SSA2": "salud", "SSA3": "salud",
    "SEMARNAT": "ambiente", "CONAGUA": "ambiente", "CNA": "ambiente", "ECOL": "ambiente",
    "RECNAT": "ambiente",
    "STPS": "trabajo",
    "SICT": "transporte", "SICT1": "transporte", "SICT2": "transporte",
    "SICT3": "transporte", "SICT4": "transporte", "SCT": "transporte", "SCT1": "transporte",
    "SCT2": "transporte", "SCT3": "transporte", "SCT4": "transporte",
    "SE": "economia", "SCFI": "economia",
    "SAG": "agro", "SAGARPA": "agro", "ZOO": "agro", "FITO": "agro", "PESC": "agro",
    "SADER": "agro",
    "TUR": "turismo",
    "SSPC": "proteccion_civil", "SEGOB": "proteccion_civil",
}  # fmt: skip

# Palabras que vuelven "de energía" una norma emitida por otra dependencia (por ejemplo, las
# de la Secretaría de Economía sobre recipientes y reguladores de gas L.P.).
_ENERGIA = re.compile(
    r"\bgas(?:es)? (?:natural|licuado|l\.? ?p)|\bgas l\.?p|\bglp\b|petrol[ie]fer|hidrocarbur|"
    r"petroquimic|electricidad|energia electrica|nuclear|radiactiv|radiacion(?:es)? ionizante|"
    r"\bductos?\b|estaciones? de servicio|eficiencia energetica"
)


def sectores(autoridad: str, titulo: str) -> list[str]:
    """Sectores de una norma: el de cada sigla de su autoridad, más energía por su materia."""
    encontrados: list[str] = []
    for parte in autoridad.split("/"):
        sector = _POR_AUTORIDAD.get(parte)
        if sector and sector not in encontrados:
            encontrados.append(sector)
    if "energia" not in encontrados and _ENERGIA.search(plano(titulo)):
        encontrados.append("energia")
    return encontrados or ["otros"]
