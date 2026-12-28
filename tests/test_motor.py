"""Pruebas del motor de backtest: definiciones, simulación y ausencia de información futura."""

import unittest
import numpy as np
from comun import cargar, paseo
from motor import senales
from motor.contexto import Contexto, divergencia, primer_uso
from motor.estructura import estructura, fvgs, swings
from motor.velas import M1
import escalera, reglas

LONDRES = (("02:00", "05:00"),)


def operar(d, tfs=(1, 2, 3, 5), peldano="P0"):
    t = escalera.candidatos(d, None, LONDRES, tfs, com=0.0)
    return reglas.jornada(t[escalera.peldanos(t)[peldano]]) if len(t) else t


def cerradas(filas):
    x = np.array(filas, float)
    return x[:, 0], x[:, 1], x[:, 2]


class Definiciones(unittest.TestCase):
    def test_bos_exige_cierre(self):
        # máximo de swing en 10: la mecha a 11 no rompe y pasa a ser el nuevo máximo; el cierre en 11,2 sí rompe
        H, L, C = cerradas([(8, 7, 7.5), (10, 8, 9), (9, 8.2, 8.5), (11, 8.4, 9.5), (9.6, 9, 9.2), (11.4, 9.1, 11.2)])
        T, ev, *_ = estructura(H, L, C)
        self.assertEqual(list(ev[:5]), [0] * 5)
        self.assertGreater(ev[5], 0)
        self.assertEqual(T[5], 1)

    def test_choch_en_el_nivel_que_genero_el_ultimo_maximo(self):
        H, L, C = cerradas(
            [
                (2, 1, 1.5),
                (5, 1.2, 4),
                (4, 2, 3),
                (3.5, 2.5, 3),
                (7, 3, 6.5),
                (6, 5, 5.5),
                (5.6, 4.5, 4.6),
                (9, 4.8, 8.5),
                (8, 7, 7.2),
                (7.1, 4.4, 4.7),
                (4.6, 4, 4.2),
            ]
        )
        T, ev, prot, *_ = estructura(H, L, C)
        self.assertEqual(ev[7], 1)
        self.assertEqual(prot[7], 4.5)
        self.assertEqual(ev[9], 0, "la mecha bajo 4.5 no cambia la tendencia")
        self.assertEqual(ev[10], -2)
        self.assertEqual(T[10], -1)

    def test_swing_de_tres_velas(self):
        a, b = swings(np.array([1, 3, 2, 2, 5, 4.0]), np.array([0, 2, 1, 1.5, 3, 2.0]))
        self.assertEqual(list(np.flatnonzero(a)), [1, 4])
        self.assertEqual(list(np.flatnonzero(b)), [2])

    def test_fvg_e_inversion_por_cierre(self):
        H, L, C = cerradas([(10, 9, 9.5), (12, 9.8, 11.8), (13, 11, 12.5), (12.6, 9.5, 11), (11, 9, 9.8)])
        s, lo, hi, k0, k1 = fvgs(H, L, C, 0.1)
        self.assertEqual((s[0], lo[0], hi[0], k0[0]), (1, 10, 11, 2))
        self.assertEqual(k1[0], 4, "solo el cierre bajo 10 invalida")


class Simulacion(unittest.TestCase):
    def corre(self, velas, s, e, S, TP, be=0.0):
        x = np.array(velas, float)
        O, H, L, C = (np.ascontiguousarray(x[:, k]) for k in range(4))
        return senales.simular(O, H, L, C, O, H, L, C, 0, len(x) - 1, s, e, S, TP, be)

    def test_mismo_minuto_cuenta_stop(self):
        self.assertEqual(self.corre([(10, 13, 8, 11)], 1, 10, 9, 12)[0], -1)

    def test_objetivo(self):
        self.assertEqual(self.corre([(10, 10.5, 9.5, 10), (10, 12, 9.8, 11)], 1, 10, 9, 12), (2.0, 1, 1))

    def test_venta(self):
        self.assertEqual(self.corre([(10, 10.5, 9.5, 10), (10, 10.2, 8, 9)], -1, 10, 11, 8), (2.0, 1, 1))

    def test_salto_paga_peor_que_el_stop(self):
        self.assertEqual(self.corre([(10, 10.5, 9.5, 10), (8, 8.5, 7.5, 8)], 1, 10, 9, 12)[0], -2)

    def test_equilibrio(self):
        self.assertEqual(self.corre([(10, 11.2, 9.5, 11), (11, 11.1, 9.9, 10)], 1, 10, 9, 13, 1.0)[::2], (0.0, 3))

    def test_cierre_horario(self):
        self.assertAlmostEqual(self.corre([(10, 10.5, 9.5, 10.4)], 1, 10, 9, 12)[0], 0.4)


