#!/usr/bin/env python3
"""Prueba del método por peldaños, de arriba hacia abajo.

  escalera.py EURUSD.npz --otro GBPUSD.npz --desde 2016-01-01 --salida resultados/eurusd_5m
  escalera.py NQ.npz --otro ES.npz --mercado nasdaq --salida resultados/nasdaq_5m
  escalera.py EURUSD.npz --variantes    también mide los cambios que el material menciona

  P0  barrido de un swing de 15M + IFVG de 5M + stop en el extremo + objetivo en la liquidez de 15M (1:1 a 1:2)
  P1  P0 + macro: 1D a favor, la vela de ayer no cerró en contra y 4H a favor
  P2  P1 + zona: el barrido llega a un FVG u order block de 1D, 4H o 1H, en la mitad correcta del rango
  P3  P2 + estructura de 15M a favor. Es todo lo que piden las skills
  P4  P3 + SMT, NYMO, liquidez relevante y camino libre

Además compara dos objetivos con las condiciones obligatorias: el del plan (1:1 a 1:2) y el máximo o mínimo más cercano.

Los .npz se preparan con datos.py. Horas en Nueva York; el CSV de operaciones sale en UTC-5."""

import argparse, os
import numpy as np, pandas as pd
from numba import njit
import reglas
from motor import senales
from motor.contexto import Contexto
from motor.estructura import estructura
from motor.velas import M1

MERCADOS = {
    "forex": dict(apertura="17:00", ventanas=(("02:00", "05:00"), ("07:00", "10:00")), gmin=3e-5, com=6e-5, log=False),
    "nasdaq": dict(apertura="18:00", ventanas=(("09:30", "11:00"),), gmin=0.5, com=0.75, log=True),
    "sp500": dict(apertura="18:00", ventanas=(("09:30", "11:00"),), gmin=0.5, com=0.25, log=True),
}  # gmin: FVG mínimo. com: comisión y deslizamiento de ida y vuelta, en precio. log: distancias en puntos básicos
OBJETIVOS = (0.3, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0)


@njit(cache=True)
def extremos(H, L, a, b):
    hi = np.full(len(a), np.nan)
    lo = np.full(len(a), np.nan)
    for k in range(len(a)):
        if b[k] >= a[k] >= 0:
            hi[k] = H[a[k] : b[k] + 1].max()
            lo[k] = L[a[k] : b[k] + 1].min()
    return hi, lo


@njit(cache=True)
def obstaculo(s, e, tp, i, zl, zlo, zhi, zk, zinv, zuso):
    """Primer borde de una zona contraria vigente y sin tocar entre la entrada y el objetivo; nan si el camino está libre."""
    out = np.full(len(s), np.nan)
    for q in range(len(s)):
        for j in range(len(zk)):
            if zk[j] > i[q]:
                break
            if zl[j] == -s[q] and zinv[j] > i[q] and zuso[j] > i[q]:
                b = zlo[j] if s[q] > 0 else zhi[j]
                if s[q] * (b - e[q]) > 0 and s[q] * (tp[q] - b) > 0 and (np.isnan(out[q]) or s[q] * (out[q] - b) > 0):
                    out[q] = b
    return out


def semanas(d):
    w = (d.dia + 3) // 7
    a = np.flatnonzero(np.r_[True, w[1:] != w[:-1]])
    z = np.r_[a[1:] - 1, d.n - 1]
    return dict(H=np.maximum.reduceat(d.H, a), L=np.minimum.reduceat(d.L, a), C=d.C[z], i0=a, i1=z)


