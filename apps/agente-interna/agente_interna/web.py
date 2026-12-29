"""Aplicación web local del agente de medicina interna.

Se sirve en 127.0.0.1. Los datos del paciente no salen del equipo: solo
el texto ya seudonimizado llega al modelo. La página no carga nada de
una CDN, así que funciona sin internet para todo lo que no sea el
modelo o PubMed.

    python3 -m agente_interna.web
    python3 -m agente_interna.web --puerto 8800 --auditoria ./auditoria.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any, Literal

from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import Evidencia, FuenteEnMemoria, Orquestador, Registro
from .calculadoras import (
    ErrorCalculo,
    crcl_cockcroft_gault,
    superficie_corporal_dubois,
    tfge_a_absoluto,
    tfge_ckd_epi_2021,
)
from .cli import GUION_DEMO, PASAJES_DEMO
from .dosis import REGISTRO, validar_dosis
from .guardian import banderas_rojas, bloquea
from .proveedor import ProveedorAnthropic, ProveedorSimulado

ESTATICOS = Path(__file__).parent / "static"
RAIZ_REPO = Path(__file__).resolve().parents[3]
COLA_RENAL = (
    RAIZ_REPO
    / ".claude/skills/apoyo-decision-clinica/references/reglas-dosis"
    / "cola-ajuste-renal.json"
)


# --- Esquemas ----------------------------------------------------------

class EntradaRenal(BaseModel):
    edad_anios: float = Field(gt=0, le=120)
    peso_kg: float = Field(gt=0, le=400)
    creatinina_mg_dl: float = Field(gt=0, le=30)
    sexo: Literal["F", "M"]
    talla_cm: float | None = Field(default=None, gt=0, le=260)


class EntradaDosis(BaseModel):
    farmaco: str
    indicacion: str
    dosis_diaria: float
    funcion_renal: float | None = None
    frecuencia: Literal["QD", "BID", "TID"] | None = None
    dias_en_300: int | None = None


class Identidad(BaseModel):
    """Datos que identifican. Nunca salen del equipo."""

    nombre: str = ""
    documento: str = ""
    telefono: str = ""

    def como_dict(self) -> dict[str, str]:
        return {k: v for k, v in self.model_dump().items() if v.strip()}


class Signos(BaseModel):
    fr: int | None = None
    pas: int | None = None
    estado_mental_alterado: bool | None = None
    spo2: int | None = None
    dolor_toracico: bool = False
    ecg_alterado: bool = False
    deficit_neurologico_agudo: bool = False


class EntradaConsulta(BaseModel):
    nota: str = Field(min_length=1)
    identidad: Identidad = Field(default_factory=Identidad)
    signos: Signos = Field(default_factory=Signos)
    pregunta_evidencia: str | None = None


# --- Aplicación --------------------------------------------------------

def crear_app(
    usar_proveedor_real: bool = False,
    ruta_auditoria: Path | None = None,
) -> FastAPI:
    app = FastAPI(
        title="Agente de medicina interna",
        version="0.1.0",
        description="Apoyo a la decisión clínica. No diagnostica ni prescribe.",
        docs_url="/api/docs",
    )
    registro = Registro(ruta=ruta_auditoria)
    estado: dict[str, Any] = {"real": usar_proveedor_real}

    def _orquestador() -> Orquestador:
        proveedor = (
            ProveedorAnthropic()
            if estado["real"]
            else ProveedorSimulado(guion=GUION_DEMO)
        )
        return Orquestador(
            proveedor,
            Evidencia(fuentes=[FuenteEnMemoria(pasajes=list(PASAJES_DEMO))]),
            registro=registro,
        )

    @app.get("/api/salud")
    def salud() -> dict[str, Any]:
        integra, motivo = registro.verificar()
        return {
            "estado": "ok",
            "proveedor": "anthropic" if estado["real"] else "simulado",
            "clave_presente": bool(os.environ.get("ANTHROPIC_API_KEY")),
            "reglas_de_dosis": [f"{f}/{i}" for f, i in REGISTRO],
            "biblioteca_local": "no configurada (demostración en memoria)",
            "auditoria": {"entradas": len(registro), "integra": integra,
                          "motivo": motivo},
            "aviso": "Apoya la decisión clínica. No la reemplaza.",
        }

    @app.post("/api/calculo/renal")
    def calculo_renal(datos: EntradaRenal) -> dict[str, Any]:
        try:
            crcl = crcl_cockcroft_gault(
                datos.edad_anios, datos.peso_kg,
                datos.creatinina_mg_dl, datos.sexo,
            )
            tfge = tfge_ckd_epi_2021(
                datos.edad_anios, datos.creatinina_mg_dl, datos.sexo
            )
            salida: dict[str, Any] = {
                "crcl_ml_min": crcl,
                "tfge_ml_min_173": tfge,
                "aviso": (
                    "No son intercambiables. Para dosificar, use la medida "
                    "que pide la ficha técnica del fármaco."
                ),
            }
            if datos.talla_cm:
                sc = superficie_corporal_dubois(datos.peso_kg, datos.talla_cm)
                salida["superficie_m2"] = sc
                salida["tfge_absoluta_ml_min"] = tfge_a_absoluto(tfge, sc)
            return salida
        except ErrorCalculo as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/api/dosis")
    def dosis(datos: EntradaDosis) -> dict[str, Any]:
        r = validar_dosis(
            datos.farmaco, datos.indicacion, datos.dosis_diaria,
            funcion_renal=datos.funcion_renal,
            frecuencia=datos.frecuencia,
            dias_en_300=datos.dias_en_300,
        )
        registro.anotar(
            "validacion_dosis", farmaco=datos.farmaco,
            valida=r.valida, factores=list(r.factores),
        )
        return {
            "valida": r.valida,
            "mensaje": r.mensaje,
            "rango_sugerido": r.rango_sugerido,
            "factores": list(r.factores),
            "bloquea": not r.valida,
        }

    @app.post("/api/banderas-rojas")
    def banderas(signos: Signos) -> dict[str, Any]:
        alertas = banderas_rojas(signos.model_dump())
        return {
            "bloquea": bloquea(alertas),
            "alertas": [a.como_dict() for a in alertas],
        }

    @app.post("/api/consulta")
    def consulta(datos: EntradaConsulta = Body(...)) -> JSONResponse:
        orq = _orquestador()
        try:
            r = orq.atender(
                datos.nota,
                datos.identidad.como_dict(),
                signos=datos.signos.model_dump(),
                pregunta_evidencia=datos.pregunta_evidencia,
            )
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        cuerpo = {
            "estado": r.estado,
            "bloqueado": r.bloqueado,
            "pasos": r.pasos,
            "alertas": [a.como_dict() for a in r.alertas],
            "pendiente_de_aprobacion": r.pendiente_de_aprobacion,
            "incidencias": r.incidencias,
            "uso": {
                "llamadas": orq.pasarela.uso.llamadas,
                "tokens_salida": orq.pasarela.uso.tokens_salida,
            },
        }
        # 200 incluso si está bloqueado: el bloqueo es un resultado
        # clínico válido, no un error de la petición.
        return JSONResponse(cuerpo)

    @app.post("/api/aprobacion")
    def aprobacion(
        paso: str = Body(..., embed=True),
        decision: Literal["aprobado", "rechazado"] = Body(..., embed=True),
        motivo: str = Body("", embed=True),
    ) -> dict[str, Any]:
        """Registra la decisión del profesional. Es el cierre del ciclo."""
        if decision == "rechazado" and not motivo.strip():
            raise HTTPException(
                status_code=422,
                detail="Un rechazo exige motivo. Queda en la auditoría.",
            )
        entrada = registro.anotar(
            "decision_humana", paso=paso, decision=decision, motivo=motivo,
        )
        return {"registrado": True, "hash": entrada["hash"]}

    @app.get("/api/auditoria")
    def auditoria(limite: int = 50) -> dict[str, Any]:
        integra, motivo = registro.verificar()
        entradas = list(registro)[-limite:]
        return {"integra": integra, "motivo": motivo, "entradas": entradas}

    @app.get("/api/cola-renal")
    def cola_renal() -> dict[str, Any]:
        if not COLA_RENAL.exists():
            raise HTTPException(
                status_code=404,
                detail=f"No se encontró la cola de reglas en {COLA_RENAL}",
            )
        return json.loads(COLA_RENAL.read_text(encoding="utf-8"))

    @app.get("/")
    def inicio() -> FileResponse:
        return FileResponse(ESTATICOS / "index.html")

    if ESTATICOS.exists():
        app.mount("/static", StaticFiles(directory=ESTATICOS), name="static")

    return app


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--puerto", type=int, default=8787)
    ap.add_argument(
        "--host", default="127.0.0.1",
        help="Por defecto solo escucha en este equipo. No lo exponga a la red "
             "sin autenticación: maneja datos de salud.",
    )
    ap.add_argument("--real", action="store_true",
                    help="usa el proveedor real (requiere ANTHROPIC_API_KEY)")
    ap.add_argument("--auditoria", type=Path, default=None)
    args = ap.parse_args(argv)

    import uvicorn

    if args.host != "127.0.0.1":
        print(
            "AVISO: está exponiendo una aplicación con datos de salud fuera "
            "de este equipo. Ley 1581 de 2012.\n"
        )
    print(f"Agente de medicina interna → http://{args.host}:{args.puerto}")
    uvicorn.run(
        crear_app(args.real, args.auditoria),
        host=args.host, port=args.puerto, log_level="warning",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
