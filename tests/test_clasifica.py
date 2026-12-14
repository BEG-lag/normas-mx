import pytest

from normas_mx.clasifica import separa, tipo, titulo_norma

CASOS = [
    ("Proyecto de Norma Oficial Mexicana PROY-NOM035ENER2024, Eficiencia energética.", "proyecto"),
    (
        "Aviso de consulta pública del Proyecto de Norma Oficial Mexicana PROY-NOM-021-ASEA-2025, "
        "Prospecciones Sísmicas Marinas.",
        "proyecto",
    ),
    (
        "Respuesta a los comentarios recibidos al Proyecto de Norma Oficial Mexicana "
        "PROY-NOM-035-ENER-2024, Eficiencia energética.",
        "respuesta_comentarios",
    ),
    ("Norma Oficial Mexicana NOM-035-ENER-2025, Eficiencia energética.", "definitiva"),
    ("NOM-005-STPS-2025, Manejo de sustancias químicas peligrosas.", "definitiva"),
    (
        "Norma Oficial Mexicana de Emergencia NOM-EM-006-ASEA- 2025, Transporte de Gas Licuado.",
        "emergencia",
    ),
    (
        "Modificación de diversos puntos de la Norma Oficial Mexicana NOM- 059-SSA1-2015, Buenas "
        "prácticas de fabricación de medicamentos, publicada el 5 de febrero de 2016.",
        "modificacion",
    ),
    (
        "Acuerdo de modificación a las disposiciones transitorias de la Norma Oficial Mexicana "
        "NOM-174-SEMARNAT-2026, Límites máximos.",
        "modificacion",
    ),
    (
        "Fe de erratas a la Norma Oficial Mexicana NOM-037-SICT2-2026, Barreras de protección.",
        "aclaracion",
    ),
    (
        "Nota aclaratoria a la Norma Oficial Mexicana NOM-004-SAGARPA- 2018, Carne de bovino.",
        "aclaracion",
    ),
    (
        "Criterio de interpretación a la Norma Oficial Mexicana NOM-241- SSA1-2025, Buenas.",
        "interpretacion",
    ),
    (
        "Aviso por el cual se prorroga por un plazo de seis meses la vigencia de la Norma Oficial "
        "Mexicana de Emergencia NOM-EM-006-ASEA-2025, Transporte de Gas Licuado de Petróleo.",
        "prorroga",
    ),
    (
        "Acuerdo por el que se amplía el plazo de la segunda fase establecidas en el Transitorio "
        "Segundo de la Modificación a la Norma Oficial Mexicana NOM-051-SCFI/SSA1-2010, Etiqueta.",
        "prorroga",
    ),
    (
        "Aviso de cancelación de la Norma Oficial Mexicana NOM-022-SCT3- 2011, Que establece.",
        "cancelacion",
    ),
    (
        "Aviso de consulta pública del proyecto de cancelación de la Norma Oficial Mexicana "
        "NOM-077-SSA1-1994, Que establece.",
        "proyecto_cancelacion",
    ),
    (
        "Aviso de consulta pública del Proyecto de Modificación a la Norma Oficial Mexicana "
        "NOM-060-SAG/ZOO-2020, Especificaciones zoosanitarias.",
        "proyecto_modificacion",
    ),
    (
        "Aviso por el que se hace del conocimiento al público en general, que la Norma Oficial "
        "Mexicana NOM-027-SSA2-2007, Para la prevención y control de la lepra, permanece vigente.",
        "aviso_vigencia",
    ),
    (
        "Modificación al Aviso mediante el cual se informa a las personas permisionarias, se "
        "prorroga hasta el día 30 de junio de 2025 el periodo de verificación, ajustándose a las "
        "especificaciones de la NOM-068-SCT-2-2014.",
        "referencia",
    ),
    (
        "Convocatoria dirigida a las Unidades de Inspección para evaluar la conformidad de la "
        "Norma Oficial Mexicana NOM-020-ASEA- 2024, Transporte de gas natural.",
        "referencia",
    ),
]


@pytest.mark.parametrize(("titulo", "esperado"), CASOS)
def test_tipo(titulo: str, esperado: str) -> None:
    assert tipo(titulo) == esperado


def test_separa_la_norma_cancelada() -> None:
    objeto, canceladas = separa(
        "Norma Oficial Mexicana NOM-019-ASEA-2024, Instalaciones de procesamiento de gas natural. "
        "(Cancela a la NOM-137-SEMARNAT-2013, Contaminación atmosférica.)"
    )
    assert [c.canonica for c in objeto] == ["NOM-019-ASEA-2024"]
    assert [c.canonica for c in canceladas] == ["NOM-137-SEMARNAT-2013"]


def test_un_proyecto_cancelado_sin_prefijo_proy() -> None:
    _, canceladas = separa(
        "Respuestas a los comentarios al Proyecto PROY-NOM-008-TUR-2021, Guías (cancela al "
        "Proyecto de Norma Oficial Mexicana NOM-007-TUR-2018 publicado el 15 de noviembre de 2018 "
        "y cancelará la NOM-08-TUR-2002)"
    )
    assert [(c.canonica, c.proyecto) for c in canceladas] == [
        ("PROY-NOM-007-TUR-2018", True),
        ("NOM-008-TUR-2002", False),
    ]


def test_titulo_norma() -> None:
    titulo = (
        "Respuesta a los comentarios recibidos respecto del Proyecto de Norma Oficial Mexicana "
        "PROY-NOM-020-SSA-2024, Para establecimientos de salud, publicado el 18 de julio de 2024."
    )
    clave = separa(titulo)[0][0]
    assert titulo_norma(titulo, clave) == "Para establecimientos de salud."
