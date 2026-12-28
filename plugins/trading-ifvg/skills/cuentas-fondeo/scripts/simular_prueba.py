#!/usr/bin/env python3
"""Probabilidad de aprobar una prueba de fondeo según acierto, RR, riesgo, objetivo y límite. Solo biblioteca estándar.

  simular_prueba.py --acierto 45 --rr 1.5 --objetivo 6                 una fase
  simular_prueba.py --acierto 45 --rr 1.5 --objetivo 8 5               dos fases: hay que aprobar las dos

Supuestos: operaciones independientes, riesgo fijo sobre el saldo inicial, máximo dos pérdidas por día y fin del día tras ganar. Cada fase empieza de cero.
--drawdown fijo: el límite se mide desde el saldo inicial. eod: sube con el mejor cierre diario hasta llegar al saldo inicial.
"""

import argparse, json, random


def simular(
    acierto,
    rr,
    riesgo,
    objetivo,
    limite,
    costo=0.0,
    drawdown="eod",
    limite_diario=1.0,
    max_dias=250,
    pruebas=20000,
    semilla=7,
):
    az = random.Random(semilla)
    ok = mal = 0
    dias_ok = []
    for _ in range(pruebas):
        saldo = 0.0
        piso = -limite
        for dia in range(1, max_dias + 1):
            hoy = 0.0
            for _k in range(2):  # segunda operación solo si la primera perdió
                gana = az.random() * 100 < acierto
                x = riesgo * ((rr if gana else -1) - costo)
                hoy += x
                saldo += x
                if (
                    saldo <= piso + 1e-9
                    or saldo >= objetivo - 1e-9
                    or gana
                    or hoy - riesgo * (1 + costo) < -limite_diario - 1e-9
                ):
                    break
            if saldo <= piso + 1e-9:
                mal += 1
                break
            if saldo >= objetivo - 1e-9:
                ok += 1
                dias_ok.append(dia)
                break
            if drawdown == "eod":
                piso = max(piso, min(0.0, saldo - limite))
    dias_ok.sort()
    esperanza = acierto / 100 * rr - (1 - acierto / 100) - costo
    return {
        "esperanza_por_operacion_R": round(esperanza, 3),
        "aprueba_pct": round(100 * ok / pruebas, 1),
        "pierde_la_cuenta_pct": round(100 * mal / pruebas, 1),
        "sin_definir_pct": round(100 * (pruebas - ok - mal) / pruebas, 1),
        "dias_operados_mediana_si_aprueba": dias_ok[len(dias_ok) // 2] if dias_ok else None,
        "perdidas_seguidas_que_soporta": int(limite / riesgo + 1e-9),
        "pruebas_necesarias_en_promedio": round(pruebas / ok, 1) if ok else None,
    }


def fases(objetivos, **k):
    """Encadena las fases: la probabilidad total es el producto de las de cada una."""
    F = [simular(objetivo=o, semilla=7 + n, **k) for n, o in enumerate(objetivos)]
    if len(F) == 1:
        return F[0]
    p = 1.0
    for f in F:
        p *= f["aprueba_pct"] / 100
    return {
        "aprueba_todo_pct": round(100 * p, 1),
        "pruebas_necesarias_en_promedio": round(1 / p, 1) if p else None,
        "fases": [dict(objetivo_pct=o, **f) for o, f in zip(objetivos, F)],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--acierto", type=float, required=True, help="porcentaje de operaciones ganadoras")
    p.add_argument("--rr", type=float, required=True)
    p.add_argument("--riesgo", type=float, default=0.5)
    p.add_argument("--objetivo", type=float, nargs="+", default=[6], help="ganancia que pide cada fase, en %%")
    p.add_argument("--limite", type=float, default=4)
    p.add_argument("--costo", type=float, default=0.0, help="costo por operación en R")
    p.add_argument("--drawdown", choices=("fijo", "eod"), default="eod")
    p.add_argument("--limite-diario", type=float, default=1.0)
    p.add_argument("--pruebas", type=int, default=20000)
    a = p.parse_args()
    if not 0 <= a.acierto <= 100 or a.rr <= 0 or a.riesgo <= 0:
        p.error("revisar acierto (0 a 100), rr y riesgo (mayores que cero)")
    print(
        json.dumps(
            fases(
                a.objetivo,
                acierto=a.acierto,
                rr=a.rr,
                riesgo=a.riesgo,
                limite=a.limite,
                costo=a.costo,
                drawdown=a.drawdown,
                limite_diario=a.limite_diario,
                pruebas=a.pruebas,
            ),
            ensure_ascii=False,
            indent=2,
        )
    )
