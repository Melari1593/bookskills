"""Contrato: la regla en Python y la de TypeScript deben coincidir.

Los dos runtimes ejecutan los mismos casos de fixtures/casos-dosis.json.
Si alguien cambia un umbral en un solo lado, esta prueba falla.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from agente_interna.dosis import (
    PREGABALINA_NPH,
    ErrorRegla,
    suplemento_hemodialisis,
    tramo_renal,
    validar_dosis,
)

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "casos-dosis.json"
DATOS = json.loads(FIXTURE.read_text(encoding="utf-8"))


@pytest.mark.parametrize("caso", DATOS["casos"], ids=lambda c: c["id"])
def test_casos_compartidos(caso: dict) -> None:
    r = validar_dosis(
        DATOS["farmaco"],
        DATOS["indicacion"],
        caso["dosis_diaria"],
        funcion_renal=caso["crcl"],
        frecuencia=caso["frecuencia"],
        dias_en_300=caso["dias_en_300"],
    )
    assert r.valida is caso["valida"], f"{caso['id']}: {r.mensaje}"
    if "factor" in caso:
        assert caso["factor"] in r.factores, f"{caso['id']}: {r.factores}"
    if "max_esperado" in caso:
        assert r.rango_sugerido is not None
        assert r.rango_sugerido["max"] == caso["max_esperado"]


@pytest.mark.parametrize("fila", DATOS["suplemento_hemodialisis"],
                         ids=lambda f: f["esquema"])
def test_suplemento_por_esquema(fila: dict) -> None:
    assert suplemento_hemodialisis(
        PREGABALINA_NPH, fila["esquema"]
    ) == tuple(fila["suplemento"])


def test_dos_esquemas_comparten_75_mg_y_diferencian_suplemento() -> None:
    a = suplemento_hemodialisis(PREGABALINA_NPH, "50-75_QD")
    b = suplemento_hemodialisis(PREGABALINA_NPH, "75_QD")
    assert a != b


def test_medida_renal_incorrecta_bloquea() -> None:
    r = validar_dosis(
        "pregabalina", "neuralgia_postherpetica", 150,
        funcion_renal=80, medida="TFGe_CKD_EPI",
    )
    assert r.valida is False
    assert "medida_renal_incorrecta" in r.factores


def test_crcl_negativa_lanza_error_visible() -> None:
    with pytest.raises(ErrorRegla):
        tramo_renal(PREGABALINA_NPH, -1)


def test_farmaco_sin_regla_no_bloquea() -> None:
    r = validar_dosis("amlodipino", "hipertension", 10, funcion_renal=None)
    assert r.valida is True
    assert r.factores == ()
