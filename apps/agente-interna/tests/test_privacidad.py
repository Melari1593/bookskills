from __future__ import annotations

import pytest

from agente_interna.privacidad import (
    ErrorSeudonimizacion,
    contiene_identificador,
    reidentificar,
    seudonimizar,
)

NOTA = (
    "Paciente María Gómez, CC 1.098.765.432, tel 3101234567, "
    "correo maria.gomez@example.com. Consulta por dolor torácico. "
    "HC-998877."
)
IDENTIDADES = {"nombre": "María Gómez", "documento": "1.098.765.432"}


def test_quita_nombre_y_documento() -> None:
    texto, boveda = seudonimizar(NOTA, IDENTIDADES)
    assert "María Gómez" not in texto
    assert "1.098.765.432" not in texto
    assert len(boveda) >= 2


def test_no_deja_identificadores_por_patron() -> None:
    texto, _ = seudonimizar(NOTA, IDENTIDADES)
    assert contiene_identificador(texto) == []


def test_conserva_el_dato_clinico() -> None:
    texto, _ = seudonimizar(NOTA, IDENTIDADES)
    assert "dolor torácico" in texto


def test_reidentificar_restituye() -> None:
    texto, boveda = seudonimizar(NOTA, IDENTIDADES)
    assert "María Gómez" in reidentificar(texto, boveda)


def test_mismo_valor_recibe_el_mismo_seudonimo() -> None:
    texto, _ = seudonimizar(
        "Juan Pérez volvió. Juan Pérez mejoró.", {"nombre": "Juan Pérez"}
    )
    assert texto.count("[NOMBRE_01]") == 2


def test_texto_no_string_lanza_error() -> None:
    with pytest.raises(ErrorSeudonimizacion):
        seudonimizar(None, {})  # type: ignore[arg-type]


def test_documento_desconocido_tambien_se_quita() -> None:
    texto, _ = seudonimizar("Acompañante CC 79456123.", {})
    assert "79456123" not in texto
