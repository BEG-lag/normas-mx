import pytest

from normas_mx.clave import busca


@pytest.mark.parametrize(
    ("texto", "canonica", "serie"),
    [
        ("Proyecto PROY-NOM035ENER2024, Eficiencia", "PROY-NOM-035-ENER-2024", "NOM-035-ENER"),
        (
            "de la Norma Oficial Mexicana NOM- 059-SSA1-2015, Buenas",
            "NOM-059-SSA1-2015",
            "NOM-059-SSA1",
        ),
        ("cancelación de la NOM-022-SCT3- 2011, Que", "NOM-022-SCT3-2011", "NOM-022-SICT3"),
        ("Cancelación de la NOM-021/3- SCT3-2010, Que", "NOM-021-3-SCT3-2010", "NOM-021-3-SICT3"),
        ("NOM-036-1-STPS-2018", "NOM-036-1-STPS-2018", "NOM-036-1-STPS"),
        ("NOM-087-SEMARNAT-SSA1-2002", "NOM-087-SEMARNAT/SSA1-2002", "NOM-087-SEMARNAT/SSA1"),
        ("NOM-001-CRE-SCFI-2019", "NOM-001-CRE/SCFI-2019", "NOM-001-CRE/SE"),
        ("NOM-011-1-SCT-2-2022", "NOM-011-1-SCT2-2022", "NOM-011-1-SICT2"),
        ("NOM-\xad010-\xadSAG-GAN-\xad2015", "NOM-010-SAG/GAN-2015", "NOM-010-SAG/GAN"),
        ("PROY-NOM-022ENER/SE2024, Eficiencia", "PROY-NOM-022-ENER/SE-2024", "NOM-022-ENER/SE"),
        ("PROY-NOM-011-SICT2/2025, Condiciones", "PROY-NOM-011-SICT2-2025", "NOM-011-SICT2"),
        ("numeral 5.6 de la NOM-040-SCT-2-2012 vigente", "NOM-040-SCT2-2012", "NOM-040-SICT2"),
        ("Emergencia NOM-EM-008-ASEA- 2026, Transporte", "NOM-EM-008-ASEA-2026", "NOM-EM-008-ASEA"),
        ("cancela la NOM-08-TUR-2002, Que", "NOM-008-TUR-2002", "NOM-008-TUR"),
        (
            "PROY-NOM-059- SEMARNAT-2025, Protección",
            "PROY-NOM-059-SEMARNAT-2025",
            "NOM-059-SEMARNAT",
        ),
        (
            "la NOM-051-SCFI/SSA1-2010, Especificaciones",
            "NOM-051-SCFI/SSA1-2010",
            "NOM-051-SE/SSA1",
        ),
        ("NOM-004-SAGARPA- 2018, Carne", "NOM-004-SAGARPA-2018", "NOM-004-SAG"),
    ],
)
def test_variantes_de_captura(texto: str, canonica: str, serie: str) -> None:
    claves = busca(texto)
    assert [c.canonica for c in claves] == [canonica]
    assert claves[0].serie == serie


def test_varias_claves_en_orden_y_sin_repetir() -> None:
    texto = (
        "Norma Oficial Mexicana NOM-019-ASEA-2024, Instalaciones (cancela a la "
        "NOM-137-SEMARNAT-2013, Contaminación) NOM-019-ASEA-2024"
    )
    assert [c.canonica for c in busca(texto)] == ["NOM-019-ASEA-2024", "NOM-137-SEMARNAT-2013"]


@pytest.mark.parametrize(
    "texto",
    [
        "Programa Nacional de Infraestructura de la Calidad 2026.",
        "NOMBRAMIENTO de la persona titular",
        "Norma Mexicana NMX-AA-001-SCFI-2019",
    ],
)
def test_sin_falsos_positivos(texto: str) -> None:
    assert busca(texto) == []
