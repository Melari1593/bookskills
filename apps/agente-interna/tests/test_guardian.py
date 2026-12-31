from __future__ import annotations

from datetime import date

from agente_interna.guardian import (
    Gravedad,
    banderas_rojas,
    bloquea,
    reglas_farmaco,
    revisar,
    verificar_citas,
    verificar_tono,
    verificar_vigencia,
)

SIGNOS_OK = {"fr": 16, "pas": 120, "estado_mental_alterado": False}


def test_qsofa_alto_bloquea() -> None:
    a = banderas_rojas({"fr": 24, "pas": 95, "estado_mental_alterado": False})
    assert bloquea(a)
    assert a[0].gravedad is Gravedad.CRITICA


def test_dolor_toracico_con_ecg_bloquea() -> None:
    a = banderas_rojas({**SIGNOS_OK, "dolor_toracico": True, "ecg_alterado": True})
    assert bloquea(a)


def test_dolor_toracico_sin_ecg_no_bloquea_por_esa_regla() -> None:
    a = banderas_rojas({**SIGNOS_OK, "dolor_toracico": True, "ecg_alterado": False})
    assert not bloquea(a)


def test_deficit_neurologico_bloquea() -> None:
    assert bloquea(banderas_rojas({**SIGNOS_OK, "deficit_neurologico_agudo": True}))


def test_hipoxemia_bloquea() -> None:
    assert bloquea(banderas_rojas({**SIGNOS_OK, "spo2": 86}))


def test_dato_faltante_avisa_y_no_se_asume_normal() -> None:
    a = banderas_rojas({"fr": 16})
    assert any(x.codigo == "datos_incompletos" for x in a)
    assert not bloquea(a)


def test_signos_normales_no_generan_bloqueo() -> None:
    assert not bloquea(banderas_rojas(SIGNOS_OK))


def test_contraindicado_en_gestacion_bloquea() -> None:
    a = reglas_farmaco("metotrexato", {"gestacion": True})
    assert bloquea(a)


def test_pregabalina_con_opioide_alerta_mayor_sin_bloquear() -> None:
    a = reglas_farmaco("pregabalina", {"medicamentos": ["tramadol"]})
    assert a and a[0].gravedad is Gravedad.MAYOR and not bloquea(a)


def test_cita_inexistente_bloquea() -> None:
    a = verificar_citas("Según [Harrison 22.ª ed.|p. 100] ocurre.", ["Kelley 12.ª ed."])
    assert bloquea(a)


def test_cita_existente_no_bloquea() -> None:
    a = verificar_citas("Según [Kelley 12.ª ed.|p. 100] ocurre.", ["Kelley 12.ª ed."])
    assert not bloquea(a)


def test_respuesta_larga_sin_citas_avisa() -> None:
    texto = " ".join(["palabra"] * 60)
    assert any(x.codigo == "sin_citas" for x in verificar_citas(texto, []))


def test_fuente_retirada_avisa() -> None:
    a = verificar_vigencia("Se puede usar avacopan.", None)
    assert any(x.codigo == "fuente_retirada" for x in a)


def test_fuente_antigua_avisa() -> None:
    a = verificar_vigencia("texto", 2018, hoy=date(2026, 12, 29))
    assert any(x.codigo == "fuente_antigua" for x in a)


def test_tono_prescriptivo_avisa() -> None:
    assert verificar_tono("Formule 300 mg al día.")


def test_tono_propositivo_pasa() -> None:
    assert verificar_tono("Se propone considerar 300 mg al día, sujeto a su criterio.") == []


def test_revisar_ordena_por_gravedad() -> None:
    a = revisar(
        "Formule avacopan según [Falsa|p. 1].",
        fuentes_disponibles=["Kelley 12.ª ed."],
        signos={"fr": 24, "pas": 95, "estado_mental_alterado": False},
    )
    assert a[0].gravedad is Gravedad.CRITICA
    assert [x.gravedad for x in a] == sorted(x.gravedad for x in a)
