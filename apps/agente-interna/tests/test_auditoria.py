from __future__ import annotations

import json
from pathlib import Path

from agente_interna.auditoria import GENESIS, Registro


def test_primera_entrada_encadena_con_genesis() -> None:
    r = Registro()
    e = r.anotar("inicio", dato=1)
    assert e["previo"] == GENESIS


def test_cadena_integra() -> None:
    r = Registro()
    for i in range(5):
        r.anotar("paso", n=i)
    ok, motivo = r.verificar()
    assert ok, motivo
    assert "5 entradas" in motivo


def test_detecta_alteracion_de_contenido() -> None:
    r = Registro()
    r.anotar("paso", n=1)
    r.anotar("paso", n=2)
    r._entradas[0]["datos"]["n"] = 99
    ok, motivo = r.verificar()
    assert not ok and "alterado" in motivo


def test_detecta_entrada_borrada() -> None:
    r = Registro()
    for i in range(3):
        r.anotar("paso", n=i)
    del r._entradas[1]
    ok, _ = r.verificar()
    assert not ok


def test_persiste_y_relee(tmp_path: Path) -> None:
    ruta = tmp_path / "auditoria.jsonl"
    r1 = Registro(ruta=ruta)
    r1.anotar("inicio", proveedor="simulado")
    r1.anotar("fin", estado="completo")
    r2 = Registro(ruta=ruta)
    assert len(r2) == 2
    assert r2.verificar()[0]


def test_no_guarda_identificadores(tmp_path: Path) -> None:
    """El registro guarda seudónimos y conteos, nunca el valor original."""
    ruta = tmp_path / "a.jsonl"
    r = Registro(ruta=ruta)
    r.anotar("seudonimizacion", valores_sustituidos=3, residuo=0)
    contenido = ruta.read_text(encoding="utf-8")
    assert "valores_sustituidos" in contenido
    for linea in contenido.splitlines():
        datos = json.loads(linea)["datos"]
        assert all(not isinstance(v, str) or "@" not in v for v in datos.values())
