"""Velas de 1 minuto y construcción de temporalidades. Horas en Nueva York.

Formato .npz: t (minuto de época UTC), tl (minuto local de Nueva York), bid[n,4] y ask[n,4] en orden O, H, L, C.
Opcional: precio[n], el cierre sin ajustar por cambios de contrato, para calcular costos en futuros. `datos.py` lo genera a partir de CSV.
"""

import numpy as np


class M1:
    def __init__(s, ruta, apertura, desde=None, hasta=None):
        z = np.load(ruta)
        t, tl = z["t"].astype(np.int64), z["tl"].astype(np.int64)
        bid, ask = z["bid"].astype(np.float64), z["ask"].astype(np.float64)
        m = np.ones(len(t), bool)
        if desde:
            m &= tl >= np.datetime64(desde, "m").astype("int64")
        if hasta:
            m &= tl < np.datetime64(hasta, "m").astype("int64")
        s.cargar(t[m], tl[m], bid[m], ask[m], apertura, z["precio"].astype(np.float64)[m] if "precio" in z else None)

    @classmethod
    def de_matrices(cls, t, tl, bid, ask, apertura):
        s = cls.__new__(cls)
        s.cargar(
            np.asarray(t, np.int64),
            np.asarray(tl, np.int64),
            np.asarray(bid, np.float64),
            np.asarray(ask, np.float64),
            apertura,
        )
        return s

    def cargar(s, t, tl, bid, ask, apertura, precio=None):
        s.t, s.tl, s.apertura, s.n = t, tl, apertura, len(t)
        s.precio = bid[:, 3].copy() if precio is None else precio
        s.log = False
        s.O, s.H, s.L, s.C = (np.ascontiguousarray(bid[:, k]) for k in range(4))
        s.AO, s.AH, s.AL, s.AC = (np.ascontiguousarray(ask[:, k]) for k in range(4))
        s.mi = (tl % 1440).astype(np.int64)  # minuto del día en Nueva York
        s.dia = (tl - apertura) // 1440 + 1  # día operativo, con la fecha de su cierre
        s.dow = (s.dia + 3) % 7  # 0 lunes ... 6 domingo

    def tf(s, minutos):
        """Velas de `minutos` alineadas a la apertura diaria. i0 e i1: primer y último minuto de cada una."""
        k = (s.tl - s.apertura) // minutos
        ini = np.flatnonzero(np.r_[True, k[1:] != k[:-1]])
        fin = np.r_[ini[1:] - 1, s.n - 1]
        return dict(
            O=s.O[ini],
            H=np.maximum.reduceat(s.H, ini),
            L=np.minimum.reduceat(s.L, ini),
            C=s.C[fin],
            i0=ini.astype(np.int64),
            i1=fin.astype(np.int64),
            min=minutos,
        )

    def sin_spread(s):
        """Copia con ask igual a bid, para medir la señal antes de costos."""
        b = np.column_stack([s.O, s.H, s.L, s.C])
        r = M1.de_matrices(s.t, s.tl, b, b.copy(), s.apertura)
        r.precio, r.log = s.precio, s.log
        return r

    def en_puntos_basicos(s):
        """Copia en 10 000 × ln(precio). Las distancias quedan en proporción al precio: sirve para series de muchos años en índices y materias primas."""
        f = lambda *x: 1e4 * np.log(np.column_stack(x))
        r = M1.de_matrices(s.t, s.tl, f(s.O, s.H, s.L, s.C), f(s.AO, s.AH, s.AL, s.AC), s.apertura)
        r.precio, r.log = s.precio, True
        return r
