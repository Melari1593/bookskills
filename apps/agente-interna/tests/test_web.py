"""Pruebas de la aplicación web. Usan TestClient; no abren puerto."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from agente_interna.web import crear_app

NOTA = (
    "Mujer de 78 años. Neuralgia postherpética T6 de tres semanas. "
    "Creatinina 1,4 mg/dL, peso 54 kg."
)
IDENTIDAD = {
    "nombre": "Ana Rodríguez",
    "documento": "52.418.906",
    "telefono": "3155551234",
}
SIGNOS_OK = {"fr": 18, "pas": 128, "estado_mental_alterado": False, "spo2": 95}


@pytest.fixture
def cliente(tmp_path: Path) -> TestClient:
    return TestClient(crear_app(False, tmp_path / "auditoria.jsonl"))


def test_salud(cliente: TestClient) -> None:
    r = cliente.get("/api/salud")
    assert r.status_code == 200
    d = r.json()
    assert d["proveedor"] == "simulado"
    assert "pregabalina/neuralgia_postherpetica" in d["reglas_de_dosis"]
    assert "No la reemplaza" in d["aviso"]


def test_la_pagina_se_sirve_sin_recursos_externos(cliente: TestClient) -> None:
    r = cliente.get("/")
    assert r.status_code == 200
    assert "<!doctype html>" in r.text.lower()
    assert "https://" not in r.text  # funciona sin internet


def test_calculo_renal(cliente: TestClient) -> None:
    r = cliente.post("/api/calculo/renal", json={
        "edad_anios": 78, "peso_kg": 54, "creatinina_mg_dl": 1.4, "sexo": "F",
    })
    assert r.status_code == 200
    d = r.json()
    assert d["crcl_ml_min"] == pytest.approx(28.2, abs=0.2)
    assert "intercambiables" in d["aviso"]


def test_calculo_renal_rechaza_creatinina_cero(cliente: TestClient) -> None:
    r = cliente.post("/api/calculo/renal", json={
        "edad_anios": 78, "peso_kg": 54, "creatinina_mg_dl": 0, "sexo": "F",
    })
    assert r.status_code == 422


def test_dosis_bloquea_sin_funcion_renal(cliente: TestClient) -> None:
    r = cliente.post("/api/dosis", json={
        "farmaco": "pregabalina", "indicacion": "neuralgia_postherpetica",
        "dosis_diaria": 150, "funcion_renal": None,
    })
    d = r.json()
    assert d["valida"] is False and d["bloquea"] is True
    assert "renal_faltante" in d["factores"]


def test_dosis_bloquea_300_con_crcl_28(cliente: TestClient) -> None:
    """El caso del ejemplo: 300 mg/día es demasiado para CrCl 28."""
    r = cliente.post("/api/dosis", json={
        "farmaco": "pregabalina", "indicacion": "neuralgia_postherpetica",
        "dosis_diaria": 300, "funcion_renal": 28.2, "frecuencia": "BID",
    })
    d = r.json()
    assert d["valida"] is False
    assert d["rango_sugerido"]["max"] == 150


def test_dosis_acepta_150_con_crcl_28(cliente: TestClient) -> None:
    r = cliente.post("/api/dosis", json={
        "farmaco": "pregabalina", "indicacion": "neuralgia_postherpetica",
        "dosis_diaria": 150, "funcion_renal": 28.2, "frecuencia": "BID",
    })
    assert r.json()["valida"] is True


def test_banderas_rojas(cliente: TestClient) -> None:
    r = cliente.post("/api/banderas-rojas", json={
        "fr": 26, "pas": 92, "estado_mental_alterado": True,
    })
    d = r.json()
    assert d["bloquea"] is True
    assert d["alertas"][0]["gravedad"] == "CRITICA"


def test_consulta_completa(cliente: TestClient) -> None:
    r = cliente.post("/api/consulta", json={
        "nota": NOTA, "identidad": IDENTIDAD, "signos": SIGNOS_OK,
        "pregunta_evidencia": "definición de neuralgia postherpética",
    })
    assert r.status_code == 200
    d = r.json()
    assert d["estado"] == "completo"
    assert d["pasos"]["diferencial"]["acuerdos"] == "3/3"
    assert "diferencial" in d["pendiente_de_aprobacion"]


def test_consulta_bloqueada_responde_200_no_error(cliente: TestClient) -> None:
    """Un bloqueo clínico es un resultado válido, no un fallo de la petición."""
    r = cliente.post("/api/consulta", json={
        "nota": NOTA, "identidad": IDENTIDAD,
        "signos": {"fr": 26, "pas": 92, "estado_mental_alterado": True},
    })
    assert r.status_code == 200
    d = r.json()
    assert d["bloqueado"] is True
    assert d["uso"]["llamadas"] == 0  # no se gastó ninguna llamada


def test_la_respuesta_no_filtra_el_documento(cliente: TestClient) -> None:
    r = cliente.post("/api/consulta", json={
        "nota": NOTA + " Documento 52.418.906.", "identidad": IDENTIDAD,
        "signos": SIGNOS_OK,
    })
    cuerpo = r.text
    # La nota final sí puede traer el nombre (se reidentifica para la médica),
    # pero la estructura intermedia que vio el modelo no trae el documento.
    assert "52.418.906" not in str(r.json()["pasos"].get("estructuracion", ""))


def test_aprobacion_exige_motivo_si_rechaza(cliente: TestClient) -> None:
    r = cliente.post("/api/aprobacion", json={
        "paso": "diferencial", "decision": "rechazado", "motivo": "  ",
    })
    assert r.status_code == 422
    assert "motivo" in r.json()["detail"].lower()


def test_aprobacion_queda_en_auditoria(cliente: TestClient) -> None:
    cliente.post("/api/aprobacion", json={
        "paso": "diferencial", "decision": "aprobado", "motivo": "",
    })
    d = cliente.get("/api/auditoria").json()
    assert d["integra"] is True
    assert any(e["evento"] == "decision_humana" for e in d["entradas"])


def test_auditoria_persiste_entre_peticiones(cliente: TestClient) -> None:
    cliente.post("/api/consulta", json={
        "nota": NOTA, "identidad": IDENTIDAD, "signos": SIGNOS_OK,
    })
    d = cliente.get("/api/auditoria").json()
    assert d["integra"] is True
    assert len(d["entradas"]) >= 5


def test_cola_renal_trae_100(cliente: TestClient) -> None:
    r = cliente.get("/api/cola-renal")
    assert r.status_code == 200
    d = r.json()
    assert d["count"] == 100
    assert len(d["drugs"]) == 100
    assert any(x["rule_status"] == "done" for x in d["drugs"])


def test_nota_vacia_es_rechazada(cliente: TestClient) -> None:
    r = cliente.post("/api/consulta", json={"nota": ""})
    assert r.status_code == 422