class Secuencia(unittest.TestCase):
    """Caso armado: mínimo de 15M en 1,0990, barrido a las 2:30 y un FVG bajista de 1M en la caída."""

    def datos(self, doble=False, cierra=True):
        ini = np.datetime64("2024-01-07T17:00", "m").astype("int64")
        n = 3 * 1440
        t = ini + np.arange(n)
        P = np.tile([1.1000, 1.1001, 1.0999, 1.1000], (n, 1))
        i0 = 2 * 1440 - 1440 + 540  # 2:00 del segundo día

        def pon(k, o, h, l, c):
            P[k] = (o, h, l, c)

        a = i0 - 120
        pon(a, 1.1000, 1.1001, 1.0990, 1.1000)  # swing de 15M a barrer, a las 0:00
        pon(i0 - 60, 1.1000, 1.1030, 1.0999, 1.1000)  # máximo de 15M: objetivo
        b = i0 + 30
        pon(b, 1.1000, 1.1001, 1.0997, 1.0997)
        pon(b + 1, 1.0997, 1.0999, 1.0991, 1.0991)
        pon(b + 2, 1.0991, 1.0994, 1.0987, 1.0988)  # FVG entre 1,0994 y 1,0997
        if doble:
            pon(b + 3, 1.0988, 1.0989, 1.0983, 1.0984)
            u = b + 4  # segundo FVG pegado: 1,0989 a 1,0991
        else:
            u = b + 3
        for k in range(u, n):
            pon(k, 1.0989, 1.0992, 1.0988, 1.0990) if k < u + 5 else pon(k, 1.0999, 1.1000, 1.0998, 1.0999)
        pon(u + 5, 1.0990, 1.0999, 1.0989, 1.0998 if cierra else 1.0996)
        if not cierra:
            for k in range(u + 6, n):
                pon(k, 1.0993, 1.0994, 1.0992, 1.0993)
        return M1.de_matrices(t, t, P, P, 1020), u + 5

    def senal(self, d, tfs=(1,)):
        return operar(d, tfs)

    def test_compra_tras_barrido_e_inversion(self):
        d, k = self.datos()
        t = self.senal(d)
        self.assertEqual(len(t), 1)
        x = t.iloc[0]
        self.assertEqual((x.s, x.i), (1, k))
        self.assertAlmostEqual(x.nivel, 1.0990, 5)
        self.assertAlmostEqual(x.extremo, 1.0987, 5)
        self.assertAlmostEqual(x.fvg_a, 1.0997, 5)
        self.assertAlmostEqual(x.stop, 1.0987, 5)
        self.assertAlmostEqual(x.e, d.O[k + 1], 9)
        self.assertAlmostEqual(x.objetivo, x.e + 2 * x.riesgo, 9, "la liquidez paga más de 1:2, se cierra en 1:2")

    def test_sin_cierre_no_hay_entrada(self):
        d, _ = self.datos(cierra=False)
        self.assertEqual(len(self.senal(d)), 0)

    def test_fvg_doble_invalida_la_temporalidad(self):
        d, _ = self.datos(doble=True)
        self.assertEqual(len(self.senal(d)), 0)


