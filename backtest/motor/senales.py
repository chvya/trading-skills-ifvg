"""Secuencia del modelo IFVG y simulación de cada operación.

Orden: un swing de 15M intacto se rompe dentro de la ventana, el precio marca un extremo, en el camino quedó un único FVG
y una vela de 1M, 2M, 3M o 5M cierra al otro lado. La entrada es la apertura del minuto siguiente.
Regla de oro: en el minuto i solo se usan velas cerradas en i o antes."""

import numpy as np
from numba import njit
from .estructura import swings

COLS = "dia_n i s e S Sv tp0 tpL f fvg_a fvg_b nivel sw ext tramo nivel_i spread fin iguales fvg_i cierre cantidad ia ib".split()


@njit(cache=True)
def ruptura(X, i1, precio, lado, tope):
    """Primer minuto posterior al pivote en que el precio supera el nivel (lado -1: pierde un mínimo; +1: supera un máximo)."""
    n = len(X)
    out = np.full(len(precio), n + 1, np.int64)
    for j in range(len(precio)):
        for i in range(i1[j] + 1, min(n, i1[j] + tope)):
            if (lado < 0 and X[i] < precio[j]) or (lado > 0 and X[i] > precio[j]):
                out[j] = i
                break
    return out


@njit(cache=True)
def simular(BO, BH, BL, BC, AO, AH, AL, AC, i0, fin, s, e, S, TP, be):
    """Largo: entra al ask y sale al bid. Corto: al revés. Si stop y objetivo caen en el mismo minuto, cuenta el stop.
    be > 0: al avanzar be*R el stop pasa a la entrada. Devuelve (R, minuto de salida, motivo): 0 stop, 1 objetivo, 2 cierre horario, 3 equilibrio.
    """
    r = abs(e - S)
    st = S
    mov = False
    for i in range(i0, fin + 1):
        if s > 0:
            if BL[i] <= st:
                p = min(st, BO[i]) if i > i0 else st
                return (p - e) / r, i, (3 if mov else 0)
            if BH[i] >= TP:
                return (TP - e) / r, i, 1
            if be > 0 and not mov and BH[i] >= e + be * r:
                st = e
                mov = True
        else:
            if AH[i] >= st:
                p = max(st, AO[i]) if i > i0 else st
                return (e - p) / r, i, (3 if mov else 0)
            if AL[i] <= TP:
                return (e - TP) / r, i, 1
            if be > 0 and not mov and AL[i] <= e - be * r:
                st = e
                mov = True
    return ((BC[fin] - e) if s > 0 else (e - AC[fin])) / r, fin, 2


