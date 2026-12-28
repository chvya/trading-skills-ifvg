"""Reglas comunes de la prueba: costos, noticias, simulación de cada operación y límites del día."""

import os
import numpy as np, pandas as pd
from numba import njit
from motor import senales

CALENDARIO = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..",
    "plugins",
    "trading-ifvg",
    "skills",
    "noticias-alto-impacto",
    "assets",
    "noticias-usa.csv",
)  # CPI, PPI, NFP y FOMC, en hora de Nueva York


@njit(cache=True)
def recorrer(BO, BH, BL, BC, AO, AH, AL, AC, i, fin, s, e, S, TP, be, com):
    """Resultado de cada operación en R (con comisión), minuto de salida y motivo: 0 stop, 1 objetivo, 2 cierre horario."""
    n = len(i)
    R = np.full(n, np.nan)
    X = np.zeros(n, np.int64)
    K = np.zeros(n, np.int64)
    for k in range(n):
        if np.isnan(TP[k]) or fin[k] <= i[k] or s[k] * (e[k] - S[k]) <= 1e-9:
            continue
        R[k], X[k], K[k] = senales.simular(
            BO, BH, BL, BC, AO, AH, AL, AC, i[k] + 1, fin[k], s[k], e[k], S[k], TP[k], be
        )
        R[k] -= com[k] / abs(e[k] - S[k])
    return R, X, K


@njit(cache=True)
def _dia(dia, i, x, R, max_perdidas, parar):
    ok = np.zeros(len(R), np.bool_)
    D = -1
    libre = -1
    p = 0
    fin = False
    for q in range(len(R)):
        if dia[q] != D:
            D = dia[q]
            p = 0
            fin = False
            libre = -1
        if fin or i[q] < libre:
            continue
        ok[q] = True
        libre = x[q]
        if R[q] > 0:
            fin = parar
        else:
            p += 1
            if p >= max_perdidas:
                fin = True
    return ok


def jornada(t, max_perdidas=2, parar=True):
    """Una posición a la vez. El día termina al ganar o con dos pérdidas."""
    t = t.sort_values(["dia", "i"]).reset_index(drop=True)
    if not len(t):
        return t
    ok = _dia(t.dia.values.astype(np.int64), t.i.values, t.x.values, t.R.values, max_perdidas, parar)
    return t[ok].reset_index(drop=True)


def minutos(h):
    return int(h[:2]) * 60 + int(h[3:])


def leer_noticias(ruta=CALENDARIO):
    """Minutos de Nueva York de cada publicación. CSV con encabezado; la primera columna es la fecha y hora."""
    t = pd.read_csv(ruta)
    return np.unique(pd.to_datetime(t.iloc[:, 0]).values.astype("datetime64[m]").astype("int64"))


def pendiente(ahora, noticias):
    """Verdadero si después de `ahora` queda una publicación en el mismo día calendario de Nueva York."""
    k = np.searchsorted(noticias, ahora, side="right")
    hay = k < len(noticias)
    sig = noticias[np.minimum(k, len(noticias) - 1)]
    return hay & (sig // 1440 == ahora // 1440)
