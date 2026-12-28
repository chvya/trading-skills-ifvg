#!/usr/bin/env python3
"""Tamaño de posición, riesgo real y relación riesgo-beneficio. Solo biblioteca estándar.

Ejemplos:
  calcular.py --instrumento EURUSD --cuenta 50000 --riesgo 0.5 --entrada 1.08583 --stop 1.08663 --objetivo 1.08470 --spread 0.3 --comision 6
  calcular.py --instrumento MNQ --cuenta 50000 --riesgo 0.5 --entrada 17832 --stop 17854 --objetivo 17802.25
  calcular.py --instrumento EURGBP --cuenta 10000 --entrada 0.8400 --stop 0.8420 --cotizacion-usd 1.27
  calcular.py --instrumento US100 --valor-punto 1 --cuenta 10000 --entrada 17832 --stop 17854

--spread va en pips (forex), en puntos (futuros e índices) o en dólares (oro y plata). --comision, en USD por lote o contrato, ida y vuelta.
"""

import argparse, json, math, sys

# valor en USD de un movimiento de 1,0 de precio por contrato, y tick
FUTUROS = {
    "NQ": (20, 0.25),
    "MNQ": (2, 0.25),
    "ES": (50, 0.25),
    "MES": (5, 0.25),
    "YM": (5, 1),
    "MYM": (0.5, 1),
    "RTY": (50, 0.1),
    "M2K": (5, 0.1),
    "GC": (100, 0.1),
    "MGC": (10, 0.1),
}
METALES = {"XAUUSD": 100, "XAGUSD": 5000}  # onzas por lote en la mayoría de los brokers
MONEDAS = "USD EUR GBP JPY CHF CAD AUD NZD ZAR MXN TRY NOK SEK DKK PLN HUF CZK SGD HKD CNH".split()


def especificacion(ins, entrada, spread, cotizacion_usd, valor_punto, contrato):
    """Devuelve (USD por 1,0 de precio, spread en precio, divisor para mostrar la distancia, medida, unidad, paso mínimo, avisos)."""
    if valor_punto:
        return valor_punto, spread, 1, "puntos", "lotes o contratos", 0.01, []
    if ins in FUTUROS:
        return FUTUROS[ins][0], spread, 1, "puntos", "contratos", 1, []
    if ins in METALES:
        n = contrato or METALES[ins]
        return (
            n,
            spread,
            1,
            "dólares",
            "lotes",
            0.01,
            [] if contrato else [f"Se asume un lote de {n} onzas. Confirmarlo con el broker o indicar --contrato."],
        )
    if len(ins) == 6 and ins[:3] in MONEDAS and ins[3:] in MONEDAS:
        if 0 < spread < 0.01:
            raise ValueError("el spread va en pips: para 0,9 pips escribir 0.9")
        if cotizacion_usd is None:
            if ins[3:] == "USD":
                cotizacion_usd = 1.0
            elif ins[:3] == "USD":
                cotizacion_usd = 1 / entrada  # USD/JPY a 150: 1 yen vale 1/150 dólares
            else:
                raise ValueError(
                    f"{ins} no cotiza en dólares: indicar con --cotizacion-usd cuántos dólares vale 1 {ins[3:]}"
                )
        pip = 0.01 if ins.endswith("JPY") else 0.0001
        return (contrato or 100_000) * cotizacion_usd, spread * pip, pip, "pips", "lotes", 0.01, []
    raise ValueError(
        f"instrumento no reconocido: {ins}. Usar --valor-punto con los USD que vale 1,0 de precio por lote o contrato"
    )


