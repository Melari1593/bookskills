"""Orquestador: plano de control, auditoría y control humano.

Enruta tareas, guarda cada paso y detiene el flujo cuando el Guardián
bloquea. No redacta ni razona: si lo hiciera sería un cuello de botella
(La empresa agéntica, secc. 6.5).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from . import concordancia, guardian
from .agentes import A1Estructuracion, A2Evidencia, A3Diferencial, A4Documentacion
from .auditoria import Registro
from .evidencia import Evidencia
from .privacidad import Boveda, contiene_identificador, reidentificar, seudonimizar
from .proveedor import Pasarela, ProveedorLLM, TopeExcedido


class Control(str, Enum):
    """Quién decide cada paso."""

    SOBRE_EL_CICLO = "sobre_el_ciclo"   # el sistema actúa; la profesional revisa
    EN_EL_CICLO = "en_el_ciclo"         # la profesional aprueba antes de seguir
    SOLO_HUMANO = "solo_humano"         # el sistema no actúa


CONTROL_POR_PASO: dict[str, Control] = {
    "estructuracion": Control.SOBRE_EL_CICLO,
    "evidencia": Control.SOBRE_EL_CICLO,
    "calculos": Control.SOBRE_EL_CICLO,
    "diferencial": Control.EN_EL_CICLO,
    "documentacion": Control.EN_EL_CICLO,
    "diagnostico_final": Control.SOLO_HUMANO,
    "prescripcion": Control.SOLO_HUMANO,
    "orden_examenes": Control.SOLO_HUMANO,
}


@dataclass
class Resultado:
    estado: str                                  # completo | bloqueado | error
    pasos: dict[str, Any] = field(default_factory=dict)
    alertas: list[guardian.Alerta] = field(default_factory=list)
    pendiente_de_aprobacion: list[str] = field(default_factory=list)
    incidencias: list[str] = field(default_factory=list)

    @property
    def bloqueado(self) -> bool:
        return self.estado == "bloqueado"


@dataclass
class Orquestador:
    proveedor: ProveedorLLM
    evidencia: Evidencia
    registro: Registro = field(default_factory=Registro)
    max_llamadas: int = 20
    muestras_diferencial: int = 3

    def __post_init__(self) -> None:
        self.pasarela = Pasarela(self.proveedor, max_llamadas=self.max_llamadas)
        self.a1 = A1Estructuracion(self.pasarela)
        self.a2 = A2Evidencia(self.pasarela, self.evidencia)
        self.a3 = A3Diferencial(self.pasarela)
        self.a4 = A4Documentacion(self.pasarela)

    # -- paso 0: privacidad -------------------------------------------
    def _preparar(self, nota: str, identidades: dict[str, str]) -> tuple[str, Boveda]:
        texto, boveda = seudonimizar(nota, identidades)
        residuo = contiene_identificador(texto)
        if residuo:
            # Fallar es correcto: es peor enviar un identificador al modelo.
            raise RuntimeError(
                f"Quedaron identificadores tras seudonimizar: {residuo}"
            )
        self.registro.anotar(
            "seudonimizacion", valores_sustituidos=len(boveda), residuo=0
        )
        return texto, boveda

    # -- flujo principal ----------------------------------------------
    def atender(
        self,
        nota: str,
        identidades: dict[str, str],
        signos: dict[str, Any] | None = None,
        pregunta_evidencia: str | None = None,
    ) -> Resultado:
        resultado = Resultado(estado="completo")
        self.registro.anotar(
            "inicio_consulta", proveedor=self.pasarela.nombre,
            muestras=self.muestras_diferencial,
        )

        try:
            texto, boveda = self._preparar(nota, identidades)
        except RuntimeError as exc:
            self.registro.anotar("error_privacidad", detalle=str(exc))
            return Resultado(estado="error", incidencias=[str(exc)])

        # Banderas rojas antes que nada. No dependen del LLM.
        if signos:
            rojas = guardian.banderas_rojas(signos)
            resultado.alertas += rojas
            self.registro.anotar(
                "banderas_rojas", alertas=[a.como_dict() for a in rojas]
            )
            if guardian.bloquea(rojas):
                resultado.estado = "bloqueado"
                self.registro.anotar("bloqueo", motivo="bandera_roja")
                return resultado

        try:
            # A1
            estructura = self.a1.ejecutar(texto)
            resultado.pasos["estructuracion"] = estructura
            self.registro.anotar(
                "a1_estructuracion",
                problemas=estructura.get("problemas", []),
                faltantes=estructura.get("datos_faltantes", []),
            )

            # A2
            if pregunta_evidencia:
                respuesta, pasajes = self.a2.ejecutar(pregunta_evidencia)
                alertas_cita = guardian.verificar_citas(
                    respuesta, self.evidencia.citas_disponibles(pasajes)
                )
                resultado.alertas += alertas_cita
                resultado.pasos["evidencia"] = {
                    "respuesta": respuesta,
                    "fuentes": [p.cita for p in pasajes],
                }
                self.registro.anotar(
                    "a2_evidencia",
                    fuentes=[p.cita for p in pasajes],
                    alertas=[a.como_dict() for a in alertas_cita],
                )
                if guardian.bloquea(alertas_cita):
                    resultado.estado = "bloqueado"
                    self.registro.anotar("bloqueo", motivo="cita_inexistente")
                    return resultado

            # A3 con medida de incertidumbre
            caso = {**estructura, "signos": signos or {}}
            conc = concordancia.medir(
                lambda: self.a3.una_muestra(caso), n=self.muestras_diferencial
            )
            resultado.pasos["diferencial"] = {
                "principal": conc.principal,
                "acuerdos": f"{conc.acuerdos}/{conc.total}",
                "etiqueta": conc.etiqueta,
                "muestras": list(conc.muestras),
            }
            self.registro.anotar(
                "a3_diferencial",
                principal=conc.principal,
                acuerdos=conc.acuerdos,
                total=conc.total,
                suficiente=conc.suficiente,
            )
            if not conc.suficiente:
                resultado.alertas.append(
                    guardian.Alerta(
                        guardian.Gravedad.MAYOR,
                        "baja_concordancia",
                        f"Las {conc.total} muestras no coinciden "
                        f"({conc.acuerdos}/{conc.total}).",
                        "Revisar el caso antes de usar el diferencial.",
                        bloquea=False,
                    )
                )

            # A4
            nota_final = self.a4.ejecutar(caso)
            alertas_tono = guardian.verificar_tono(nota_final)
            resultado.alertas += alertas_tono
            resultado.pasos["documentacion"] = reidentificar(nota_final, boveda)
            self.registro.anotar(
                "a4_documentacion", alertas=[a.como_dict() for a in alertas_tono]
            )

        except TopeExcedido as exc:
            resultado.estado = "error"
            resultado.incidencias.append(str(exc))
            self.registro.anotar("tope_excedido", detalle=str(exc))
            return resultado
        except Exception as exc:
            resultado.estado = "error"
            resultado.incidencias.append(f"{type(exc).__name__}: {exc}")
            self.registro.anotar("error", tipo=type(exc).__name__, detalle=str(exc))
            return resultado

        resultado.incidencias += self.evidencia.incidencias
        resultado.pendiente_de_aprobacion = [
            paso for paso, control in CONTROL_POR_PASO.items()
            if control is Control.EN_EL_CICLO and paso in resultado.pasos
        ]
        resultado.alertas.sort(key=lambda a: a.gravedad)
        self.registro.anotar(
            "fin_consulta",
            estado=resultado.estado,
            llamadas=self.pasarela.uso.llamadas,
            tokens_salida=self.pasarela.uso.tokens_salida,
            alertas=len(resultado.alertas),
        )
        return resultado