def candidatos(
    d,
    otro=None,
    ventanas=MERCADOS["forex"]["ventanas"],
    tfs=(5,),
    cierre="16:00",
    gmin=3e-5,
    com=6e-5,
    noticias=None,
    niveles=15,
):
    """Todas las entradas P0 con lo que dice cada temporalidad en ese minuto. Nada usa información posterior.
    niveles: minutos de la vela de los swings que se barren y de los que sirven de objetivo."""
    X = Contexto(d, gmin)
    P = senales.preparar(d, tfs, niveles)
    ap = d.apertura
    filas = []
    for v in ventanas:
        w0, w1, wf = (((reglas.minutos(h) - ap) % 1440) for h in (*v, cierre))
        M = senales.buscar(
            d.O, d.H, d.L, d.C, d.AO, d.mi, P["ini"], P["fin"], w0, w1, wf, ap,
            P["H"], P["L"], P["C"], P["I1"], P["MP"], *P["lo"], *P["hi"], gmin, 0.0, 2880, 90, 1.0,
        )  # fmt: skip
        t = pd.DataFrame(M, columns=senales.COLS)
        t["ventana"] = v[0]
        filas.append(t)
    t = pd.concat(filas, ignore_index=True)
    precio = ("e", "S", "Sv", "tp0", "tpL", "fvg_a", "fvg_b", "nivel", "spread", "cierre", "ventana")
    ent = [k for k in senales.COLS if k not in precio]
    t[ent] = t[ent].astype(np.int64)
    if not len(t):
        return t
    i, s, e = t.i.values, t.s.values, t.e.values
    for k in ("D", "4H", "1H", "15M"):
        t["t_" + k] = X.tendencia(k, i) * s
    W = semanas(d)
    kw = np.searchsorted(W["i1"], i, "right") - 1
    t["t_W"] = np.where(kw >= 0, estructura(W["H"], W["L"], W["C"])[0][kw], 0) * s
    b = d.tf(1440)
    k = np.maximum(np.searchsorted(b["i1"], i, "right") - 1, 1)
    pdh, pdl, pc = b["H"][k], b["L"][k], b["C"][k]
    t["cierre_ayer"] = np.where(pc > b["H"][k - 1], 1, np.where(pc < b["L"][k - 1], -1, 0)) * s
    ini, sw, ext, tr = P["ini"][t.dia_n.values], t.sw.values, t.ext.values, t.tramo.values
    x = np.where(s > 0, d.L[ext], d.H[ext])
    t["extremo"] = x
    # liquidez relevante: el tramo del barrido fue el primero en superar ese nivel
    medianoche = (d.tl[i] // 1440) * 1440
    j = lambda m: np.searchsorted(d.tl, m)
    mid = j(medianoche)
    t["NYMO"] = d.O[mid]
    asia = extremos(d.H, d.L, j(medianoche - 240), mid - 1)
    ny = d.tl[i] - medianoche >= 300
    fin_lon = j(medianoche + 300)
    lon = [np.where(ny, q, np.nan) for q in extremos(d.H, d.L, j(medianoche + 120), np.minimum(fin_lon - 1, i))]
    pw = (W["H"][kw], W["L"][kw])

    def tomado(hi, lo, desde):
        ph, pl = extremos(d.H, d.L, desde, sw - 1)
        niv, prev = np.where(s > 0, lo, hi), np.where(s > 0, pl, ph)
        with np.errstate(invalid="ignore"):
            return (s * (niv - x) > 0) & ((s * (prev - niv) >= 0) | np.isnan(prev))

    t["liq_dia"] = tomado(pdh, pdl, ini)
    t["liq_asia"] = tomado(*asia, mid)
    t["liq_londres"] = tomado(*lon, fin_lon) & ny
    t["liq_semana"] = tomado(*pw, W["i0"][np.minimum(kw + 1, len(W["i0"]) - 1)])
    t["liq_iguales"] = t.iguales.values > 0
    t["liq_relevante"] = t[["liq_dia", "liq_asia", "liq_londres", "liq_semana", "liq_iguales"]].any(axis=1)
    for k in ("D", "4H", "1H", "15M"):
        t["poi_" + k] = X.poi(s, ext, sw, tr, (k,))
    t["poi"] = t.poi_D | t.poi_4H | t.poi_1H
    t["mitad"] = X.mitad_correcta("4H", i, s, x) | X.mitad_correcta("D", i, s, x)
    t["nymo_ok"] = s * (t.NYMO.values - e) > 0
    t["smt"] = X.smt(otro, s, t.nivel_i.values, sw, i) if otro is not None else -1
    t["stop"] = t.S
    r = s * (e - t.S.values)
    t["riesgo"] = r
    o = np.where(np.abs(t.tpL.values - e) > 2 * r, e + 2 * s * r, t.tpL.values)
    t["objetivo"] = o
    ob = np.full(len(t), np.nan)
    for cl in ("FVG", "OB"):
        for m in (240, 60):
            z = X.zonas[cl, m]
            q = obstaculo(s, e, np.where(np.isnan(o), e, o), i, z[0].astype(np.int64), *z[1:])
            ob = np.fmin(ob * s, q * s) * s
    t["camino_libre"] = np.isnan(ob)
    t["noticia"] = reglas.pendiente(d.tl[i], noticias) if noticias is not None else False
    t["R"], t["x"], t["k"] = resultado(d, t, o, com)
    t["Rc"], t["xc"], t["kc"] = resultado(d, t, t.tp0.values, com)
    for q in OBJETIVOS:
        t[f"R{q}"], _, g = resultado(d, t, e + s * r * q, com)
        t[f"llega{q}"] = g == 1
    t["dia"] = d.dia[i]
    t["tl"] = d.tl[i]
    return t


def resultado(d, t, objetivo, com, minutos=None):
    """R neto, minuto de salida y motivo de cada operación con ese objetivo. minutos: cierra a mercado al cumplirse ese tiempo."""
    c = np.full(len(t), float(com)) if not d.log else 1e4 * com / d.precio[t.i.values]
    fin = t.fin.values if minutos is None else np.minimum(t.fin.values, t.i.values + minutos)
    velas = (d.O, d.H, d.L, d.C, d.AO, d.AH, d.AL, d.AC)
    return reglas.recorrer(*velas, t.i.values, fin, t.s.values, t.e.values, t.stop.values, objetivo, 0.0, c)


def peldanos(t):
    p0 = ~t.noticia & t.objetivo.notna() & t.R.notna() & (t.riesgo > 0)
    p1 = p0 & (t.t_D == 1) & (t.cierre_ayer >= 0) & (t.t_4H == 1)
    p2 = p1 & t.poi & t.mitad
    p3 = p2 & (t.t_15M == 1)
    p4 = p3 & (t.smt == 1) & t.nymo_ok & t.liq_relevante & t.camino_libre
    return dict(P0=p0, P1=p1, P2=p2, P3=p3, P4=p4)


def notas(t):
    """Nota de la skill setup-a-mas: cinco condiciones obligatorias (macro, zona, 15M, barrido, IFVG) y dos que suman (mitad correcta y SMT)."""
    ob = peldanos(t)["P1"] & t.poi & (t.t_15M == 1)
    n = t.mitad.astype(int) + (t.smt == 1)
    return {"obligatorias": ob, "A+": ob & (n == 2), "A": ob & (n == 1), "B+": ob & (n == 0)}


def obligatorias(t, solo_4h=False, zona_15m=False):
    """Lo mismo que piden las skills, sin mirar todavía cuánto paga el objetivo."""
    q = ~t.noticia & (t.riesgo > 0) & (t.t_4H == 1) & (t.t_15M == 1) & (t.poi | (zona_15m & t.poi_15M))
    return q if solo_4h else q & (t.t_D == 1) & (t.cierre_ayer >= 0)


def cercano(t, niveles):
    """Las condiciones obligatorias con el objetivo del plan y con el máximo o mínimo más cercano, pague lo que pague."""
    ob = obligatorias(t)
    u = t[ob & t.Rc.notna()]
    filas = []
    for nombre, w in (
        ("plan", t[ob & t.objetivo.notna() & t.R.notna()]),
        ("cercano", u.assign(R=u.Rc, x=u.xc, k=u.kc, objetivo=u.tp0)),
    ):
        w = reglas.jornada(w)
        rr = (w.objetivo - w.e).abs() / w.riesgo
        azar = 100 * (1 / (1 + rr)).mean()  # lo que acertaría una entrada sin ventaja, antes de costos
        filas.append(
            dict(
                niveles=f"{niveles}M",
                objetivo=nombre,
                rr_tipico=round(rr.median(), 2),
                azar_pct=round(azar, 1),
                **medir(w),
            )
        )
    return filas


def variantes(d, buscar, com):
    """Cambios que el material menciona, de a uno, sobre las condiciones obligatorias. Al final, todos a la vez."""
    t, cinco, uno = buscar(15), buscar(5), buscar(1)
    rr = (t.tp0 - t.e).abs() / t.riesgo
    justo = t.tp0.where(rr <= 2, t.e + 2 * t.s * t.riesgo)
    casos = [
        ("Regla de las skills", t, obligatorias(t), t.objetivo, None),
        ("Zona también de 15M", t, obligatorias(t, zona_15m=True), t.objetivo, None),
        ("Dirección solo con 4H", t, obligatorias(t, solo_4h=True), t.objetivo, None),
        ("Solo si el nivel más cercano paga 1:1", t, obligatorias(t) & (rr >= 1), justo, None),
        ("Cerrar a los 15 minutos", t, obligatorias(t), t.objetivo, 15),
    ]
    casos += [
        (f"Barrido de un nivel de {k}M", q, obligatorias(q), q.objetivo, None)
        for k, q in ((5, cinco), (1, uno))
        if len(q)
    ]
    if len(cinco):
        junto = "Todo a la vez, con niveles de 5M y el objetivo más cercano"
        casos.append((junto, cinco, obligatorias(cinco, solo_4h=True, zona_15m=True), cinco.tp0, 15))
    filas = []
    for nombre, q, cumple, objetivo, minutos in casos:
        u = q.assign(objetivo=objetivo)[cumple & objetivo.notna()]
        if len(u):
            u["R"], u["x"], u["k"] = resultado(d, u, u.objetivo.values, com, minutos)
            u = reglas.jornada(u[u.R.notna()])
        filas.append(dict(variante=nombre, **medir(u)))
    return filas


def medir(t, riesgo=0.5):
    n = len(t)
    if not n:
        return dict(operaciones=0)
    R = t.R.values
    m = R.mean()
    e = 1.96 * R.std(ddof=1) / n**0.5 if n > 1 else np.nan
    rr = ((t.objetivo - t.e).abs() / t.riesgo).mean()
    gana, pierde = R[R > 0], -R[R <= 0]
    necesario = 100 * pierde.mean() / (gana.mean() + pierde.mean()) if len(gana) and len(pierde) else np.nan
    return dict(
        operaciones=n,
        acierto_pct=round(100 * (R > 0).mean(), 1),
        rr_medio=round(rr, 2),
        para_no_perder_pct=round(necesario, 1),  # con la ganancia y la pérdida medias que tuvo, costos incluidos
        R_promedio=round(m, 3),
        margen_desde=round(m - e, 3),
        margen_hasta=round(m + e, 3),
        R_total=round(R.sum(), 1),
        cuenta_pct=round(100 * (np.prod(1 + R * riesgo / 100) - 1), 1),
    )


def exportar(d, t, ruta):
    h = lambda k: pd.to_datetime((d.t[np.asarray(k)] - 300) * 60, unit="s").strftime("%Y-%m-%d %H:%M")
    dec = 5 if d.C[-1] < 20 else 2
    si = lambda c: np.where(c, "sí", "no")
    fav = lambda c: pd.Series(c).map({1: "a favor", -1: "en contra", 0: "neutral"}).values
    pd.DataFrame(
        dict(
            n=np.arange(1, len(t) + 1),
            entrada_utc5=h(t.i.values + 1),
            sesion=np.where(t.ventana == "02:00", "Londres", "Nueva York"),
            lado=np.where(t.s > 0, "compra", "venta"),
            semanal=fav(t.t_W.values),
            diario=fav(t.t_D.values),
            cierre_de_ayer=fav(t.cierre_ayer.values),
            h4=fav(t.t_4H.values),
            h1=fav(t.t_1H.values),
            m15=fav(t.t_15M.values),
            zona=["+".join(k for k in ("D", "4H", "1H") if f["poi_" + k]).replace("D", "1D") for _, f in t.iterrows()],
            liquidez_relevante=si(t.liq_relevante),
            smt=t.smt.map({1: "sí", 0: "no", -1: "sin dato"}).values,
            lado_de_nymo=si(t.nymo_ok),
            camino_libre=si(t.camino_libre),
            nivel_barrido=t.nivel.round(dec).values,
            entrada=t.e.round(dec).values,
            stop=t.stop.round(dec).values,
            objetivo=t.objetivo.round(dec).values,
            rr=((t.objetivo - t.e).abs() / t.riesgo).round(2).values,
            salida_utc5=h(t.x.values),
            motivo=t.k.map({0: "stop", 1: "objetivo", 2: "horario"}).values,
            R=t.R.round(2).values,
        )
    ).to_csv(ruta, index=False)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("datos")
    p.add_argument("--otro", help=".npz del mercado con el que se compara la SMT")
    p.add_argument("--desde", default="2016-01-01")
    p.add_argument("--hasta")
    p.add_argument("--entrada", default="5", help="minutos de la vela de entrada: 5, 15 o 1,2,3,5")
    p.add_argument("--mercado", choices=MERCADOS, default="forex")
    p.add_argument("--variantes", action="store_true", help="mide también los cambios que el material menciona")
    p.add_argument("--salida")
    a = p.parse_args()
    previo = str(np.datetime64(a.desde, "D") - np.timedelta64(730, "D"))  # historia para la estructura
    m = MERCADOS[a.mercado]

    def leer(f):
        d = M1(f, reglas.minutos(m["apertura"]), previo, a.hasta)
        return d.en_puntos_basicos() if m["log"] else d

    d = leer(a.datos)
    otro = leer(a.otro) if a.otro else None
    noticias = reglas.leer_noticias()

    def buscar(niveles):
        tfs = tuple(int(x) for x in a.entrada.split(","))
        t = candidatos(d, otro, m["ventanas"], tfs, gmin=m["gmin"], com=m["com"], noticias=noticias, niveles=niveles)
        return t[t.tl >= np.datetime64(a.desde, "m").astype("int64")] if len(t) else t

    t = buscar(15)
    J = {k: reglas.jornada(t[q]) for k, q in peldanos(t).items()}
    esc = pd.DataFrame([dict(peldano=k, **medir(w)) for k, w in J.items()])
    por_nota = pd.DataFrame([dict(nota=k, **medir(reglas.jornada(t[q]))) for k, q in notas(t).items()])
    print(esc.to_string(index=False) + "\n\n" + por_nota.to_string(index=False))
    w = J["P2"]
    obj = pd.DataFrame(
        dict(
            objetivo_R=OBJETIVOS,
            llega_pct=[round(100 * w[f"llega{q}"].mean(), 1) for q in OBJETIVOS],
            para_no_perder_pct=[round(100 / (1 + q), 1) for q in OBJETIVOS],
            R_promedio=[round(w[f"R{q}"].mean(), 3) for q in OBJETIVOS],
        )
    )
    anio = pd.to_datetime(w.tl.values.astype("datetime64[m]")).year
    aa = pd.DataFrame([dict(anio=k, **medir(w[anio == k])) for k in sorted(set(anio))])
    print("\nP2 con otros objetivos\n" + obj.to_string(index=False) + "\n\nP2 por año")
    print(aa[["anio", "operaciones", "acierto_pct", "R_promedio", "R_total"]].to_string(index=False))
    cer = pd.DataFrame(cercano(t, 15) + cercano(buscar(5), 5))
    print("\nObjetivo del plan y objetivo más cercano\n" + cer.to_string(index=False))
    tablas = [("escalera", esc), ("notas", por_nota), ("objetivos", obj), ("por_anio", aa), ("cercano", cer)]
    if a.variantes:
        va = pd.DataFrame(variantes(d, buscar, m["com"]))
        print("\nVariantes\n" + va.to_string(index=False))
        tablas.append(("variantes", va))
    if a.salida:
        os.makedirs(a.salida, exist_ok=True)
        for n, q in tablas:
            q.to_csv(os.path.join(a.salida, n + ".csv"), index=False)
        if not m["log"]:
            exportar(d, w, os.path.join(a.salida, "operaciones_P2.csv"))


if __name__ == "__main__":
    main()
