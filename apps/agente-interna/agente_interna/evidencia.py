"""A2: evidencia. Biblioteca local primero, PubMed después.

La biblioteca local se consulta con la skill `rag-biblioteca-medica`
(índice FTS5 con BM25). Este módulo define la interfaz y un adaptador
que invoca su script. Si el índice no existe, lo dice; no inventa.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class Pasaje:
    fuente: str          # "Kelley 12.ª ed. (2025)"
    ubicacion: str       # "cap. 72, p. 1183"
    texto: str
    puntaje: float = 0.0

    @property
    def cita(self) -> str:
        return f"[{self.fuente}|{self.ubicacion}]"


class FuenteEvidencia(Protocol):
    nombre: str

    def buscar(self, consulta: str, k: int = 5) -> list[Pasaje]: ...


@dataclass
class BibliotecaLocal:
    """Adaptador del índice FTS5 de la skill rag-biblioteca-medica."""

    ruta_script: Path
    ruta_indice: Path
    nombre: str = "biblioteca-local"

    def disponible(self) -> tuple[bool, str]:
        if not self.ruta_script.exists():
            return False, f"No existe el script de búsqueda: {self.ruta_script}"
        if not self.ruta_indice.exists():
            return False, (
                f"No existe el índice: {self.ruta_indice}. "
                "Constrúyelo con build_index.py antes de consultar."
            )
        return True, "disponible"

    def buscar(self, consulta: str, k: int = 5) -> list[Pasaje]:
        ok, motivo = self.disponible()
        if not ok:
            raise FileNotFoundError(motivo)
        proc = subprocess.run(  # noqa: S603 - ruta fija, sin shell
            ["python3", "-I", str(self.ruta_script), consulta,
             "--k", str(k), "--json", "--db", str(self.ruta_indice)],
            capture_output=True, text=True, timeout=60,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"La búsqueda falló ({proc.returncode}): {proc.stderr[:400]}"
            )
        datos = json.loads(proc.stdout or "[]")
        return [
            Pasaje(
                fuente=d.get("fuente", "desconocida"),
                ubicacion=d.get("ubicacion", "s. p."),
                texto=d.get("texto", ""),
                puntaje=float(d.get("puntaje", 0.0)),
            )
            for d in datos
        ]


@dataclass
class FuenteEnMemoria:
    """Fuente de pasajes fija. Para pruebas y para la demostración."""

    pasajes: list[Pasaje] = field(default_factory=list)
    nombre: str = "en-memoria"

    def buscar(self, consulta: str, k: int = 5) -> list[Pasaje]:
        terminos = {t for t in consulta.lower().split() if len(t) > 3}
        puntuados = []
        for p in self.pasajes:
            cuerpo = f"{p.texto} {p.fuente}".lower()
            aciertos = sum(1 for t in terminos if t in cuerpo)
            if aciertos:
                puntuados.append((aciertos, p))
        puntuados.sort(key=lambda par: par[0], reverse=True)
        return [p for _, p in puntuados[:k]]


@dataclass
class Evidencia:
    """Reúne las fuentes y devuelve pasajes con su cita.

    Si ninguna fuente responde, devuelve lista vacía. El Guardián
    bloquea cualquier afirmación que cite algo que no esté aquí.
    """

    fuentes: list[FuenteEvidencia] = field(default_factory=list)
    incidencias: list[str] = field(default_factory=list)

    def buscar(self, consulta: str, k: int = 5) -> list[Pasaje]:
        reunidos: list[Pasaje] = []
        for fuente in self.fuentes:
            try:
                reunidos.extend(fuente.buscar(consulta, k))
            except Exception as exc:  # la incidencia se reporta, no se traga
                self.incidencias.append(f"{fuente.nombre}: {exc}")
        reunidos.sort(key=lambda p: p.puntaje, reverse=True)
        return reunidos[:k]

    def citas_disponibles(self, pasajes: list[Pasaje]) -> list[str]:
        return [p.fuente for p in pasajes]

    @staticmethod
    def como_contexto(pasajes: list[Pasaje]) -> str:
        if not pasajes:
            return "SIN EVIDENCIA RECUPERADA."
        return "\n\n".join(
            f"{p.cita}\n{p.texto}" for p in pasajes
        )