def calcular(
    instrumento,
    cuenta,
    riesgo,
    entrada,
    stop,
    objetivo=None,
    spread=0.0,
    comision=0.0,
    cotizacion_usd=None,
    paso=None,
    valor_punto=None,
    contrato=None,
):
    ins = instrumento.upper().replace("/", "").replace(" ", "")
    if cuenta <= 0 or riesgo <= 0:
        raise ValueError("cuenta y riesgo deben ser mayores que cero")
    if entrada <= 0 or stop <= 0:
        raise ValueError("entrada y stop deben ser precios mayores que cero")
    if entrada == stop:
        raise ValueError("la entrada y el stop no pueden ser iguales")
    if spread < 0 or comision < 0:
        raise ValueError("spread y comisión no pueden ser negativos")
    lado = "compra" if entrada > stop else "venta"
    if objetivo is not None and (objetivo - entrada) * (entrada - stop) <= 0:
        raise ValueError(f"el objetivo está del mismo lado que el stop para una {lado}")
    valor, spr, escala, medida, nombre, minimo, avisos = especificacion(
        ins, entrada, spread, cotizacion_usd, valor_punto, contrato
    )
    paso = paso or minimo
    distancia = abs(entrada - stop)
    dinero = cuenta * riesgo / 100
    por_unidad = (distancia + spr) * valor + comision
    tam = math.floor(dinero / por_unidad / paso + 1e-9) * paso
    real = tam * por_unidad
    r = {
        "instrumento": ins,
        "lado": lado,
        "distancia_al_stop": round(distancia / escala, 2),
        "medida": medida,
        "riesgo_objetivo_usd": round(dinero, 2),
        "tamano": round(tam, 4),
        "unidad": nombre,
        "riesgo_real_usd": round(real, 2),
        "riesgo_real_pct": round(100 * real / cuenta, 3),
        "costo_en_R": round((spr * valor + comision) / (distancia * valor), 3),
    }
    if objetivo is not None:
        gan = abs(objetivo - entrada)
        neto = gan * valor - spr * valor - comision
        r["RR"] = round(gan / distancia, 2)
        r["RR_neto"] = round(neto / por_unidad, 2)
        r["ganancia_usd"] = round(tam * neto, 2)
        r["acierto_de_equilibrio_pct"] = round(100 / (1 + neto / por_unidad), 1) if neto > 0 else None
        r["cumple_RR_minimo_1"] = r["RR"] >= 1
    if tam == 0:
        avisos.append(
            "El tamaño mínimo supera el riesgo permitido: no tomar la operación o usar un contrato más pequeño."
        )
    if riesgo > 0.5:
        avisos.append("El riesgo supera el 0,5 % por operación del plan.")
    if spread == 0 and comision == 0:
        avisos.append("Sin spread ni comisión: el riesgo real será mayor.")
    if avisos:
        r["avisos"] = avisos
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--instrumento", required=True)
    p.add_argument("--cuenta", type=float, required=True, help="saldo en USD")
    p.add_argument("--riesgo", type=float, default=0.5, help="porcentaje por operación (0.5 por defecto)")
    p.add_argument("--entrada", type=float, required=True)
    p.add_argument("--stop", type=float, required=True)
    p.add_argument("--objetivo", type=float)
    p.add_argument("--spread", type=float, default=0.0, help="pips, puntos o dólares, según el instrumento")
    p.add_argument("--comision", type=float, default=0.0, help="USD por lote o contrato, ida y vuelta")
    p.add_argument(
        "--cotizacion-usd",
        type=float,
        help="dólares que vale 1 unidad de la moneda cotizada; solo para cruces como EUR/GBP",
    )
    p.add_argument("--paso", type=float, help="tamaño mínimo que acepta el broker")
    p.add_argument(
        "--valor-punto", type=float, help="USD que vale 1,0 de precio por lote o contrato, para otros instrumentos"
    )
    p.add_argument("--contrato", type=float, help="unidades por lote si el broker no usa las habituales")
    a = p.parse_args()
    try:
        r = calcular(
            a.instrumento,
            a.cuenta,
            a.riesgo,
            a.entrada,
            a.stop,
            a.objetivo,
            a.spread,
            a.comision,
            a.cotizacion_usd,
            a.paso,
            a.valor_punto,
            a.contrato,
        )
    except ValueError as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        sys.exit(2)
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
