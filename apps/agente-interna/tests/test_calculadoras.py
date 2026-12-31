from __future__ import annotations

import pytest

from agente_interna.calculadoras import (
    ErrorCalculo,
    cha2ds2_va,
    crcl_cockcroft_gault,
    news2,
    qsofa,
    superficie_corporal_dubois,
    tfge_a_absoluto,
    tfge_ckd_epi_2021,
)


def test_crcl_hombre() -> None:
    # (140-60)*80 / (72*1.0) = 88.9
    assert crcl_cockcroft_gault(60, 80, 1.0, "M") == pytest.approx(88.9, abs=0.1)


def test_crcl_mujer_aplica_factor() -> None:
    hombre = crcl_cockcroft_gault(60, 70, 1.2, "M")
    mujer = crcl_cockcroft_gault(60, 70, 1.2, "F")
    assert mujer == pytest.approx(hombre * 0.85, abs=0.2)


def test_crcl_rechaza_creatinina_cero() -> None:
    with pytest.raises(ErrorCalculo):
        crcl_cockcroft_gault(60, 70, 0, "M")


def test_crcl_rechaza_sexo_invalido() -> None:
    with pytest.raises(ErrorCalculo):
        crcl_cockcroft_gault(60, 70, 1.0, "X")


def test_ckd_epi_mujer_creatinina_normal() -> None:
    # Valor de referencia de la ecuación de 2021.
    assert tfge_ckd_epi_2021(55, 0.8, "F") == pytest.approx(87.0, abs=0.5)


def test_ckd_epi_y_crcl_no_son_iguales() -> None:
    """La distinción que exige la regla de pregabalina."""
    crcl = crcl_cockcroft_gault(78, 55, 1.3, "F")
    tfge = tfge_ckd_epi_2021(78, 1.3, "F")
    assert abs(crcl - tfge) > 5


def test_conversion_a_absoluto() -> None:
    sc = superficie_corporal_dubois(55, 155)
    assert tfge_a_absoluto(45, sc) < 45  # superficie menor a 1,73 m²


def test_qsofa_dos_puntos_es_alto() -> None:
    r = qsofa(24, 95, False)
    assert r.total == 2 and r.riesgo == "alto"


def test_news2_caso_grave() -> None:
    r = news2(24, 93, True, 38.5, 100, 110, "voz")
    assert r.total >= 7 and r.riesgo == "alto"


def test_news2_un_parametro_en_tres_sube_a_medio() -> None:
    r = news2(26, 98, False, 37.0, 120, 70, "alerta")
    assert r.componentes["fr"] == 3
    assert r.riesgo in ("medio", "alto")


def test_news2_normal_es_bajo() -> None:
    assert news2(16, 98, False, 36.6, 120, 70, "alerta").total == 0


def test_news2_rechaza_conciencia_invalida() -> None:
    with pytest.raises(ErrorCalculo):
        news2(16, 98, False, 36.6, 120, 70, "somnoliento")


def test_cha2ds2_va_no_usa_sexo() -> None:
    r = cha2ds2_va(False, True, 80, True, False, False)
    assert r.total == 4  # HTA 1 + edad>=75 2 + DM 1
    assert "sexo" not in r.componentes
