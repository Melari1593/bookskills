"""Cálculos clínicos deterministas. Sin LLM.

Una escala o una dosis deben dar el mismo resultado siempre. Por eso
viven en código y no en un agente (La empresa agéntica, secc. 1.3 y 9.1).

Cada función valida su entrada y lanza excepción si es inválida. Un
fallo del motor debe verse.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Sexo = Literal["F", "M"]


class ErrorCalculo(ValueError):
    """Entrada fuera de rango fisiológico o incompleta."""


def _positivo(nombre: str, valor: float, maximo: float) -> float:
    if valor is None or not isinstance(valor, (int, float)):
        raise ErrorCalculo(f"{nombre} es obligatorio y debe ser numérico")
    if valor <= 0 or valor > maximo:
        raise ErrorCalculo(f"{nombre} fuera de rango: {valor}")
    return float(valor)


def _sexo(valor: str) -> Sexo:
    if valor not in ("F", "M"):
        raise ErrorCalculo("sexo debe ser 'F' o 'M'")
    return valor  # type: ignore[return-value]


def crcl_cockcroft_gault(
    edad_anios: float, peso_kg: float, creatinina_mg_dl: float, sexo: Sexo
) -> float:
    """Depuración de creatinina en mL/min (Cockcroft-Gault, 1976).

    Es la medida que piden muchas fichas técnicas para dosificar.
    No es intercambiable con la TFGe indexada.
    """
    edad = _positivo("edad_anios", edad_anios, 120)
    peso = _positivo("peso_kg", peso_kg, 400)
    cr = _positivo("creatinina_mg_dl", creatinina_mg_dl, 30)
    s = _sexo(sexo)
    crcl = ((140 - edad) * peso) / (72 * cr)
    if s == "F":
        crcl *= 0.85
    return round(crcl, 1)


def tfge_ckd_epi_2021(
    edad_anios: float, creatinina_mg_dl: float, sexo: Sexo
) -> float:
    """TFGe en mL/min/1,73 m² (CKD-EPI 2021, sin coeficiente de raza).

    Sirve para clasificar enfermedad renal crónica. Para dosificar,
    revisa qué medida pide la ficha técnica del fármaco.
    """
    edad = _positivo("edad_anios", edad_anios, 120)
    cr = _positivo("creatinina_mg_dl", creatinina_mg_dl, 30)
    s = _sexo(sexo)
    kappa = 0.7 if s == "F" else 0.9
    alfa = -0.241 if s == "F" else -0.302
    tfge = (
        142
        * min(cr / kappa, 1.0) ** alfa
        * max(cr / kappa, 1.0) ** -1.200
        * 0.9938**edad
    )
    if s == "F":
        tfge *= 1.012
    return round(tfge, 1)


def superficie_corporal_dubois(peso_kg: float, talla_cm: float) -> float:
    """Superficie corporal en m² (Du Bois y Du Bois, 1916)."""
    peso = _positivo("peso_kg", peso_kg, 400)
    talla = _positivo("talla_cm", talla_cm, 260)
    return round(0.007184 * (peso**0.425) * (talla**0.725), 3)


def tfge_a_absoluto(tfge_indexada: float, superficie_m2: float) -> float:
    """Convierte mL/min/1,73 m² a mL/min.

    Necesario cuando el laboratorio solo informa la TFGe indexada y la
    ficha pide función renal absoluta. La conversión no vuelve la TFGe
    equivalente a la CrCl: son ecuaciones distintas.
    """
    tfge = _positivo("tfge_indexada", tfge_indexada, 250)
    sc = _positivo("superficie_m2", superficie_m2, 4)
    return round(tfge * sc / 1.73, 1)


@dataclass(frozen=True)
class ResultadoEscala:
    total: int
    riesgo: str
    componentes: dict[str, int]
    conducta: str


def qsofa(
    frecuencia_respiratoria: int, pas_mmhg: int, estado_mental_alterado: bool
) -> ResultadoEscala:
    """qSOFA (Sepsis-3, Singer et al., JAMA 2016)."""
    fr = int(_positivo("frecuencia_respiratoria", frecuencia_respiratoria, 90))
    pas = int(_positivo("pas_mmhg", pas_mmhg, 300))
    comp = {
        "fr>=22": 1 if fr >= 22 else 0,
        "pas<=100": 1 if pas <= 100 else 0,
        "estado_mental": 1 if estado_mental_alterado else 0,
    }
    total = sum(comp.values())
    if total >= 2:
        riesgo, conducta = "alto", "Sospecha de sepsis. Valoración urgente."
    else:
        riesgo, conducta = "bajo", "qSOFA no descarta sepsis. Reevaluar."
    return ResultadoEscala(total, riesgo, comp, conducta)


_CONCIENCIA = ("alerta", "voz", "dolor", "no_responde")


def news2(
    frecuencia_respiratoria: int,
    saturacion_o2: int,
    oxigeno_suplementario: bool,
    temperatura_c: float,
    pas_mmhg: int,
    frecuencia_cardiaca: int,
    conciencia: str,
) -> ResultadoEscala:
    """NEWS2 (Royal College of Physicians, 2017), escala 1 de SpO2.

    No usa la escala 2 (insuficiencia respiratoria hipercápnica). Si el
    paciente tiene meta de SpO2 de 88 a 92 %, esta función no aplica.
    """
    fr = int(_positivo("frecuencia_respiratoria", frecuencia_respiratoria, 90))
    spo2 = int(_positivo("saturacion_o2", saturacion_o2, 100))
    temp = _positivo("temperatura_c", temperatura_c, 45)
    pas = int(_positivo("pas_mmhg", pas_mmhg, 300))
    fc = int(_positivo("frecuencia_cardiaca", frecuencia_cardiaca, 300))
    if conciencia not in _CONCIENCIA:
        raise ErrorCalculo(f"conciencia debe ser uno de {_CONCIENCIA}")

    def tramo(valor: float, cortes: list[tuple[float, float, int]]) -> int:
        for bajo, alto, puntos in cortes:
            if bajo <= valor <= alto:
                return puntos
        raise ErrorCalculo(f"valor sin tramo definido: {valor}")

    comp = {
        "fr": tramo(fr, [(0, 8, 3), (9, 11, 1), (12, 20, 0), (21, 24, 2), (25, 90, 3)]),
        "spo2": tramo(
            spo2, [(0, 91, 3), (92, 93, 2), (94, 95, 1), (96, 100, 0)]
        ),
        "o2": 2 if oxigeno_suplementario else 0,
        "temp": tramo(
            temp,
            [(0, 35.0, 3), (35.01, 36.0, 1), (36.01, 38.0, 0),
             (38.01, 39.0, 1), (39.01, 45, 2)],
        ),
        "pas": tramo(
            pas, [(0, 90, 3), (91, 100, 2), (101, 110, 1), (111, 219, 0), (220, 300, 3)]
        ),
        "fc": tramo(
            fc,
            [(0, 40, 3), (41, 50, 1), (51, 90, 0), (91, 110, 1),
             (111, 130, 2), (131, 300, 3)],
        ),
        "conciencia": 0 if conciencia == "alerta" else 3,
    }
    total = sum(comp.values())
    hay_parametro_en_3 = any(v == 3 for k, v in comp.items() if k != "o2")
    if total >= 7:
        riesgo = "alto"
        conducta = "Valoración urgente por equipo con competencia en cuidado crítico."
    elif total >= 5 or hay_parametro_en_3:
        riesgo = "medio"
        conducta = "Valoración médica urgente. Monitoreo al menos cada hora."
    elif total >= 1:
        riesgo = "bajo-medio"
        conducta = "Monitoreo cada 4 a 6 horas."
    else:
        riesgo = "bajo"
        conducta = "Monitoreo según rutina del servicio."
    return ResultadoEscala(total, riesgo, comp, conducta)


def cha2ds2_va(
    insuficiencia_cardiaca: bool,
    hipertension: bool,
    edad_anios: float,
    diabetes: bool,
    acv_previo: bool,
    enfermedad_vascular: bool,
) -> ResultadoEscala:
    """CHA2DS2-VA (ESC fibrilación auricular 2024).

    No incluye el criterio de sexo, a diferencia de CHA2DS2-VASc.
    """
    edad = _positivo("edad_anios", edad_anios, 120)
    comp = {
        "IC": 1 if insuficiencia_cardiaca else 0,
        "HTA": 1 if hipertension else 0,
        "edad>=75": 2 if edad >= 75 else 0,
        "DM": 1 if diabetes else 0,
        "ACV/AIT": 2 if acv_previo else 0,
        "vascular": 1 if enfermedad_vascular else 0,
        "edad_65_74": 1 if 65 <= edad < 75 else 0,
    }
    total = sum(comp.values())
    riesgo = "alto" if total >= 2 else ("intermedio" if total == 1 else "bajo")
    conducta = (
        "La escala estima riesgo. La decisión de anticoagular es del profesional."
    )
    return ResultadoEscala(total, riesgo, comp, conducta)
