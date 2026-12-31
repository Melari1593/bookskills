"""Registro de auditoría encadenado por hash.

Toda solicitud pasa por el orquestador y el orquestador guarda la
auditoría (La empresa agéntica, secc. 7.7). El encadenamiento permite
detectar si alguien alteró o borró una entrada.

El registro NUNCA guarda identificadores del paciente ni claves de API.
Guarda seudónimos, decisiones, fuentes y versiones.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

GENESIS = "0" * 64


def _hash(previo: str, cuerpo: str) -> str:
    return hashlib.sha256(f"{previo}{cuerpo}".encode("utf-8")).hexdigest()


@dataclass
class Registro:
    """Append-only. Cada entrada incluye el hash de la anterior."""

    ruta: Path | None = None
    _entradas: list[dict[str, Any]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.ruta and self.ruta.exists():
            with self.ruta.open(encoding="utf-8") as f:
                self._entradas = [json.loads(l) for l in f if l.strip()]

    @property
    def ultimo_hash(self) -> str:
        return self._entradas[-1]["hash"] if self._entradas else GENESIS

    def anotar(self, evento: str, **datos: Any) -> dict[str, Any]:
        cuerpo = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "evento": evento,
            "datos": datos,
            "previo": self.ultimo_hash,
        }
        serie = json.dumps(cuerpo, ensure_ascii=False, sort_keys=True)
        entrada = {**cuerpo, "hash": _hash(cuerpo["previo"], serie)}
        self._entradas.append(entrada)
        if self.ruta:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            with self.ruta.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entrada, ensure_ascii=False) + "\n")
        return entrada

    def verificar(self) -> tuple[bool, str]:
        """Recalcula la cadena. Devuelve (íntegra, motivo)."""
        previo = GENESIS
        for i, e in enumerate(self._entradas):
            if e.get("previo") != previo:
                return False, f"Entrada {i}: el hash previo no coincide"
            cuerpo = {k: e[k] for k in ("ts", "evento", "datos", "previo")}
            serie = json.dumps(cuerpo, ensure_ascii=False, sort_keys=True)
            esperado = _hash(previo, serie)
            if e.get("hash") != esperado:
                return False, f"Entrada {i}: el contenido fue alterado"
            previo = e["hash"]
        return True, f"Cadena íntegra, {len(self._entradas)} entradas"

    def __iter__(self) -> Iterator[dict[str, Any]]:
        return iter(self._entradas)

    def __len__(self) -> int:
        return len(self._entradas)