class SinFuturo(unittest.TestCase):
    def test_truncar_no_cambia_lo_ya_visto(self):
        t, tl, P = paseo(30, 5)
        T = operar(M1.de_matrices(t, tl, P, P, 1020))
        self.assertGreater(len(T), 15)
        campos = (
            "i s e stop objetivo nivel t_D cierre_ayer t_4H t_1H t_15M poi mitad nymo_ok liq_relevante camino_libre"
        )
        for q in (0.4, 0.6, 0.8):
            c = int(T.i.quantile(q)) + 2
            U = operar(M1.de_matrices(t[:c], tl[:c], P[:c], P[:c], 1020))
            A = T[T.i <= U.i.max()][campos.split()].reset_index(drop=True)
            self.assertGreater(len(U), 3)
            self.assertTrue(np.allclose(A.values.astype(float), U[campos.split()].values.astype(float)))

    def test_espejo(self):
        t, tl, P = paseo(30, 9)
        Q = 2.2 - P[:, [0, 2, 1, 3]]
        a = operar(M1.de_matrices(t, tl, P, P, 1020))
        b = operar(M1.de_matrices(t, tl, Q, Q, 1020))
        self.assertGreater(len(a), 15)
        self.assertGreater(
            len(set(zip(a.i, a.s)) & set(zip(b.i, -b.s))) / len(a), 0.97
        )  # los empates de precio pueden redondear distinto

    def test_reglas_del_dia(self):
        t, tl, P = paseo(40, 3)
        T = operar(M1.de_matrices(t, tl, P, P, 1020))
        for _, g in T.groupby("dia"):
            self.assertLessEqual((g.R <= 0).sum(), 2)
            self.assertTrue((g.R.values[:-1] <= 0).all())
            self.assertTrue((g.i.values[1:] >= g.x.values[:-1]).all())
        m = tl[T.i.values] % 1440
        self.assertTrue(((m >= 120) & (m < 300)).all())

    def test_azar_sin_ventaja(self):
        R = np.concatenate(
            [
                operar(M1.de_matrices(*(lambda x: (x[0], x[1], x[2], x[2]))(paseo(120, k)), 1020)).R.values
                for k in range(6)
            ]
        )
        e = R.std() / len(R) ** 0.5
        self.assertGreater(len(R), 400)
        self.assertLess(abs(R.mean()), 3 * e, "en un paseo aleatorio sin costos el resultado debe rondar cero")

    def test_cada_peldano_pide_mas_que_el_anterior(self):
        t, tl, P = paseo(60, 2)
        q = escalera.candidatos(M1.de_matrices(t, tl, P, P, 1020), None, LONDRES, (1, 2, 3, 5), com=0.0)
        p = list(escalera.peldanos(q).values())
        for a, b in zip(p, p[1:]):
            self.assertTrue((a | ~b).all())
        self.assertGreater(p[1].sum(), 0)
        self.assertLess(p[1].sum(), p[0].sum())


class Confluencias(unittest.TestCase):
    def test_uso_de_una_zona(self):
        """Zona de compra de 10 a 12 que se conoce en el minuto 0. El order block se gasta al tocar 12; el FVG, al llenar hasta 10."""
        H, L = np.array([15, 15, 14, 14, 13.0]), np.array([14, 13, 11, 12, 9.0])
        z = lambda compra, venta: int(
            primer_uso(H, L, np.array([0]), np.array([1]), np.array([compra]), np.array([venta]))[0]
        )
        self.assertEqual(z(12.0, 10.0), 2)
        self.assertEqual(z(10.0, 12.0), 4)
        self.assertEqual(z(8.0, 12.0), len(H) + 1, "nunca se usó")

    def test_una_zona_vieja_y_usada_no_cuenta(self):
        """El uso se busca en toda la historia, no solo en las primeras semanas."""
        n = 200_000
        H, L = np.full(n, 15.0), np.full(n, 14.0)
        L[150_000] = 11.0
        self.assertEqual(
            int(primer_uso(H, L, np.array([0]), np.array([1]), np.array([12.0]), np.array([10.0]))[0]), 150_000
        )

    def test_noticia_pendiente(self):
        m = lambda x: int(np.datetime64(x, "m").astype("int64"))
        N = np.array([m("2025-03-12T08:30"), m("2025-03-13T08:30")])
        q = reglas.pendiente(
            np.array(
                [
                    m(x)
                    for x in (
                        "2025-03-12T03:00",
                        "2025-03-12T08:30",
                        "2025-03-12T20:15",
                        "2025-03-13T09:00",
                        "2025-03-14T03:00",
                    )
                ]
            ),
            N,
        )
        self.assertEqual(q.tolist(), [True, False, False, False, False])

    def test_calendario(self):
        N = reglas.leer_noticias()
        self.assertGreater(len(N), 700)
        self.assertTrue((np.diff(N) > 0).all())
        a = np.unique(N.astype("datetime64[m]").astype("datetime64[Y]").astype(int) + 1970, return_counts=True)
        self.assertEqual(int(a[0][0]), 2010)
        self.assertTrue((a[1][:-1] >= 38).all())

    def test_smt(self):
        """El propio pierde su mínimo en el minuto 60. Si el otro conserva el suyo hay divergencia."""
        H = np.full(100, 11.0)
        L = np.full(100, 10.0)
        L[20] = 9.0
        a = L.copy()
        a[60] = 8.5
        f = lambda x: int(divergencia(np.array([1]), np.array([20]), np.array([60]), np.array([65]), H, x)[0])
        self.assertEqual(f(L), 1)
        self.assertEqual(f(a), 0)
        self.assertEqual(f(np.full(100, np.nan)), -1)

    def test_hueco_de_fin_de_semana_no_es_fvg(self):
        """Tres semanas planas; el lunes abre más arriba. Entre el viernes y el domingo queda un hueco, no un FVG."""
        t, tl, P = paseo(26, 8, paso=0.00002)
        dia = (tl - 1020) // 1440
        abierto = (dia + 4) % 7 < 5  # de domingo 17:00 a viernes 17:00
        P[tl >= tl[0] + 14 * 1440] += 0.0100
        d = M1.de_matrices(t[abierto], tl[abierto], P[abierto], P[abierto], 1020)
        b = d.tf(240)
        crudos = fvgs(b["H"], b["L"], b["C"], 3e-5)
        grande = lambda lo, hi: (np.asarray(hi) - np.asarray(lo) > 0.005).sum()
        self.assertGreater(grande(crudos[1], crudos[2]), 0)
        z = Contexto(d, 3e-5).zonas["FVG", 240]
        self.assertEqual(grande(z[1], z[2]), 0)
        det = cargar("analizar-mercado", "detectar")
        e = det.Datos([int(x) for x in d.tl], *(x.tolist() for x in (d.O, d.H, d.L, d.C)), 1020)
        self.assertFalse([f for f in det.Lectura(e, 240, 3e-5).F if f[2] - f[1] > 0.005])


