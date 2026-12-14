from datetime import date

import pytest

from normas_mx.vigor import busca_vigor, interpreta, numero, suma_habiles, suma_meses

PUB = date(2025, 8, 20)


@pytest.mark.parametrize(
    ("texto", "valor"),
    [("180", 180), ("ciento ochenta", 180), ("sesenta", 60), ("trescientos sesenta", 360)],
)
def test_numero(texto: str, valor: int) -> None:
    assert numero(texto) == valor


def test_suma_meses_y_habiles() -> None:
    assert suma_meses(date(2025, 8, 31), 6) == date(2026, 2, 28)
    assert suma_habiles(date(2026, 10, 30), 1) == date(2026, 11, 2)  # viernes -> lunes


@pytest.mark.parametrize(
    ("frase", "fecha", "estimada"),
    [
        # Coincide con la ficha oficial del Catálogo para NOM-035-ENER-2025: 16/2/2026.
        (
            " a los 180 dias naturales, contados a partir del dia siguiente",
            date(2026, 2, 16),
            False,
        ),
        (" a los ciento ochenta (180) dias naturales siguientes", date(2026, 2, 16), False),
        (
            " 180 dias naturales contados a partir del dia natural siguiente",
            date(2026, 2, 16),
            False,
        ),
        (" en un plazo de 180 dias naturales contados", date(2026, 2, 16), False),
        (" a los seis meses siguientes de su publicacion", date(2026, 2, 20), False),
        (" a los 180 dias posteriores a su publicacion", date(2026, 2, 16), True),
        (" al dia siguiente de su publicacion", date(2025, 8, 21), False),
        (" al dia habil siguiente al de su publicacion", date(2025, 8, 21), True),
        (" el dia de su publicacion en el diario", PUB, False),
        (" a partir del 6 de octubre del 2026", date(2026, 10, 6), False),
        (" de forma escalonada: etapa 1, a los 180 dias naturales", date(2026, 2, 16), False),
    ],
)
def test_interpreta(frase: str, fecha: date, estimada: bool) -> None:
    resultado = interpreta(frase, PUB)
    assert resultado.fecha == fecha
    assert resultado.estimada is estimada


def test_sin_regla() -> None:
    assert interpreta(" cuando lo determine la autoridad", PUB).fecha is None


def test_busca_vigor_prefiere_los_transitorios() -> None:
    texto = (
        "CONSIDERANDO que la norma anterior. La presente Norma Oficial Mexicana entrará en vigor "
        "cuando se indique. 16. Transitorios Primero. La presente Norma Oficial Mexicana NOM-035-"
        "ENER-2025, Eficiencia. Límites. entrará en vigor a los 180 días naturales, contados a "
        "partir del día siguiente de su publicación. Segundo. Esta Norma Oficial Mexicana entrará "
        "en vigor a los 18 meses para otros productos."
    )
    resultado = busca_vigor(texto, PUB)
    assert resultado is not None
    assert resultado.fecha == date(2026, 2, 16)
    assert resultado.frase.startswith("La presente Norma Oficial Mexicana NOM-035")


def test_busca_vigor_sin_frase() -> None:
    assert busca_vigor("Texto sin la frase.", PUB) is None
