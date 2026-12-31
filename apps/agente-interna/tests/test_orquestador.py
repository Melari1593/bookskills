"""Flujo completo con proveedor simulado. No necesita clave de API."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from agente_interna import (
    Evidencia,
    FuenteEnMemoria,
    Orquestador,
    Pasaje,
    ProveedorSimulado,
    Registro,
)
from agente_interna.orquestador import CONTROL_POR_PASO, Control

NOTA = (
    "María Gómez, CC 1.098.765.432. Tos de cinco días, fiebre y disnea. "
    "Toma losartán y metformina."
)
IDENTIDADES = {"nombre": "María Gómez", "documento": "1.098.765.432"}
SIGNOS_OK = {"fr": 18, "pas": 118, "estado_mental_alterado": False}

ESTRUCTURA = json.dumps(
    {
        "motivo": "tos y fiebre",
        "subjetivo": "tos de cinco días",
        "objetivo": "",
        "problemas": ["tos febril"],
        "medicamentos": ["losartán", "metformina"],
        "datos_faltantes": ["radiografía de tórax"],
    },
    ensure_ascii=False,
)

PASAJES = [
    Pasaje("Kelley 12.ª ed. (2025)", "cap. 72, p. 1183", "Texto sobre tos febril."),
]


def _orquestador(guion: dict[str, str], **kw) -> tuple[Orquestador, Registro]:
    registro = Registro()
    prov = ProveedorSimulado(guion=guion)
    ev = Evidencia(fuentes=[FuenteEnMemoria(pasajes=PASAJES)])
    return Orquestador(prov, ev, registro=registro, **kw), registro


GUION_BASE = {
    "A1": ESTRUCTURA,
    "A3": "1. Neumonía adquirida en la comunidad - falta radiografía",
    "A4": "Se propone solicitar radiografía de tórax.",
}


def test_flujo_completo() -> None:
    orq, registro = _orquestador(GUION_BASE)
    r = orq.atender(NOTA, IDENTIDADES, signos=SIGNOS_OK)
    assert r.estado == "completo"
    assert r.pasos["diferencial"]["principal"] == "Neumonía adquirida en la comunidad"
    assert r.pasos["diferencial"]["acuerdos"] == "3/3"
    assert registro.verificar()[0]


def test_el_modelo_nunca_ve_el_nombre() -> None:
    orq, _ = _orquestador(GUION_BASE)
    orq.atender(NOTA, IDENTIDADES, signos=SIGNOS_OK)
    enviado = " ".join(m for _, m in orq.proveedor.registro)  # type: ignore[attr-defined]
    assert enviado, "el proveedor no recibió ninguna llamada"
    assert "María Gómez" not in enviado
    assert "1.098.765.432" not in enviado


def test_la_nota_final_vuelve_identificada() -> None:
    guion = {**GUION_BASE, "A4": "Control de [NOMBRE_01] en una semana."}
    orq, _ = _orquestador(guion)
    r = orq.atender(NOTA, IDENTIDADES, signos=SIGNOS_OK)
    assert "María Gómez" in r.pasos["documentacion"]


def test_bandera_roja_detiene_antes_de_llamar_al_modelo() -> None:
    orq, registro = _orquestador(GUION_BASE)
    r = orq.atender(
        NOTA, IDENTIDADES,
        signos={"fr": 26, "pas": 92, "estado_mental_alterado": True},
    )
    assert r.bloqueado
    assert orq.pasarela.uso.llamadas == 0
    assert any(e["evento"] == "bloqueo" for e in registro)


def test_cita_inventada_bloquea_el_flujo() -> None:
    guion = {
        **GUION_BASE,
        "A2": "Según [Harrison 22.ª ed.|p. 500] el manejo es otro.",
    }
    orq, _ = _orquestador(guion)
    r = orq.atender(
        NOTA, IDENTIDADES, signos=SIGNOS_OK,
        pregunta_evidencia="manejo de la tos febril",
    )
    assert r.bloqueado
    assert any(a.codigo == "cita_inexistente" for a in r.alertas)


def test_baja_concordancia_marca_sin_bloquear() -> None:
    registro = Registro()
    orq = Orquestador(
        ProveedorSimulado(
            guion=GUION_BASE,
            guion_variable={
                "A3": [
                    "1. Neumonía - falta radiografía",
                    "1. Embolia pulmonar - falta angiotac",
                    "1. Falla cardíaca - falta BNP",
                ]
            },
        ),
        Evidencia(fuentes=[FuenteEnMemoria(pasajes=PASAJES)]),
        registro=registro,
    )
    r = orq.atender(NOTA, IDENTIDADES, signos=SIGNOS_OK)
    assert r.estado == "completo"
    assert any(a.codigo == "baja_concordancia" for a in r.alertas)
    assert r.pasos["diferencial"]["etiqueta"] == "baja concordancia: revisar"


def test_diferencial_y_documentacion_esperan_aprobacion() -> None:
    orq, _ = _orquestador(GUION_BASE)
    r = orq.atender(NOTA, IDENTIDADES, signos=SIGNOS_OK)
    assert "diferencial" in r.pendiente_de_aprobacion
    assert "documentacion" in r.pendiente_de_aprobacion


def test_el_sistema_no_actua_en_prescripcion() -> None:
    assert CONTROL_POR_PASO["prescripcion"] is Control.SOLO_HUMANO
    assert CONTROL_POR_PASO["diagnostico_final"] is Control.SOLO_HUMANO


def test_tope_de_llamadas_corta_el_flujo() -> None:
    orq, registro = _orquestador(GUION_BASE, max_llamadas=1)
    r = orq.atender(NOTA, IDENTIDADES, signos=SIGNOS_OK)
    assert r.estado == "error"
    assert any("Tope" in i for i in r.incidencias)
    assert any(e["evento"] == "tope_excedido" for e in registro)


def test_a1_con_salida_no_json_se_reporta() -> None:
    orq, _ = _orquestador({"A1": "no es json"})
    r = orq.atender(NOTA, IDENTIDADES, signos=SIGNOS_OK)
    assert r.estado == "error"
    assert any("ErrorAgente" in i for i in r.incidencias)


def test_incidencia_de_fuente_no_se_traga() -> None:
    class Rota:
        nombre = "rota"

        def buscar(self, consulta: str, k: int = 5):
            raise FileNotFoundError("No existe el índice")

    orq = Orquestador(
        ProveedorSimulado(guion=GUION_BASE), Evidencia(fuentes=[Rota()]),
    )
    r = orq.atender(
        NOTA, IDENTIDADES, signos=SIGNOS_OK, pregunta_evidencia="tos febril",
    )
    assert any("No existe el índice" in i for i in r.incidencias)


def test_auditoria_persistida_es_verificable(tmp_path: Path) -> None:
    ruta = tmp_path / "auditoria.jsonl"
    orq = Orquestador(
        ProveedorSimulado(guion=GUION_BASE),
        Evidencia(fuentes=[FuenteEnMemoria(pasajes=PASAJES)]),
        registro=Registro(ruta=ruta),
    )
    orq.atender(NOTA, IDENTIDADES, signos=SIGNOS_OK)
    assert Registro(ruta=ruta).verificar()[0]
