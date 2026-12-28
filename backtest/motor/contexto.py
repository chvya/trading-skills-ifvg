"""Sesgo, zonas de interés y confluencias en el minuto de cada señal, sin información posterior."""

import numpy as np
from numba import njit
from .estructura import estructura, fvgs, order_blocks


@njit(cache=True)
def primer_uso(H, L, i1, lado, compra, venta):
    """Primer minuto, después de formarse la zona, en que el precio baja hasta `compra` o sube hasta `venta`; len(H) + 1 si nunca ocurre."""
    out = np.full(len(lado), len(H) + 1, np.int64)
    for j in range(len(lado)):
        for i in range(i1[j] + 1, len(H)):
            if (lado[j] > 0 and L[i] <= compra[j]) or (lado[j] < 0 and H[i] >= venta[j]):
                out[j] = i
                break
    return out


@njit(cache=True)
def en_zona(s, x, sw, ext, tramo, zl, zlo, zhi, zk, zinv, zuso):
    """1 si el extremo cae en una zona del mismo lado, conocida antes del barrido, no invalidada y sin usar antes del tramo que llegó a ella."""
    out = np.zeros(len(s), np.int8)
    a = 0
    for q in np.argsort(sw):
        while a < len(zk) and zinv[a] < sw[q] - 1440 * 30:
            a += 1
        for j in range(a, len(zk)):
            if zk[j] >= sw[q]:
                break
            if zl[j] == s[q] and zinv[j] > ext[q] and zlo[j] <= x[q] <= zhi[j] and zuso[j] >= tramo[q]:
                out[q] = 1
                break
    return out


@njit(cache=True)
def divergencia(s, nivel_i, sw, i, H, L):
    """SMT: 1 si el otro mercado no superó su propio extremo cuando este barrió el suyo, 0 si también lo hizo, -1 sin datos.
    Compara el extremo del otro alrededor del nivel (20 minutos antes a 15 después) con el del barrido (15 minutos antes hasta la señal).
    """
    out = np.full(len(s), -1, np.int8)
    for q in range(len(s)):
        Y = L if s[q] > 0 else -H
        a = Y[max(nivel_i[q] - 20, 0) : nivel_i[q] + 16]
        b = Y[max(sw[q] - 15, 0) : i[q] + 1]
        if np.isnan(a).mean() > 0.5 or np.isnan(b).mean() > 0.5:
            continue
        out[q] = np.nanmin(b) > np.nanmin(a)
    return out


TF = {"D": 1440, "4H": 240, "1H": 60, "15M": 15}


class Contexto:
    def __init__(c, d, gmin):
        c.d = d
        c.tf = {}
        c.zonas = {}
        for m in TF.values():
            b = d.tf(m)
            t = estructura(b["H"], b["L"], b["C"])
            c.tf[m] = (b, t)
            I = np.r_[b["i1"], d.n + 1]
            la, lo, hi, k0, k1 = fvgs(b["H"], b["L"], b["C"], gmin)
            if m < 1440:  # un hueco de fin de semana o feriado no es un FVG
                q = (d.tl[b["i0"]] - d.apertura) // m
                junto = q[k0] - q[k0 - 2] == 2
                la, lo, hi, k0, k1 = la[junto], lo[junto], hi[junto], k0[junto], k1[junto]
            zk = I[k0]
            c.zonas["FVG", m] = (
                la,
                lo,
                hi,
                zk,
                I[np.minimum(k1, len(b["i1"]))],
                primer_uso(d.H, d.L, zk, la, lo, hi),
            )  # un FVG sirve hasta que se llena
            if m < 1440:
                la, lo, hi, k0, k1 = order_blocks(b["O"], b["H"], b["L"], b["C"], t[1], t[4], gmin)
                zk = I[k0]
                c.zonas["OB", m] = (
                    la,
                    lo,
                    hi,
                    zk,
                    np.full(len(zk), d.n + 1),
                    primer_uso(d.H, d.L, zk, la, hi, lo),
                )  # un order block, hasta el primer toque

    def tendencia(c, nombre, i):
        """Tendencia (+1, -1, 0) según la última vela cerrada en el minuto i."""
        b, t = c.tf[TF[nombre]]
        k = np.searchsorted(b["i1"], i, side="right") - 1
        return np.where(k >= 0, t[0][k], 0)

    def mitad_correcta(c, nombre, i, s, precio):
        """`precio` en descuento para comprar o en premium para vender, según el rango vigente de esa temporalidad."""
        b, t = c.tf[TF[nombre]]
        k = np.maximum(np.searchsorted(b["i1"], i, side="right") - 1, 0)
        lo, hi = np.minimum(t[2][k], t[3][k]), np.maximum(t[2][k], t[3][k])
        with np.errstate(invalid="ignore", divide="ignore"):
            pos = (precio - lo) / (hi - lo)
        return np.where(s > 0, pos < 0.5, pos > 0.5)

    def smt(c, otro, s, nivel_i, sw, i):
        """otro: velas M1 del mercado correlacionado."""
        d = c.d
        H = np.full(d.n, np.nan)
        L = H.copy()
        _, a, b = np.intersect1d(d.t, otro.t, return_indices=True)
        H[a] = otro.H[b]
        L[a] = otro.L[b]
        return divergencia(s, nivel_i, sw, i, H, L)

    def poi(c, s, ext, sw, tramo, temporalidades=("D", "4H", "1H", "15M")):
        x = np.where(s > 0, c.d.L[ext], c.d.H[ext])
        r = np.zeros(len(s), np.int8)
        for (cl, m), z in c.zonas.items():
            if m in [TF[k] for k in temporalidades]:
                r |= en_zona(s, x, sw, ext, tramo, z[0].astype(np.int64), z[1], z[2], z[3], z[4], z[5])
        return r.astype(bool)
