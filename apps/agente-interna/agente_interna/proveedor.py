"""Proveedor de modelo. Pasarela neutral entre los agentes y el modelo.

Un solo punto para cambiar de proveedor o tener respaldo
(La empresa agéntica, secc. 8.2). Los agentes no conocen al proveedor.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class Uso:
    """Coste por llamada, para instrumentar y poner topes."""

    tokens_entrada: int = 0
    tokens_salida: int = 0
    llamadas: int = 0

    def sumar(self, otro: "Uso") -> None:
        self.tokens_entrada += otro.tokens_entrada
        self.tokens_salida += otro.tokens_salida
        self.llamadas += otro.llamadas


class TopeExcedido(RuntimeError):
    """Se alcanzó el tope de llamadas o de tokens de la consulta."""


class ProveedorLLM(Protocol):
    nombre: str

    def completar(
        self, sistema: str, mensaje: str, temperatura: float = 0.0
    ) -> str: ...

    @property
    def uso(self) -> Uso: ...


@dataclass
class Pasarela:
    """Envuelve a un proveedor y aplica topes."""

    proveedor: ProveedorLLM
    max_llamadas: int = 20
    max_tokens_salida: int = 40_000
    _uso: Uso = field(default_factory=Uso)

    @property
    def nombre(self) -> str:
        return self.proveedor.nombre

    @property
    def uso(self) -> Uso:
        return self._uso

    def completar(
        self, sistema: str, mensaje: str, temperatura: float = 0.0
    ) -> str:
        if self._uso.llamadas >= self.max_llamadas:
            raise TopeExcedido(
                f"Tope de {self.max_llamadas} llamadas por consulta"
            )
        if self._uso.tokens_salida >= self.max_tokens_salida:
            raise TopeExcedido(
                f"Tope de {self.max_tokens_salida} tokens de salida"
            )
        antes = Uso(**vars(self.proveedor.uso)) if self.proveedor.uso else Uso()
        salida = self.proveedor.completar(sistema, mensaje, temperatura)
        ahora = self.proveedor.uso
        self._uso.sumar(
            Uso(
                tokens_entrada=ahora.tokens_entrada - antes.tokens_entrada,
                tokens_salida=ahora.tokens_salida - antes.tokens_salida,
                llamadas=ahora.llamadas - antes.llamadas,
            )
        )
        return salida


@dataclass
class ProveedorSimulado:
    """Proveedor determinista para pruebas y para la demostración.

    El guion se indexa por agente ("A1" a "A4"), que se reconoce en el
    prompt de sistema. Indexar por subcadena del mensaje no sirve: el
    caso que recibe A3 contiene el texto de la nota original, así que
    una clave del guion de A1 casaría también con A3.

    Permite ejecutar el sistema completo sin clave de API y hace las
    pruebas reproducibles.
    """

    nombre: str = "simulado"
    #: {"A1": "...", "A3": "..."} — respuesta fija por agente.
    guion: dict[str, str] = field(default_factory=dict)
    #: Respuesta por agente que cambia en cada llamada, para medir
    #: concordancia con muestras distintas.
    guion_variable: dict[str, list[str]] = field(default_factory=dict)
    respuesta_por_defecto: str = "Sin datos suficientes para responder."
    _uso: Uso = field(default_factory=Uso)
    _turno: dict[str, int] = field(default_factory=dict)
    registro: list[tuple[str, str]] = field(default_factory=list)

    @property
    def uso(self) -> Uso:
        return self._uso

    @staticmethod
    def _agente(sistema: str) -> str:
        m = re.match(r"\s*Eres (A\d)\b", sistema)
        return m.group(1) if m else "?"

    def completar(
        self, sistema: str, mensaje: str, temperatura: float = 0.0
    ) -> str:
        agente = self._agente(sistema)
        self._uso.llamadas += 1
        self._uso.tokens_entrada += len(sistema.split()) + len(mensaje.split())
        self.registro.append((agente, mensaje))

        if agente in self.guion_variable:
            turnos = self.guion_variable[agente]
            i = self._turno.get(agente, 0)
            self._turno[agente] = i + 1
            respuesta = turnos[i % len(turnos)]
        else:
            respuesta = self.guion.get(agente, self.respuesta_por_defecto)
        self._uso.tokens_salida += len(respuesta.split())
        return respuesta


@dataclass
class ProveedorAnthropic:
    """Adaptador real. La clave se lee de la variable de entorno.

    No guarda la clave en disco ni la registra en el log de auditoría.
    """

    modelo: str = "claude-sonnet-4-5"
    nombre: str = "anthropic"
    _uso: Uso = field(default_factory=Uso)
    _cliente: object | None = None

    @property
    def uso(self) -> Uso:
        return self._uso

    def _obtener_cliente(self):
        if self._cliente is None:
            if not os.environ.get("ANTHROPIC_API_KEY"):
                raise RuntimeError(
                    "Falta ANTHROPIC_API_KEY. Defínela como variable de "
                    "entorno; no la escribas en un archivo del repositorio."
                )
            try:
                import anthropic  # type: ignore[import-not-found]
            except ImportError as exc:  # pragma: no cover
                raise RuntimeError(
                    "Falta el paquete anthropic. Instálalo con "
                    "pip install anthropic"
                ) from exc
            self._cliente = anthropic.Anthropic()
        return self._cliente

    def completar(
        self, sistema: str, mensaje: str, temperatura: float = 0.0
    ) -> str:  # pragma: no cover - requiere red
        cliente = self._obtener_cliente()
        respuesta = cliente.messages.create(  # type: ignore[attr-defined]
            model=self.modelo,
            max_tokens=2048,
            temperature=temperatura,
            system=sistema,
            messages=[{"role": "user", "content": mensaje}],
        )
        self._uso.llamadas += 1
        self._uso.tokens_entrada += respuesta.usage.input_tokens
        self._uso.tokens_salida += respuesta.usage.output_tokens
        return "".join(
            bloque.text for bloque in respuesta.content
            if getattr(bloque, "type", None) == "text"
        )
