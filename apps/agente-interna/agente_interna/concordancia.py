"""Medida de incertidumbre por muestreo repetido.

El agente de diferencial genera varias muestras independientes. Si no
coinciden en el diagnóstico principal, la salida se marca y pasa al
profesional (La empresa agéntica, secc. 6.1, paso 4).
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from typing import Callable, Sequence


def normalizar(texto: str) -> str:
    """Quita tildes, signos y mayúsculas para comparar diagnósticos."""
    sin_tilde = "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )
    return re.sub(r"[^a-z0-9 ]", " ", sin_tilde.lower()).strip()


@dataclass(frozen=True)
class Concordancia:
    muestras: tuple[str, ...]
    principal: str | None
    acuerdos: int
    total: int
    suficiente: bool

    @property
    def proporcion(self) -> float:
        return self.acuerdos / self.total if self.total else 0.0

    @property
    def etiqueta(self) -> str:
        return (
            "concordancia suficiente"
            if self.suficiente
            else "baja concordancia: revisar"
        )


def medir(
    generar: Callable[[], str],
    n: int = 3,
    umbral: float = 0.6,
) -> Concordancia:
    """Ejecuta `generar` n veces y mide el acuerdo del primer diagnóstico.

    Con n=3 y umbral 0,6, se exige que al menos 2 de 3 coincidan. No se
    usa 0,67 porque 2/3 en coma flotante queda por debajo.
    """
    if n < 2:
        raise ValueError("Se necesitan al menos 2 muestras para medir acuerdo")
    muestras = tuple(generar() for _ in range(n))
    return evaluar(muestras, umbral)


def evaluar(muestras: Sequence[str], umbral: float = 0.6) -> Concordancia:
    primeras = [primer_diagnostico(m) for m in muestras]
    normalizadas = [normalizar(p) for p in primeras if p]
    if not normalizadas:
        return Concordancia(tuple(muestras), None, 0, len(muestras), False)
    conteo = Counter(normalizadas)
    clave, acuerdos = conteo.most_common(1)[0]
    principal = next(
        p for p in primeras if p and normalizar(p) == clave
    )
    suficiente = (acuerdos / len(muestras)) >= umbral
    return Concordancia(
        tuple(muestras), principal, acuerdos, len(muestras), suficiente
    )


def primer_diagnostico(texto: str) -> str | None:
    """Extrae el primer diagnóstico de una lista numerada o con viñetas."""
    for linea in texto.splitlines():
        limpia = linea.strip()
        if not limpia:
            continue
        m = re.match(r"^(?:\d+[.)]|[-*•])\s*(.+)$", limpia)
        if m:
            return m.group(1).split("(")[0].split(" - ")[0].strip(" .:")
    return None
