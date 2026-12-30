#!/usr/bin/env python3
"""Cálculos de prescripción de ejercicio en adultos. Sin dependencias.

Subcomandos: zonas, semana, fuerza, tamizaje, prueba.
Fuentes: Tanaka 2001 (FC máx); clasificación ACSM (% reserva); ACSM 2015 (tamizaje).
"""
import argparse
import math
import sys

ZONAS = [("Ligera", 30, 39, "9-11", "habla y canta"),
         ("Moderada", 40, 59, "12-13", "habla, no canta"),
         ("Vigorosa", 60, 89, "14-17", "solo unas palabras")]


def fc_max(edad):
    if not 18 <= edad <= 100:
        raise ValueError("La fórmula de Tanaka es para adultos: edad entre 18 y 100.")
    return 208 - 0.7 * edad


def zonas(edad, reposo):
    maxima = fc_max(edad)
    if not 35 <= reposo <= 110:
        raise ValueError("FC de reposo fuera de 35-110 lpm. Verifica la medida y valora la causa.")
    reserva = maxima - reposo
    return maxima, [(n, round(reposo + a / 100 * reserva), round(reposo + b / 100 * reserva), borg, habla)
                    for n, a, b, borg, habla in ZONAS]


def semana(moderado, vigoroso):
    if min(moderado, vigoroso) < 0 or moderado + vigoroso > 10080:
        raise ValueError("Minutos por semana no válidos.")
    eq = moderado + 2 * vigoroso
    estado = ("por debajo de la meta" if eq < 150 else
              "en la meta (150-300)" if eq <= 300 else "por encima de 300")
    return eq, estado, max(0, 150 - eq)


def rm1(peso, reps):
    """Epley. Poco fiable con más de 10 repeticiones."""
    if peso <= 0 or not 1 <= reps <= 10:
        raise ValueError("Usa peso > 0 y entre 1 y 10 repeticiones.")
    return peso if reps == 1 else peso * (1 + reps / 30)


def tamizaje(activo, enfermedad, sintomas, intensidad):
    if sintomas:
        return ("SUSPENDER" if activo else "NO INICIAR") + ": valoración médica antes de cualquier intensidad."
    if enfermedad and not activo:
        return "VALORACIÓN MÉDICA PREVIA. Después, iniciar ligero a moderado."
    if enfermedad and intensidad == "vigorosa":
        return "VALORACIÓN MÉDICA antes de intensidad vigorosa. Puede continuar moderado."
    if activo:
        return "PUEDE CONTINUAR. Progresar de forma gradual."
    if intensidad == "vigorosa":
        return "PUEDE INICIAR ligero a moderado. Llegar a vigoroso de forma gradual."
    return "PUEDE INICIAR ligero a moderado sin autorización médica."


def prueba():
    assert math.isclose(fc_max(40), 180)
    maxima, z = zonas(40, 60)
    assert z[1][1:3] == (108, 131) and z[2][1:3] == (132, 167)
    assert semana(90, 20) == (130, "por debajo de la meta", 20)
    assert semana(0, 75)[0] == 150 and semana(200, 60)[1] == "por encima de 300"
    assert math.isclose(rm1(60, 10), 80) and rm1(50, 1) == 50
    assert tamizaje(False, False, False, "moderada").startswith("PUEDE INICIAR")
    assert tamizaje(False, True, False, "moderada").startswith("VALORACIÓN")
    assert tamizaje(True, True, False, "moderada").startswith("PUEDE CONTINUAR")
    assert tamizaje(True, True, False, "vigorosa").startswith("VALORACIÓN")
    assert tamizaje(True, False, True, "ligera").startswith("SUSPENDER")
    assert tamizaje(False, False, True, "ligera").startswith("NO INICIAR")
    for f, args in ((fc_max, (12,)), (zonas, (40, 20)), (rm1, (40, 15)), (semana, (-5, 0))):
        try:
            f(*args)
        except ValueError:
            continue
        raise AssertionError(f"{f.__name__}{args} debía fallar")
    print("Pruebas correctas.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    z = s.add_parser("zonas")
    z.add_argument("--edad", type=int, required=True)
    z.add_argument("--fc-reposo", type=int, required=True)
    for bandera in ("betabloqueador", "embarazo", "neuropatia-autonomica", "arritmia-o-marcapasos"):
        z.add_argument("--" + bandera, action="store_true")
    w = s.add_parser("semana")
    w.add_argument("--moderado", type=float, default=0)
    w.add_argument("--vigoroso", type=float, default=0)
    f = s.add_parser("fuerza")
    f.add_argument("--peso", type=float, required=True, help="kg levantados")
    f.add_argument("--reps", type=int, required=True, help="repeticiones máximas logradas (1-10)")
    t = s.add_parser("tamizaje")
    for campo in ("activo", "enfermedad", "sintomas"):
        t.add_argument("--" + campo, choices=["si", "no"], required=True)
    t.add_argument("--intensidad", choices=["ligera", "moderada", "vigorosa"], default="moderada")
    s.add_parser("prueba")
    a = p.parse_args()
    try:
        if a.cmd == "prueba":
            prueba()
        elif a.cmd == "zonas":
            motivos = [m for m, si in (("betabloqueador", a.betabloqueador), ("embarazo", a.embarazo),
                                       ("neuropatía autonómica", a.neuropatia_autonomica),
                                       ("arritmia o marcapasos", a.arritmia_o_marcapasos)) if si]
            if motivos:
                print("Sin zonas de FC: " + ", ".join(motivos) + ". Usa Borg 6-20 y prueba del habla:")
                for n, _, _, borg, habla in ZONAS:
                    print(f"  {n}: Borg {borg}; {habla}")
                return
            maxima, filas = zonas(a.edad, a.fc_reposo)
            print(f"FC máx estimada: {maxima:.0f} lpm (Tanaka; confirmar con percepción del esfuerzo)")
            for n, lo, hi, borg, habla in filas:
                print(f"  {n}: {lo}-{hi} lpm; Borg {borg}; {habla}")
        elif a.cmd == "semana":
            eq, estado, falta = semana(a.moderado, a.vigoroso)
            print(f"Equivalente moderado: {eq:.0f} min/semana, {estado}. Faltan {falta:.0f} min para 150.")
        elif a.cmd == "fuerza":
            r = rm1(a.peso, a.reps)
            print(f"1RM estimada (Epley): {r:.0f} kg. Aproximación, no una prueba.")
            for lo, hi, uso in ((40, 60, "inicio"), (50, 69, "moderada"), (70, 85, "alta"), (30, 70, "potencia")):
                print(f"  {lo}-{hi} % ({uso}): {r*lo/100:.0f}-{r*hi/100:.0f} kg")
        else:
            print(tamizaje(a.activo == "si", a.enfermedad == "si", a.sintomas == "si", a.intensidad))
    except ValueError as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
