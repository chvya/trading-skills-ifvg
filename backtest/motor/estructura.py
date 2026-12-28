"""Estructura de mercado: swings de 3 velas, BOS y ChoCH con cierre de cuerpo, FVG y order blocks.
Todo valor queda disponible solo al CIERRE de la vela que lo genera."""

import numpy as np
from numba import njit


@njit(cache=True)
def swings(H, L):
    """Swing de 3 velas: maximo mayor que la anterior y la siguiente. Se confirma al cerrar la siguiente."""
    n = len(H)
    sh = np.zeros(n, np.bool_)
    sl = np.zeros(n, np.bool_)
    for i in range(1, n - 1):
        sh[i] = H[i] > H[i - 1] and H[i] >= H[i + 1]
        sl[i] = L[i] < L[i - 1] and L[i] <= L[i + 1]
    return sh, sl


@njit(cache=True)
def desde(H, L, C, k, s):
    """Primera vela del retroceso tras romper el swing k. Si esa vela cerró en contra (mitad opuesta al swing), su otro extremo ya es parte del retroceso."""
    return k if (s > 0 and C[k] - L[k] < H[k] - C[k]) or (s < 0 and H[k] - C[k] < C[k] - L[k]) else k + 1


@njit(cache=True)
def estructura(H, L, C):
    """Estado tras el cierre de cada vela.
    tend  +1 alcista, -1 bajista, 0 sin definir
    ev    +1/-1 BOS (continuidad), +2/-2 ChoCH (cambio de caracter)
    prot  nivel protegido: el minimo que genero el ultimo maximo mas alto (o el maximo que genero el ultimo minimo)
    ext   extremo vigente del rango (maximo desde prot en alcista, minimo en bajista)
    ip    vela donde esta el nivel protegido"""
    n = len(H)
    tend = np.zeros(n, np.int8)
    ev = np.zeros(n, np.int8)
    prot = np.full(n, np.nan)
    ext = np.full(n, np.nan)
    ipo = np.full(n, -1, np.int64)
    T = 0
    P = np.nan
    ip = 0
    ref = np.nan
    ir = 0
    X = np.nan
    ix = 0  # estado con tendencia
    a = np.nan
    ia = 0
    b = np.nan
    ib = 0  # ultimo swing alto y bajo sin tendencia
    for i in range(n):
        e = 0
        if i >= 2:
            ph = H[i - 1] > H[i - 2] and H[i - 1] >= H[i]
            pl = L[i - 1] < L[i - 2] and L[i - 1] <= L[i]
            if T == 0:
                if ph:
                    a = H[i - 1]
                    ia = i - 1
                if pl:
                    b = L[i - 1]
                    ib = i - 1
            elif T == 1 and ph and i - 1 > ip and (np.isnan(ref) or H[i - 1] > ref):
                ref = H[i - 1]
                ir = i - 1
            elif T == -1 and pl and i - 1 > ip and (np.isnan(ref) or L[i - 1] < ref):
                ref = L[i - 1]
                ir = i - 1
        if T == 0:
            if not np.isnan(a) and C[i] > a:
                m = desde(H, L, C, ia, 1)
                m = m + int(np.argmin(L[m : i + 1]))
                T = 1
                P = L[m]
                ip = m
                e = 2
            elif not np.isnan(b) and C[i] < b:
                m = desde(H, L, C, ib, -1)
                m = m + int(np.argmax(H[m : i + 1]))
                T = -1
                P = H[m]
                ip = m
                e = -2
            if T != 0:
                ref = np.nan
                ix = ip + int(np.argmax(H[ip : i + 1]) if T == 1 else np.argmin(L[ip : i + 1]))
                X = H[ix] if T == 1 else L[ix]
        elif T == 1:
            if H[i] > X:
                X = H[i]
                ix = i
            if C[i] < P:  # ChoCH: pierde el minimo que genero el ultimo maximo
                T = -1
                P = X
                ip = ix
                e = -2
                ref = np.nan
                ix = ip + int(np.argmin(L[ip : i + 1]))
                X = L[ix]
            elif not np.isnan(ref) and C[i] > ref:  # BOS de continuidad
                m = desde(H, L, C, ir, 1)
                m = m + int(np.argmin(L[m : i + 1]))
                P = L[m]
                ip = m
                e = 1
                ref = np.nan
        else:
            if L[i] < X:
                X = L[i]
                ix = i
            if C[i] > P:
                T = 1
                P = X
                ip = ix
                e = 2
                ref = np.nan
                ix = ip + int(np.argmax(H[ip : i + 1]))
                X = H[ix]
            elif not np.isnan(ref) and C[i] < ref:
                m = desde(H, L, C, ir, -1)
                m = m + int(np.argmax(H[m : i + 1]))
                P = H[m]
                ip = m
                e = -1
                ref = np.nan
        tend[i] = T
        ev[i] = e
        prot[i] = P
        ext[i] = X
        ipo[i] = ip
    return tend, ev, prot, ext, ipo


