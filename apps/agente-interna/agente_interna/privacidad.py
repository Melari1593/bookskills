"""Seudonimización de datos clínicos (patrón sly_data).

El LLM nunca recibe identificadores. El código los quita antes y los
devuelve después. Fuente del patrón: La empresa agéntica, secc. 1.3.

Normas que aplican en Colombia: Ley 1581 de 2012 (dato sensible),
Resolución 1995 de 1999 y Ley 2015 de 2020 (historia clínica).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# Red de seguridad para identificadores que no vienen en el registro.
# Cada patrón es deliberadamente amplio: es mejor seudonimizar de más.
PATRONES: dict[str, re.Pattern[str]] = {
    "DOC": re.compile(r"\b\d{1,3}(?:[.\s]\d{3}){2,3}\b"),          # 1.234.567.890
    "DOC_PLANO": re.compile(r"\b\d{8,10}\b"),                       # 1234567890
    "TEL": re.compile(r"(?:\+?57[\s-]?)?\b3\d{2}[\s-]?\d{3}[\s-]?\d{4}\b"),
    "EMAIL": re.compile(r"\b[\w.%+-]+@[\w.-]+\.[A-Za-z]{2,}\b"),
    "HIST": re.compile(r"\bHC[\s-]?\d{4,}\b", re.IGNORECASE),
}

# Orden de aplicación. Los patrones más específicos van primero.
ORDEN = ["EMAIL", "HIST", "TEL", "DOC", "DOC_PLANO"]


class ErrorSeudonimizacion(RuntimeError):
    """Un fallo de seudonimización debe verse, no silenciarse."""


@dataclass
class Boveda:
    """Guarda la correspondencia entre identificador y seudónimo.

    Vive solo en memoria y solo durante la consulta. No se registra en
    el log de auditoría ni se envía al LLM.
    """

    _a_seudonimo: dict[str, str] = field(default_factory=dict)
    _a_original: dict[str, str] = field(default_factory=dict)
    _contador: dict[str, int] = field(default_factory=dict)

    def seudonimo(self, valor: str, etiqueta: str) -> str:
        if valor in self._a_seudonimo:
            return self._a_seudonimo[valor]
        self._contador[etiqueta] = self._contador.get(etiqueta, 0) + 1
        nuevo = f"[{etiqueta}_{self._contador[etiqueta]:02d}]"
        self._a_seudonimo[valor] = nuevo
        self._a_original[nuevo] = valor
        return nuevo

    def original(self, seudonimo: str) -> str | None:
        return self._a_original.get(seudonimo)

    def __len__(self) -> int:
        return len(self._a_seudonimo)


def seudonimizar(
    texto: str,
    identidades: dict[str, str] | None = None,
    boveda: Boveda | None = None,
) -> tuple[str, Boveda]:
    """Quita identificadores del texto.

    `identidades` son los valores que la historia clínica ya conoce
    (nombre, documento, teléfono). La sustitución exacta de un valor
    conocido es fiable; el reconocimiento de entidades por patrón no.
    Por eso se usan las dos vías, en ese orden.
    """
    if not isinstance(texto, str):
        raise ErrorSeudonimizacion(f"Se esperaba texto, llegó {type(texto)!r}")
    boveda = boveda if boveda is not None else Boveda()
    salida = texto

    # 1. Valores conocidos. Primero los más largos, para no partir un nombre.
    for etiqueta, valor in sorted(
        (identidades or {}).items(), key=lambda kv: len(kv[1]), reverse=True
    ):
        if not valor or not valor.strip():
            continue
        seudo = boveda.seudonimo(valor, etiqueta.upper())
        salida = re.sub(re.escape(valor), seudo, salida, flags=re.IGNORECASE)

    # 2. Red de seguridad por patrón.
    for etiqueta in ORDEN:
        patron = PATRONES[etiqueta]

        def _reemplazo(m: re.Match[str], _e: str = etiqueta) -> str:
            return boveda.seudonimo(m.group(0), _e)

        salida = patron.sub(_reemplazo, salida)

    return salida, boveda


def reidentificar(texto: str, boveda: Boveda) -> str:
    """Devuelve los identificadores al texto, para mostrarlo al profesional."""
    salida = texto
    for seudo in sorted(boveda._a_original, key=len, reverse=True):
        salida = salida.replace(seudo, boveda._a_original[seudo])
    return salida


def contiene_identificador(texto: str) -> list[str]:
    """Revisa si quedó algún identificador. Úsalo como aserción, no como filtro."""
    hallazgos = []
    for etiqueta in ORDEN:
        for m in PATRONES[etiqueta].finditer(texto):
            hallazgos.append(f"{etiqueta}:{m.group(0)}")
    return hallazgos
