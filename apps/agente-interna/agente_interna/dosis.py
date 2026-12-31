"""Validación de dosis. Puerto en Python del registro de reglas del CDSS.

La fuente de verdad de cada umbral es el archivo de regla de la skill
`apoyo-decision-clinica` (TypeScript). Este módulo lo replica para el
agente en Python. Las dos implementaciones se contrastan con el archivo
compartido `fixtures/casos-dosis.json`, que ambas suites ejecutan.

Si cambia un umbral, cambia los dos y el archivo de casos. La prueba de
contrato falla si se desincronizan.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Frecuencia = Literal["QD", "BID", "TID"]
MedidaRenal = Literal["CrCl_CockcroftGault", "TFGe_CKD_EPI"]


class ErrorRegla(RuntimeError):
    """Fallo del motor de reglas. Nunca se silencia."""


@dataclass(frozen=True)
class TramoRenal:
    min_crcl: float           # límite inferior, inclusivo salvo min_exclusivo
    inicio_diario: float
    max_diario: float
    frecuencias: tuple[Frecuencia, ...]
    min_exclusivo: bool = False  # True: el límite no pertenece al tramo (CrCl > min)


@dataclass(frozen=True)
class ReglaDosis:
    farmaco: str
    indicacion: str
    via: str
    unidad: str
    tipico_min: float
    tipico_max: float
    max_absoluto: float
    renal_obligatoria: bool
    medida_renal: MedidaRenal
    tramos: tuple[TramoRenal, ...]
    fuente: dict[str, str]
    suplemento_hd: dict[str, tuple[float, float]] = field(default_factory=dict)
    dias_min_en_300: int | None = None


@dataclass(frozen=True)
class ResultadoDosis:
    valida: bool
    mensaje: str
    rango_sugerido: dict[str, float] | None
    factores: tuple[str, ...]


# --- Reglas verificadas -------------------------------------------------
# Fuente: FDA, LYRICA Prescribing Information, revisión 11/2026,
# Reference ID 5911665, secciones 2.2 y 2.8. Verificado el 2026-12-09.
PREGABALINA_NPH = ReglaDosis(
    farmaco="pregabalina",
    indicacion="neuralgia_postherpetica",
    via="oral",
    unidad="mg/día",
    tipico_min=150,
    tipico_max=300,
    max_absoluto=600,
    renal_obligatoria=True,
    medida_renal="CrCl_CockcroftGault",
    tramos=(
        # CrCl 30 cae en el tramo 15-30, el estricto (decisión clínica de la
        # Dra. Karla, 2026-12-31; la fuente repite el 30 en dos tramos).
        # CrCl 60 cae en >= 60, como dice la ficha.
        TramoRenal(60, 150, 600, ("BID", "TID")),
        TramoRenal(30, 75, 300, ("BID", "TID"), min_exclusivo=True),
        TramoRenal(15, 25, 150, ("QD", "BID")),
        TramoRenal(0, 25, 75, ("QD",)),
    ),
    suplemento_hd={
        "25_QD": (25, 50),
        "25-50_QD": (50, 75),
        "50-75_QD": (75, 100),
        "75_QD": (100, 150),
    },
    dias_min_en_300=14,
    fuente={
        "ref": "FDA LYRICA 021446s047, Reference ID 5911665",
        "revision": "2026-11",
        "verificado": "2026-12-09",
        "url": "https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/021446s047lbl.pdf",
    },
)

REGISTRO: dict[tuple[str, str], ReglaDosis] = {
    ("pregabalina", "neuralgia_postherpetica"): PREGABALINA_NPH,
}


def obtener_regla(farmaco: str, indicacion: str) -> ReglaDosis | None:
    return REGISTRO.get((farmaco.lower(), indicacion.lower()))


def tramo_renal(regla: ReglaDosis, crcl: float) -> TramoRenal:
    if crcl is None or crcl < 0:
        raise ErrorRegla(f"CrCl inválida: {crcl}")
    for t in regla.tramos:
        if (crcl > t.min_crcl) if t.min_exclusivo else (crcl >= t.min_crcl):
            return t
    raise ErrorRegla(f"Sin tramo renal para CrCl {crcl}")


def validar_dosis(
    farmaco: str,
    indicacion: str,
    dosis_diaria: float,
    funcion_renal: float | None = None,
    medida: MedidaRenal | None = None,
    frecuencia: Frecuencia | None = None,
    dias_en_300: int | None = None,
) -> ResultadoDosis:
    """Valida una dosis diaria total.

    Bloquea cuando falta la función renal y la regla la exige, igual que
    con el peso en los fármacos en mg/kg.
    """
    regla = obtener_regla(farmaco, indicacion)
    if regla is None:
        return ResultadoDosis(True, "Sin reglas de validación", None, ())

    if not isinstance(dosis_diaria, (int, float)) or dosis_diaria <= 0:
        return ResultadoDosis(False, "Dosis inválida", None, ("dosis_invalida",))

    factores: list[str] = []

    if regla.renal_obligatoria:
        if funcion_renal is None or funcion_renal < 0:
            return ResultadoDosis(
                False,
                f"{regla.farmaco} exige función renal ({regla.medida_renal})",
                None,
                ("renal_faltante",),
            )
        # No aceptar una medida distinta a la que pide la ficha.
        if medida is not None and medida != regla.medida_renal:
            return ResultadoDosis(
                False,
                f"La ficha pide {regla.medida_renal}; se recibió {medida}",
                None,
                ("medida_renal_incorrecta",),
            )
        factores.append("renal")

    tramo = tramo_renal(regla, float(funcion_renal))
    rango = {"min": tramo.inicio_diario, "max": tramo.max_diario}

    if dosis_diaria > regla.max_absoluto:
        return ResultadoDosis(
            False,
            f"Supera el máximo absoluto de {regla.max_absoluto:g} {regla.unidad}",
            rango,
            tuple(factores + ["max_absoluto"]),
        )
    if dosis_diaria > tramo.max_diario:
        return ResultadoDosis(
            False,
            f"Supera el máximo de {tramo.max_diario:g} {regla.unidad} "
            f"para función renal {funcion_renal:g}",
            rango,
            tuple(factores),
        )
    if frecuencia is not None and frecuencia not in tramo.frecuencias:
        return ResultadoDosis(
            False,
            f"Frecuencia {frecuencia} no indicada; use "
            f"{' o '.join(tramo.frecuencias)}",
            rango,
            tuple(factores + ["frecuencia"]),
        )
    if regla.dias_min_en_300 is not None and dosis_diaria > 300:
        factores.append("titulacion")
        if dias_en_300 is None or dias_en_300 < regla.dias_min_en_300:
            return ResultadoDosis(
                False,
                "Más de 300 mg/día exige 2 a 4 semanas previas con "
                "300 mg/día bien toleradas",
                {"min": tramo.inicio_diario, "max": 300},
                tuple(factores),
            )

    return ResultadoDosis(True, "Dentro del rango", rango, tuple(factores))


def suplemento_hemodialisis(regla: ReglaDosis, esquema: str) -> tuple[float, float]:
    """Suplemento posdiálisis por esquema, no por miligramos.

    Dos esquemas distintos comparten el valor de 75 mg y tienen
    suplementos diferentes.
    """
    if esquema not in regla.suplemento_hd:
        raise ErrorRegla(f"Esquema de diálisis desconocido: {esquema}")
    return regla.suplemento_hd[esquema]