@njit(cache=True)
def fvgs(H, L, C, minimo):
    """FVG de 3 velas: lado (+1 alcista), piso, techo, vela que lo completa y vela que lo invalida (cierre de cuerpo al otro lado)."""
    n = len(H)
    la = []
    pi = []
    te = []
    k0 = []
    k1 = []
    for k in range(2, n):
        if L[k] - H[k - 2] >= minimo:
            la.append(1)
            pi.append(H[k - 2])
            te.append(L[k])
            k0.append(k)
            k1.append(n)
        elif L[k - 2] - H[k] >= minimo:
            la.append(-1)
            pi.append(H[k])
            te.append(L[k - 2])
            k0.append(k)
            k1.append(n)
    for j in range(len(la)):
        for i in range(k0[j] + 1, n):
            if (la[j] == 1 and C[i] < pi[j]) or (la[j] == -1 and C[i] > te[j]):
                k1[j] = i
                break
    return np.array(la, np.int8), np.array(pi), np.array(te), np.array(k0, np.int64), np.array(k1, np.int64)


@njit(cache=True)
def order_blocks(O, H, L, C, ev, ipo, minimo):
    """OB: ultima vela contraria antes del tramo que rompe estructura. Exige FVG en el tramo y que la vela extrema haya
    barrido a la previa. Devuelve lado, piso, techo, vela en que queda confirmado (la del BOS/ChoCH) y mitigacion (primer toque).
    """
    n = len(H)
    la = []
    pi = []
    te = []
    k0 = []
    k1 = []
    for i in range(n):
        if ev[i] == 0:
            continue
        s = 1 if ev[i] > 0 else -1
        p = ipo[i]
        if p < 1:
            continue
        q = p  # ultima vela contraria en el origen del tramo
        while q > max(p - 5, 0) and s * (C[q] - O[q]) >= 0:
            q -= 1
        hay = False
        for k in range(p + 1, i + 1):
            if k >= 2 and ((s == 1 and L[k] - H[k - 2] >= minimo) or (s == -1 and L[k - 2] - H[k] >= minimo)):
                hay = True
                break
        toma = (s == 1 and L[p] < L[p - 1]) or (s == -1 and H[p] > H[p - 1])
        if hay and toma:
            lo = min(L[q], L[p])
            hi = H[q]
            if s == -1:
                lo = L[q]
                hi = max(H[q], H[p])
            la.append(s)
            pi.append(lo)
            te.append(hi)
            k0.append(i)
            k1.append(n)
    for j in range(len(la)):
        fuera = False
        for i in range(k0[j] + 1, n):
            if (la[j] == 1 and L[i] <= te[j]) or (la[j] == -1 and H[i] >= pi[j]):
                k1[j] = i
                break
    return np.array(la, np.int8), np.array(pi), np.array(te), np.array(k0, np.int64), np.array(k1, np.int64)
