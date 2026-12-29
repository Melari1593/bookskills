"""Demostración del flujo completo, sin clave de API.

    python3 -m agente_interna.cli
    python3 -m agente_interna.cli --real   # usa ANTHROPIC_API_KEY
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import Evidencia, FuenteEnMemoria, Orquestador, Pasaje, Registro
from .proveedor import ProveedorAnthropic, ProveedorSimulado

NOTA_DEMO = (
    "Ana Rodríguez, CC 52.418.906, tel 3155551234. Mujer de 78 años. "
    "Consulta por neuralgia postherpética en dermatoma T6 desde hace "
    "tres semanas. Dolor 7/10. Toma tramadol 50 mg cada 8 horas. "
    "Creatinina 1,4 mg/dL, peso 54 kg."
)
IDENTIDADES_DEMO = {
    "nombre": "Ana Rodríguez",
    "documento": "52.418.906",
    "telefono": "3155551234",
}
SIGNOS_DEMO = {
    "fr": 18, "pas": 128, "estado_mental_alterado": False, "spo2": 95,
}
PASAJES_DEMO = [
    Pasaje(
        "Kelley 12.ª ed. (2025)", "cap. 48, p. 812",
        "La neuralgia postherpética se define por dolor que persiste más "
        "de tres meses tras la erupción.",
    ),
]
GUION_DEMO = {
    "A1": json.dumps(
        {
            "motivo": "neuralgia postherpética T6",
            "subjetivo": "dolor 7/10 de tres semanas",
            "objetivo": "creatinina 1,4 mg/dL, peso 54 kg",
            "problemas": ["neuralgia postherpética", "dolor no controlado"],
            "medicamentos": ["tramadol 50 mg c/8 h"],
            "datos_faltantes": ["escala de sueño", "efectos del tramadol"],
        },
        ensure_ascii=False,
    ),
    "A2": (
        "La neuralgia postherpética exige dolor persistente más de tres "
        "meses tras la erupción [Kelley 12.ª ed. (2025)|cap. 48, p. 812]."
    ),
    "A3": (
        "1. Neuralgia postherpética - falta confirmar la fecha de la erupción\n"
        "2. Radiculopatía torácica - falta examen de fuerza y sensibilidad"
    ),
    "A4": (
        "Paciente con dolor neuropático en T6. Se propone revisar la "
        "duración desde la erupción. Pendiente la aprobación de la médica "
        "tratante."
    ),
}


def _demostrar_dosis() -> None:
    """Muestra la validación determinista, que no pasa por el modelo."""
    from .calculadoras import crcl_cockcroft_gault
    from .dosis import validar_dosis

    crcl = crcl_cockcroft_gault(78, 54, 1.4, "F")
    print(f"\n  CrCl (Cockcroft-Gault): {crcl} mL/min")
    for dosis in (150, 300, 600):
        r = validar_dosis(
            "pregabalina", "neuralgia_postherpetica", dosis,
            funcion_renal=crcl, frecuencia="BID",
        )
        marca = "ok  " if r.valida else "BLOQ"
        print(f"  [{marca}] {dosis} mg/día — {r.mensaje}")
    sin_renal = validar_dosis(
        "pregabalina", "neuralgia_postherpetica", 150, funcion_renal=None
    )
    print(f"  [BLOQ] sin CrCl — {sin_renal.mensaje}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--real", action="store_true",
                    help="usa el proveedor real (requiere ANTHROPIC_API_KEY)")
    ap.add_argument("--auditoria", type=Path, default=None,
                    help="ruta del log de auditoría (JSONL)")
    args = ap.parse_args(argv)

    proveedor = (
        ProveedorAnthropic() if args.real else ProveedorSimulado(guion=GUION_DEMO)
    )
    registro = Registro(ruta=args.auditoria)
    orq = Orquestador(
        proveedor,
        Evidencia(fuentes=[FuenteEnMemoria(pasajes=PASAJES_DEMO)]),
        registro=registro,
    )

    print(f"Proveedor: {proveedor.nombre}")
    print("\n--- Módulos deterministas (sin LLM) ---")
    _demostrar_dosis()

    print("\n--- Flujo de agentes ---")
    r = orq.atender(
        NOTA_DEMO, IDENTIDADES_DEMO, signos=SIGNOS_DEMO,
        pregunta_evidencia="definición de neuralgia postherpética",
    )
    print(f"  Estado: {r.estado}")
    if "diferencial" in r.pasos:
        d = r.pasos["diferencial"]
        print(f"  Diferencial: {d['principal']} ({d['acuerdos']}, {d['etiqueta']})")
    if "evidencia" in r.pasos:
        print(f"  Fuentes: {', '.join(r.pasos['evidencia']['fuentes'])}")
    if r.alertas:
        print("  Alertas:")
        for a in r.alertas:
            print(f"    [{a.gravedad.name}] {a.mensaje}")
    if r.pendiente_de_aprobacion:
        print(f"  Espera aprobación: {', '.join(r.pendiente_de_aprobacion)}")
    if r.incidencias:
        print(f"  Incidencias: {r.incidencias}")
    if "documentacion" in r.pasos:
        print(f"\n  Nota propuesta:\n    {r.pasos['documentacion']}")

    integra, motivo = registro.verificar()
    print(f"\n  Auditoría: {motivo}")
    print(f"  Uso: {orq.pasarela.uso.llamadas} llamadas")
    return 0 if r.estado != "error" and integra else 1


if __name__ == "__main__":
    sys.exit(main())