class DetectorIgualAlMotor(unittest.TestCase):
    def test_mismas_senales_y_condiciones(self):
        """El detector de las skills y el motor de la prueba leen lo mismo en cada señal, condición por condición."""
        det = cargar("analizar-mercado", "detectar")
        t, tl, P = paseo(45, 11)
        Q = np.round(P + 0.15 + np.cumsum(np.random.default_rng(5).normal(0, 0.00002, len(P)))[:, None], 5)
        d, g = M1.de_matrices(t, tl, P, P, 1020), M1.de_matrices(t, tl, Q, Q, 1020)
        q = escalera.candidatos(d, g, (("02:00", "05:00"),), (1, 2, 3, 5), com=0.0)
        si = lambda x: None if x is None else bool(x)
        A = {
            (int(r.i), int(r.s)): (
                round(r.stop, 5),
                round(r.nivel, 5),
                None if np.isnan(r.objetivo) else round(r.objetivo, 5),
                r.t_D == 1,
                r.cierre_ayer >= 0,
                r.t_4H == 1,
                r.t_1H == 1,
                r.t_15M == 1,
                bool(r.poi),
                bool(r.mitad),
                {1: True, 0: False, -1: None}[r.smt],
                bool(r.nymo_ok),
                None if np.isnan(r.objetivo) else bool(r.camino_libre),
            )
            for r in q.itertuples()
            if r.dia >= d.dia[0] + 12
        }
        e, o = (det.Datos([int(x) for x in tl], *(X[:, k].tolist() for k in range(4)), 1020) for X in (P, Q))
        B = {}
        for D in sorted(set(e.dia))[12:]:
            k = max(i for i in range(e.n) if e.dia[i] == D and e.mi[i] < 300)
            tope = e.T[k] + 1
            r = det.analizar(e.cortar(tope), "EURUSD", "londres", tfs=(1, 2, 3, 5), otro=o.cortar(tope))
            for c in r["ifvg_confirmados"]:
                m = det.minuto(c["hora_senal"]) - 1
                x = c["condiciones"]
                B[int(np.searchsorted(tl, m)), 1 if c["lado"] == "compra" else -1] = (
                    c["stop"],
                    c["nivel_barrido"],
                    c["objetivo"],
                    *(si(x[y]) for y in ("D", "ayer", "H4", "H1", "M15")),
                    bool(x["poi"]),
                    bool(x["mitad"]),
                    si(x["smt"]),
                    si(x["nymo"]),
                    si(x["camino_libre"]),
                )
        self.assertGreater(len(A), 40)
        self.assertEqual(A, B)
        for k in range(3, 12):  # cada condición aparece cumplida y sin cumplir
            with self.subTest(condicion=k):
                self.assertTrue({True, False} <= {x[k] for x in A.values()})


if __name__ == "__main__":
    unittest.main()
