#!/usr/bin/env python3
"""Convierte velas de 1 minuto en CSV al formato .npz del backtest y revisa su calidad.

  datos.py EURUSD_2024.csv EURUSD_2025.csv --zona UTC --salida EURUSD.npz --spread 0.00003
  datos.py bid.csv --ask ask.csv --zona UTC --salida EURUSD.npz

Reconoce exportaciones de Dukascopy, HistData, MetaTrader 5 y TradingView. HistData usa hora del este sin horario de verano: --zona Etc/GMT+5.
--spread es una diferencia fija entre ask y bid, en precio. Es preferible usar el ask real cuando se tenga."""

import argparse, sys
import numpy as np, pandas as pd

ALIAS = {
    "o": ("open", "apertura", "o"),
    "h": ("high", "max", "maximo", "máximo", "h"),
    "l": ("low", "min", "minimo", "mínimo", "l"),
    "c": ("close", "cierre", "c"),
}
FECHA = ("time", "datetime", "timestamp", "date", "fecha", "gmt time", "local time", "open time")


def leer(ruta, zona):
    with open(ruta, encoding="utf-8-sig") as f:
        linea = f.readline()
    sep = max(";\t,", key=linea.count)
    cab = [x.strip().strip("<>").lower() for x in linea.split(sep)]
    tiene = any(x in cab for x in ("open", "apertura", "o"))
    t = pd.read_csv(ruta, sep=sep, header=0 if tiene else None, dtype=str, encoding="utf-8-sig")
    if tiene:
        t.columns = cab
        col = lambda k: next((a for a in ALIAS[k] if a in cab), None)
        P = [col(k) for k in "ohlc"]
        if None in P:
            raise ValueError(f"{ruta}: faltan columnas de precio")
        if "date" in cab and "time" in cab:
            f = t["date"].str.replace(".", "-") + " " + t["time"]
        else:
            f = t[next(a for a in FECHA if a in cab)]
    else:
        dos = ":" in str(t.iloc[0, 1])
        f = t[0].str.replace(".", "-") + " " + t[1] if dos else t[0]
        P = list(range(2, 6) if dos else range(1, 5))
    v = f.iloc[0].strip()
    if v.isdigit() and len(v) in (10, 13):
        x = pd.to_datetime(f.astype("int64"), unit="ms" if len(v) == 13 else "s", utc=True)
    else:
        fmt = "%Y%m%d %H%M%S" if v[:8].isdigit() and " " in v and v.split(" ")[1].isdigit() else None
        dia_primero = v[2] in ".-/" and v[5] in ".-/"
        x = (
            pd.to_datetime(f, format=fmt, dayfirst=dia_primero)
            if fmt or dia_primero
            else pd.to_datetime(f, format="ISO8601")
        )
        x = x.dt.tz_localize(zona, ambiguous="NaT", nonexistent="NaT") if x.dt.tz is None else x
    q = pd.DataFrame({k: pd.to_numeric(t[c].str.replace(",", ".")) for k, c in zip("ohlc", P)})
    q["m"] = x.dt.tz_convert("UTC").dt.tz_localize(None).values.astype("datetime64[m]").astype("int64")
    return q[x.notna().values]


def juntar(rutas, zona):
    q = pd.concat([leer(r, zona) for r in rutas]).drop_duplicates("m", keep="last").sort_values("m").set_index("m")
    mal = (q.h < q[["o", "c"]].max(axis=1)) | (q.l > q[["o", "c"]].min(axis=1))
    if mal.any():
        print(f"aviso: {int(mal.sum())} velas incoherentes descartadas", file=sys.stderr)
        q = q[~mal]
    return q


def convertir(bid, ask=None, zona="UTC", spread=0.0):
    b = juntar(bid, zona)
    if ask:
        a = juntar(ask, zona)
        k = b.index.intersection(a.index)
        b, a = b.loc[k], a.loc[k]
    else:
        a = b + spread
    t = b.index.values
    tl = (
        pd.to_datetime(t.astype("datetime64[m]"))
        .tz_localize("UTC")
        .tz_convert("America/New_York")
        .tz_localize(None)
        .values.astype("datetime64[m]")
        .astype("int64")
    )
    return dict(
        t=t,
        tl=tl,
        bid=b[list("ohlc")].values.astype("float32" if b.c.iloc[-1] < 500 else "float64"),
        ask=a[list("ohlc")].values.astype("float32" if b.c.iloc[-1] < 500 else "float64"),
    )


def revisar(z):
    d, n = np.unique((z["tl"] - 1020) // 1440, return_counts=True)
    lab = (d + 4) % 7 < 5
    n = n[lab]
    f = lambda i: str(z["tl"][i].astype("datetime64[m]"))
    paso = np.diff(z["t"])
    return {
        "minutos": len(z["t"]),
        "desde": f(0),
        "hasta": f(-1),
        "dias_operativos": len(n),
        "mediana_minutos_por_dia": int(np.median(n)),
        "dias_con_menos_de_1000_minutos": int((n < 1000).sum()),
        "saltos_de_mas_de_3_dias": int((paso > 4320).sum()),
        "spread_mediano": float(np.round(np.median(z["ask"][:, 3] - z["bid"][:, 3]), 6)),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bid", nargs="+")
    p.add_argument("--ask", nargs="+")
    p.add_argument("--zona", default="UTC")
    p.add_argument("--spread", type=float, default=0.0)
    p.add_argument("--salida", required=True)
    a = p.parse_args()
    try:
        z = convertir(a.bid, a.ask, a.zona, a.spread)
    except (ValueError, KeyError, StopIteration) as e:
        sys.exit(f"no se pudo leer el archivo: {e}")
    np.savez_compressed(a.salida, **z)
    [print(f"{k}: {v}") for k, v in revisar(z).items()]
