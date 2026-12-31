"""Agente de medicina interna para Espacio Clínico · Dra. Karla.

Copiloto de consulta. Organiza, busca evidencia y propone. No
diagnostica, no prescribe y no se dirige al paciente.

Diseño: La empresa agéntica (Hodjat y Blondeau, 2026).
Patrones de seguridad: skill `apoyo-decision-clinica`.
"""
from .auditoria import Registro
from .evidencia import Evidencia, FuenteEnMemoria, Pasaje
from .orquestador import CONTROL_POR_PASO, Control, Orquestador, Resultado
from .proveedor import Pasarela, ProveedorAnthropic, ProveedorSimulado

__version__ = "0.1.0"
__all__ = [
    "Registro", "Evidencia", "FuenteEnMemoria", "Pasaje",
    "Orquestador", "Resultado", "Control", "CONTROL_POR_PASO",
    "Pasarela", "ProveedorSimulado", "ProveedorAnthropic",
]
