from __future__ import annotations

import pytest

from agente_interna.concordancia import evaluar, medir, primer_diagnostico


def test_extrae_primer_diagnostico_de_lista_numerada() -> None:
    texto = "1. Neumonía adquirida en la comunidad - falta radiografía\n2. Otra"
    assert primer_diagnostico(texto) == "Neumonía adquirida en la comunidad"


def test_extrae_de_vinetas() -> None:
    assert primer_diagnostico("- Celulitis (pierna)\n- Erisipela") == "Celulitis"


def test_sin_lista_devuelve_none() -> None:
    assert primer_diagnostico("No hay datos suficientes.") is None


def test_tres_de_tres_concuerda() -> None:
    c = evaluar(["1. Neumonía", "1. neumonia", "1. NEUMONÍA"])
    assert c.suficiente and c.acuerdos == 3


def test_dos_de_tres_concuerda() -> None:
    c = evaluar(["1. Neumonía", "1. Neumonía", "1. Embolia pulmonar"])
    assert c.suficiente and c.acuerdos == 2


def test_uno_de_tres_no_concuerda() -> None:
    c = evaluar(["1. Neumonía", "1. Embolia pulmonar", "1. Falla cardíaca"])
    assert not c.suficiente
    assert c.etiqueta == "baja concordancia: revisar"


def test_medir_ejecuta_n_veces() -> None:
    llamadas = {"n": 0}

    def generar() -> str:
        llamadas["n"] += 1
        return "1. Neumonía"

    c = medir(generar, n=3)
    assert llamadas["n"] == 3 and c.suficiente


def test_menos_de_dos_muestras_es_error() -> None:
    with pytest.raises(ValueError):
        medir(lambda: "1. X", n=1)