@njit(cache=True)
def buscar(
    BO,
    BH,
    BL,
    BC,
    AO,
    mi,
    ini_dia,
    fin_dia,
    w0,
    w1,
    wfin,
    off,
    tfH,
    tfL,
    tfC,
    tfi1,
    tfmap,
    loP,
    lo0,
    lo1,
    loC,
    loB,
    hiP,
    hi0,
    hi1,
    hiC,
    hiB,
    gmin,
    holgura,
    edad,
    demora,
    rr_min,
):
    """Recorre cada día. w0, w1 y wfin: minutos desde la apertura del día operativo (inicio y fin de la ventana, cierre forzado)."""
    out = []
    pl = 0
    ph = 0
    nt = tfC.shape[0]
    for D in range(len(ini_dia)):
        a, z = ini_dia[D], fin_dia[D]
        i = a
        while i <= z and (mi[i] - off) % 1440 < w0:
            i += 1
        ia = i
        while i <= z and (mi[i] - off) % 1440 < w1:
            i += 1
        ib = i - 1
        if ib - ia < 10:
            continue
        i = ib
        while i <= z and (mi[i] - off) % 1440 < wfin:
            i += 1
        fin = i - 1
        while pl < len(loP) and lo1[pl] < a - edad:
            pl += 1
        while ph < len(hiP) and hi1[ph] < a - edad:
            ph += 1
        for s in (1, -1):  # 1 compra, -1 venta
            X = BL if s > 0 else BH
            Y = BH if s > 0 else BL
            P, P0, P1, PC, PB, q0 = (
                (loP, lo0, lo1, loC, loB, pl) if s > 0 else (hiP, hi0, hi1, hiC, hiB, ph)
            )  # niveles que se barren
            T, T0, T1, TC, TB, r0 = (
                (hiP, hi0, hi1, hiC, hiB, ph) if s > 0 else (loP, lo0, lo1, loC, loB, pl)
            )  # objetivos
            act = False
            ext = -1
            sw = -1
            niv = np.nan
            nk = -1
            usado = -1
            tramo = -1
            ult = -1
            ev = [
                k
                for k in range(q0, len(P))
                if PC[k] <= ib and PB[k] >= ia and PB[k] <= ib and P1[k] >= a - edad and P1[k] < ib
            ]
            for i in range(max(a, ia), ib + 1):
                for k in ev:  # cada nivel que se rompe abre una secuencia nueva
                    if PB[k] == i and PC[k] < i:
                        if sw != i or s * (niv - P[k]) > 0:
                            niv = P[k]
                            nk = k
                        act = True
                        sw = i
                        ext = i
                        tramo = -1
                if not act:
                    continue
                if s * (X[ext] - X[i]) > 0:
                    ext = i
                    tramo = -1
                if tramo < 0:  # inicio del tramo: extremo contrario desde el último swing de 15M conocido
                    kk = -1
                    mejor = -1
                    for k in range(q0, len(P)):
                        if P1[k] >= ext:
                            break
                        if PC[k] < ext and P1[k] > mejor:
                            mejor = P1[k]
                            kk = k
                    j0 = P0[kk] if kk >= 0 else max(a - 240, 0)
                    m = j0
                    for j in range(j0, ext + 1):
                        if s * (Y[j] - Y[m]) >= 0:
                            m = j
                    tramo = m
                if i - ext > demora or usado == ext:
                    continue
                for f in range(nt):
                    b = tfmap[f, i]
                    cierra = tfi1[f, b] == i
                    u = b if cierra else b - 1
                    be_ = tfmap[f, ext]
                    bl_ = tfmap[f, tramo]
                    kg = -1
                    cnt = 0
                    top = np.nan
                    bot = np.nan
                    for k in range(min(be_ + 1, u), max(bl_ + 2, 2) - 1, -1):  # FVG vigente más cercano al extremo
                        g = (tfL[f, k - 2] - tfH[f, k]) if s > 0 else (tfL[f, k] - tfH[f, k - 2])
                        if g < gmin:
                            continue
                        tk = tfL[f, k - 2] if s > 0 else tfH[f, k - 2]
                        vivo = True
                        for j in range(k + 1, u if cierra else u + 1):
                            if s * (tfC[f, j] - tk) > 0:
                                vivo = False
                                break
                        if not vivo:
                            continue
                        if kg < 0:
                            kg = k
                            cnt = 1
                            top = tk
                            bot = tfH[f, k] if s > 0 else tfL[f, k]
                            ult = k
                        elif ult - k <= 2:
                            cnt += 1
                            ult = k  # comparten velas: FVG doble
                        else:
                            break
                    if kg < 0 or cnt > 1:
                        continue  # sin FVG único: subir de temporalidad
                    if not cierra or b <= kg or s * (tfC[f, b] - top) <= 0 or i + 1 > z:
                        break
                    usado = ext
                    e = AO[i + 1] if s > 0 else BO[i + 1]
                    spr = AO[i + 1] - BO[i + 1]
                    S = (BL[ext] - holgura) if s > 0 else (BH[ext] + holgura + spr)
                    c1 = tfi1[f, b - 1] + 1
                    Sv = BL[c1 : i + 1].min() - holgura if s > 0 else BH[c1 : i + 1].max() + holgura + spr
                    r = s * (e - S)
                    if r <= 0:
                        break
                    tp0 = np.nan
                    tpL = np.nan
                    for k in range(
                        r0, len(T)
                    ):  # liquidez contraria intacta: la más cercana y la más cercana que paga rr_min
                        if T1[k] >= i:
                            break
                        if TC[k] <= i and TB[k] > i and s * (T[k] - e) > 0:
                            if np.isnan(tp0) or s * (tp0 - T[k]) > 0:
                                tp0 = T[k]
                            if s * (T[k] - e) >= rr_min * r and (np.isnan(tpL) or s * (tpL - T[k]) > 0):
                                tpL = T[k]
                    iq = 0
                    for k in range(q0, len(P)):
                        if k != nk and PC[k] <= sw and PB[k] >= sw and abs(P[k] - niv) <= gmin * 3:
                            iq += 1
                    out.append(
                        (
                            float(D),
                            float(i),
                            float(s),
                            e,
                            S,
                            Sv,
                            tp0,
                            tpL,
                            float(f),
                            top,
                            bot,
                            niv,
                            float(sw),
                            float(ext),
                            float(tramo),
                            float(P1[nk]),
                            spr,
                            float(fin),
                            float(iq),
                            float(tfi1[f, kg]),
                            BC[i],
                            float(cnt),
                            float(ia),
                            float(ib),
                        )
                    )
                    break
    M = np.zeros((len(out), 24))
    for k in range(len(out)):
        for c in range(24):
            M[k, c] = out[k][c]
    return M


def preparar(d, tfs=(1, 2, 3, 5), base=15):
    """Empaqueta las velas bajas y los swings de `base` minutos con el minuto en que se conocen y en que se rompen."""
    B = [d.tf(m) for m in tfs]
    nmax = max(len(b["C"]) for b in B)
    nt = len(tfs)
    H = np.full((nt, nmax), np.nan)
    L = H.copy()
    C = H.copy()
    I1 = np.full((nt, nmax), -1, np.int64)
    MP = np.zeros((nt, d.n), np.int64)
    for f, b in enumerate(B):
        k = len(b["C"])
        H[f, :k], L[f, :k], C[f, :k], I1[f, :k] = b["H"], b["L"], b["C"], b["i1"]
        MP[f] = np.repeat(np.arange(k), b["i1"] - b["i0"] + 1)
    q = d.tf(base)
    sh, sl = swings(q["H"], q["L"])
    r = {}
    for nom, m, X, lado, P in (("lo", sl, d.L, -1, q["L"]), ("hi", sh, d.H, 1, q["H"])):
        k = np.flatnonzero(m)
        r[nom] = (P[k], q["i0"][k], q["i1"][k], q["i1"][k + 1], ruptura(X, q["i1"][k], P[k], lado, 1440 * 6))
    ini = np.flatnonzero(np.r_[True, d.dia[1:] != d.dia[:-1]])
    fin = np.r_[ini[1:] - 1, d.n - 1]
    return dict(
        H=H,
        L=L,
        C=C,
        I1=I1,
        MP=MP,
        lo=r["lo"],
        hi=r["hi"],
        ini=ini.astype(np.int64),
        fin=fin.astype(np.int64),
        tfs=tuple(tfs),
    )
