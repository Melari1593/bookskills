"""A1 a A4. Cada agente tiene un rol y un contexto acotado.

Varios agentes con rol claro, no uno que lo hace todo
(La empresa agéntica, secc. 1.2). El razonamiento y el texto no
estructurado van al LLM. Las reglas y los cálculos van al código.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from .evidencia import Evidencia, Pasaje
from .proveedor import Pasarela

LIMITE = (
    "No diagnosticas. No prescribes. No te diriges al paciente. "
    "Propones, y la profesional aprueba. Si no tienes datos, dilo."
)

SISTEMA_A1 = (
    "Eres A1. Conviertes una nota clínica libre en estructura. "
    "Devuelves SOLO un objeto JSON con las claves: motivo, subjetivo, "
    "objetivo, problemas (lista), medicamentos (lista), datos_faltantes "
    "(lista). No añades datos que no estén en la nota. " + LIMITE
)

SISTEMA_A2 = (
    "Eres A2. Respondes una pregunta clínica usando SOLO los pasajes "
    "entregados. Cada afirmación lleva su cita entre corchetes, copiada "
    "literalmente del pasaje. Si los pasajes no responden, escribes "
    "'Sin evidencia en las fuentes recuperadas'. No citas de memoria. "
    + LIMITE
)

SISTEMA_A3 = (
    "Eres A3. Propones un diagnóstico diferencial ordenado por "
    "probabilidad. Formato: una lista numerada; en cada línea el "
    "diagnóstico y, tras un guion, el dato que falta para confirmarlo o "
    "descartarlo. Máximo cinco. " + LIMITE
)

SISTEMA_A4 = (
    "Eres A4. Redactas en español claro, con frases cortas, una idea por "
    "frase y la condición antes de la acción. Sin tecnicismos si el "
    "destinatario es el paciente. " + LIMITE
)


class ErrorAgente(RuntimeError):
    """Fallo de un agente. Se propaga; no se silencia."""


@dataclass
class A1Estructuracion:
    pasarela: Pasarela

    def ejecutar(self, nota_seudonimizada: str) -> dict[str, Any]:
        salida = self.pasarela.completar(SISTEMA_A1, nota_seudonimizada)
        try:
            inicio, fin = salida.index("{"), salida.rindex("}") + 1
            datos = json.loads(salida[inicio:fin])
        except (ValueError, json.JSONDecodeError) as exc:
            raise ErrorAgente(
                f"A1 no devolvió JSON válido: {salida[:200]}"
            ) from exc
        for clave in ("motivo", "problemas", "medicamentos"):
            datos.setdefault(clave, [] if clave != "motivo" else "")
        return datos


@dataclass
class A2Evidencia:
    pasarela: Pasarela
    evidencia: Evidencia

    def ejecutar(self, pregunta: str, k: int = 5) -> tuple[str, list[Pasaje]]:
        pasajes = self.evidencia.buscar(pregunta, k)
        contexto = Evidencia.como_contexto(pasajes)
        mensaje = f"PREGUNTA\n{pregunta}\n\nPASAJES\n{contexto}"
        return self.pasarela.completar(SISTEMA_A2, mensaje), pasajes


@dataclass
class A3Diferencial:
    pasarela: Pasarela
    temperatura: float = 0.7

    def una_muestra(self, caso: dict[str, Any]) -> str:
        mensaje = json.dumps(caso, ensure_ascii=False, indent=2)
        return self.pasarela.completar(
            SISTEMA_A3, mensaje, temperatura=self.temperatura
        )


@dataclass
class A4Documentacion:
    pasarela: Pasarela

    def ejecutar(
        self, caso: dict[str, Any], destinatario: str = "historia"
    ) -> str:
        if destinatario not in ("historia", "paciente"):
            raise ErrorAgente("destinatario debe ser 'historia' o 'paciente'")
        mensaje = (
            f"DESTINATARIO: {destinatario}\n"
            f"CASO\n{json.dumps(caso, ensure_ascii=False, indent=2)}"
        )
        return self.pasarela.completar(SISTEMA_A4, mensaje)
