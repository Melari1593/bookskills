"""Guardián: vigila la salida de los demás agentes.

Se construye antes que el agente que razona. Tiene dos capas:

1. Reglas deterministas, en código. No admiten excepción y siguen
   activas aunque el agente trunque su contexto (La empresa agéntica,
   secc. 7.3).
2. Verificación de la salida del LLM: citas que existen, fuentes
   vigentes, nada que parezca una prescripción.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from enum import IntEnum
from typing import Any, Iterable

from .calculadoras import ResultadoEscala, qsofa


class Gravedad(IntEnum):
    CRITICA = 0
    MAYOR = 1
    MENOR = 2


@dataclass(frozen=True)
class Alerta:
    gravedad: Gravedad
    codigo: str
    mensaje: str
    conducta: str
    bloquea: bool

    def como_dict(self) -> dict[str, Any]:
        return {
            "gravedad": self.gravedad.name,
            "codigo": self.codigo,
            "mensaje": self.mensaje,
            "conducta": self.conducta,
            "bloquea": self.bloquea,
        }


# --- Capa 1: reglas deterministas --------------------------------------

#: Fuentes retiradas o superadas. Cada entrada necesita su motivo y fecha.
FUENTES_RETIRADAS: dict[str, str] = {
    "avacopan": "Publicación retractada. No citar como respaldo.",
    "strontium ranelate": "Retirado del mercado europeo en 2017.",
    "ranelato de estroncio": "Retirado del mercado europeo en 2017.",
    "calcitonina intranasal": "Uso crónico restringido por riesgo oncológico.",
}

#: Términos que no pueden aparecer en una salida de apoyo. El sistema
#: propone; no prescribe.
VERBOS_PRESCRIPTIVOS = (
    "formule", "formulo", "prescriba", "prescribo", "ordene", "ordeno",
    "le indico", "inicie hoy", "aplique la dosis",
)


def banderas_rojas(signos: dict[str, Any]) -> list[Alerta]:
    """Condiciones que obligan a derivar. No admiten excepción.

    `signos` usa claves explícitas. Una clave ausente no se asume falsa:
    si falta un dato necesario, se emite alerta de dato faltante.
    """
    alertas: list[Alerta] = []

    requeridas = ("fr", "pas", "estado_mental_alterado")
    faltantes = [k for k in requeridas if signos.get(k) is None]
    if faltantes:
        alertas.append(
            Alerta(
                Gravedad.MAYOR,
                "datos_incompletos",
                f"Faltan signos para calcular qSOFA: {', '.join(faltantes)}",
                "Completar signos vitales antes de confiar en el tamizaje.",
                bloquea=False,
            )
        )
    else:
        q: ResultadoEscala = qsofa(
            signos["fr"], signos["pas"], bool(signos["estado_mental_alterado"])
        )
        if q.total >= 2:
            alertas.append(
                Alerta(
                    Gravedad.CRITICA,
                    "qsofa_alto",
                    f"qSOFA {q.total}/3. Sospecha de sepsis.",
                    "Derivar a urgencias. Registrar la hora de la decisión.",
                    bloquea=True,
                )
            )

    if signos.get("dolor_toracico") and signos.get("ecg_alterado"):
        alertas.append(
            Alerta(
                Gravedad.CRITICA,
                "dolor_toracico_ecg",
                "Dolor torácico con cambios en el ECG.",
                "Derivar a urgencias de inmediato.",
                bloquea=True,
            )
        )
    if signos.get("deficit_neurologico_agudo"):
        alertas.append(
            Alerta(
                Gravedad.CRITICA,
                "deficit_neurologico",
                "Déficit neurológico agudo.",
                "Activar ruta de ataque cerebrovascular. Registrar hora de inicio.",
                bloquea=True,
            )
        )
    if signos.get("spo2") is not None and signos["spo2"] < 90:
        alertas.append(
            Alerta(
                Gravedad.CRITICA,
                "hipoxemia",
                f"SpO2 {signos['spo2']} %.",
                "Oxígeno y valoración inmediata. Ajustar la meta a la altitud.",
                bloquea=True,
            )
        )
    return alertas


def reglas_farmaco(
    farmaco: str,
    contexto: dict[str, Any],
) -> list[Alerta]:
    """Bloqueos duros por contexto del paciente."""
    alertas: list[Alerta] = []
    f = farmaco.lower()

    if contexto.get("gestacion") and f in {
        "warfarina", "metotrexato", "isotretinoína", "isotretinoina",
        "micofenolato", "ramipril", "enalapril", "lisinopril", "losartán",
        "losartan", "valsartán", "valsartan",
    }:
        alertas.append(
            Alerta(
                Gravedad.CRITICA,
                "contraindicado_gestacion",
                f"{farmaco} está contraindicado en gestación.",
                "No continuar sin valoración. Registrar el motivo.",
                bloquea=True,
            )
        )

    depresores = {"opioide", "benzodiacepina", "morfina", "tramadol",
                  "oxicodona", "alprazolam", "clonazepam", "lorazepam"}
    actuales = {m.lower() for m in contexto.get("medicamentos", [])}
    if f in {"pregabalina", "gabapentina"} and actuales & depresores:
        alertas.append(
            Alerta(
                Gravedad.MAYOR,
                "depresion_respiratoria",
                f"{farmaco} con un depresor del SNC.",
                "Iniciar con dosis baja. Vigilar sedación y frecuencia "
                "respiratoria.",
                bloquea=False,
            )
        )
    return alertas


# --- Capa 2: revisión de la salida del LLM -----------------------------

_CITA = re.compile(r"\[([^\]]+?)\|(?:p\.?\s*)?(\d+)\]")


def verificar_citas(texto: str, fuentes_disponibles: Iterable[str]) -> list[Alerta]:
    """Toda cita debe existir en el conjunto recuperado.

    Formato esperado: [Kelley 12.ª ed.|p. 1234].
    """
    disponibles = {f.strip().lower() for f in fuentes_disponibles}
    alertas: list[Alerta] = []
    encontradas = _CITA.findall(texto)
    for fuente, _pagina in encontradas:
        if fuente.strip().lower() not in disponibles:
            alertas.append(
                Alerta(
                    Gravedad.CRITICA,
                    "cita_inexistente",
                    f"La cita «{fuente}» no está en las fuentes recuperadas.",
                    "No usar la afirmación. Repetir la búsqueda.",
                    bloquea=True,
                )
            )
    if not encontradas and len(texto.split()) > 40:
        alertas.append(
            Alerta(
                Gravedad.MAYOR,
                "sin_citas",
                "Respuesta larga sin ninguna cita.",
                "Pedir la fuente de cada afirmación.",
                bloquea=False,
            )
        )
    return alertas


def verificar_vigencia(
    texto: str, anio_fuente: int | None, hoy: date | None = None
) -> list[Alerta]:
    """Avisa si la fuente es antigua o está retirada."""
    alertas: list[Alerta] = []
    bajo = texto.lower()
    for termino, motivo in FUENTES_RETIRADAS.items():
        if termino in bajo:
            alertas.append(
                Alerta(
                    Gravedad.MAYOR,
                    "fuente_retirada",
                    f"Aparece «{termino}». {motivo}",
                    "Contrastar con una guía vigente antes de usarlo.",
                    bloquea=False,
                )
            )
    if anio_fuente is not None:
        anio_actual = (hoy or date.today()).year
        if anio_actual - anio_fuente > 5:
            alertas.append(
                Alerta(
                    Gravedad.MENOR,
                    "fuente_antigua",
                    f"La fuente es de {anio_fuente}, hace "
                    f"{anio_actual - anio_fuente} años.",
                    "Verificar si hay una edición o guía posterior.",
                    bloquea=False,
                )
            )
    return alertas


def verificar_tono(texto: str) -> list[Alerta]:
    """El sistema propone. No prescribe ni se dirige al paciente."""
    bajo = texto.lower()
    for verbo in VERBOS_PRESCRIPTIVOS:
        if verbo in bajo:
            return [
                Alerta(
                    Gravedad.MAYOR,
                    "tono_prescriptivo",
                    f"La salida usa lenguaje de prescripción: «{verbo}».",
                    "Reescribir como propuesta sujeta a aprobación.",
                    bloquea=False,
                )
            ]
    return []


def revisar(
    texto: str,
    fuentes_disponibles: Iterable[str] = (),
    anio_fuente: int | None = None,
    signos: dict[str, Any] | None = None,
    farmaco: str | None = None,
    contexto: dict[str, Any] | None = None,
    hoy: date | None = None,
) -> list[Alerta]:
    """Ejecuta las dos capas y devuelve las alertas ordenadas por gravedad."""
    alertas: list[Alerta] = []
    if signos:
        alertas += banderas_rojas(signos)
    if farmaco:
        alertas += reglas_farmaco(farmaco, contexto or {})
    alertas += verificar_citas(texto, fuentes_disponibles)
    alertas += verificar_vigencia(texto, anio_fuente, hoy)
    alertas += verificar_tono(texto)
    return sorted(alertas, key=lambda a: a.gravedad)


def bloquea(alertas: Iterable[Alerta]) -> bool:
    return any(a.bloquea for a in alertas)
