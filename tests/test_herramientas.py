"""Pruebas de las calculadoras, la bitácora, el detector y el conversor de datos."""

import csv, json, os, tempfile, unittest
from argparse import Namespace
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from comun import cargar, paseo

cal, sim, bit, det = (
    cargar("tamano-posicion", "calcular"),
    cargar("cuentas-fondeo", "simular_prueba"),
    cargar("cerrar-dia", "bitacora"),
    cargar("analizar-mercado", "detectar"),
)


class Tamano(unittest.TestCase):
    def test_eurusd(self):
        r = cal.calcular("EUR/USD", 50000, 0.5, 1.08583, 1.08663, 1.08470)
        self.assertEqual((r["lado"], r["tamano"], r["distancia_al_stop"], r["RR"]), ("venta", 3.12, 8.0, 1.41))
        self.assertLessEqual(r["riesgo_real_usd"], 250)

    def test_mnq(self):
        r = cal.calcular("MNQ", 50000, 0.5, 17832, 17846.25, 17802.25)
        self.assertEqual(r["tamano"], 8)
        self.assertAlmostEqual(r["riesgo_real_usd"], 8 * 14.25 * 2)

    def test_yen(self):
        for k in (None, 1 / 150):
            self.assertEqual(cal.calcular("USDJPY", 10000, 0.5, 150, 149.8, cotizacion_usd=k)["tamano"], 0.37)

    def test_cruces_piden_la_cotizacion(self):
        self.assertRaisesRegex(ValueError, "cotizacion-usd", cal.calcular, "EURGBP", 10000, 0.5, 0.84, 0.842)
        self.assertEqual(cal.calcular("EURGBP", 10000, 0.5, 0.84, 0.842, cotizacion_usd=1.25)["tamano"], 0.2)

    def test_oro(self):
        self.assertEqual(cal.calcular("XAUUSD", 10000, 0.5, 2650, 2645)["tamano"], 0.1)
        self.assertEqual(cal.calcular("MGC", 50000, 0.5, 2650, 2645)["tamano"], 5)
        self.assertEqual(cal.calcular("GC", 50000, 0.5, 2650, 2648)["tamano"], 1)

    def test_spread_en_precio_se_rechaza(self):
        self.assertRaisesRegex(ValueError, "pips", cal.calcular, "EURUSD", 50000, 0.5, 1.1, 1.099, spread=0.00009)

    def test_otro_instrumento(self):
        self.assertRaisesRegex(ValueError, "valor-punto", cal.calcular, "US100", 10000, 0.5, 17832, 17854)
        self.assertEqual(cal.calcular("US100", 10000, 0.5, 17832, 17852, valor_punto=1)["tamano"], 2.5)

    def test_costos_reducen_el_tamano(self):
        self.assertLess(
            cal.calcular("EURUSD", 50000, 0.5, 1.1, 1.099, spread=0.3, comision=6)["tamano"],
            cal.calcular("EURUSD", 50000, 0.5, 1.1, 1.099)["tamano"],
        )

    def test_contrato_demasiado_grande(self):
        self.assertIn("mínimo supera", cal.calcular("NQ", 10000, 0.5, 17832, 17846.25)["avisos"][0])

    def test_errores(self):
        for a in ((10000, 0.5, 1.1, 1.1), (10000, 0, 1.1, 1.09), (10000, 0.5, 1.1, 1.09, 1.08)):
            self.assertRaises(ValueError, cal.calcular, "EURUSD", *a)


class Fondeo(unittest.TestCase):
    def test_monotono_y_acotado(self):
        a, b = (sim.simular(p, 1.5, 0.5, 6, 4, pruebas=3000) for p in (40, 60))
        self.assertLess(a["aprueba_pct"], b["aprueba_pct"])
        self.assertEqual(a["perdidas_seguidas_que_soporta"], 8)
        self.assertAlmostEqual(a["esperanza_por_operacion_R"], 0)

    def test_dos_fases(self):
        k = dict(acierto=45, rr=1.5, riesgo=0.5, limite=4, pruebas=3000)
        r = sim.fases([8, 5], **k)
        a, b = (f["aprueba_pct"] for f in r["fases"])
        self.assertAlmostEqual(r["aprueba_todo_pct"], a * b / 100, delta=0.1)
        self.assertLess(a, b)
        self.assertIn("aprueba_pct", sim.fases([6], **k))


class Bitacora(unittest.TestCase):
    def test_ciclo(self):
        with tempfile.TemporaryDirectory() as c:
            f = os.path.join(c, "b.csv")
            op = lambda fecha, r, lado="compra", riesgo="0.5": Namespace(
                archivo=f, fecha=fecha, activo="EURUSD", lado=lado, r=r, riesgo=riesgo, plan="si", nota="A"
            )
            for x in (
                ("2026-08-13 02:37", 1.8),
                ("2026-08-14 03:00", -1.1),
                ("2026-08-14 03:20", -1.0),
                ("2026-08-14 04:20", -1.0),
            ):
                bit.agregar(op(*x))
            bit.agregar(op("2026-08-17", None, "ninguna"))
            self.assertRaises(ValueError, bit.agregar, op("2026-08-13 02:37", 1.8))
            self.assertRaises(ValueError, bit.agregar, op("ayer", 1.0))
            r = bit.resumen(Namespace(archivo=f, desde=None, hasta=None))
            self.assertEqual(
                (r["operaciones"], r["dias_sin_operar"], r["mayor_racha_perdedora"], r["caida_maxima_R"]),
                (4, 1, 3, 3.1),
            )
            self.assertAlmostEqual(r["R_total"], -1.3)
            self.assertIn("muestra demasiado chica", r["conclusion"])
            self.assertEqual(len(r["fuera_del_plan"]), 1)

    def test_completar_y_dias_sin_activo(self):
        with tempfile.TemporaryDirectory() as c:
            f = os.path.join(c, "b.csv")
            bit.agregar(Namespace(archivo=f, fecha="2025-03-18", lado="ninguna", r=None, reflexion="sin barrido"))
            self.assertRaisesRegex(
                ValueError, "activo", bit.agregar, Namespace(archivo=f, fecha="2025-03-19", lado="compra", r=1.0)
            )
            bit.agregar(Namespace(archivo=f, fecha="2025-03-17 03:42", activo="EURUSD", lado="compra", r=1.65))
            bit.completar(Namespace(archivo=f, fecha="2025-03-17 03:42", activo=None, emocion="tranquilo", r=1.6))
            F = bit.leer(f)
            self.assertEqual(
                (len(F), F[1]["emocion"], F[1]["r"], F[1]["activo"], F[0]["reflexion"]),
                (2, "tranquilo", "1.6", "EURUSD", "sin barrido"),
            )
            self.assertRaises(
                ValueError, bit.completar, Namespace(archivo=f, fecha="2025-01-01", activo=None, emocion="x")
            )


class Detector(unittest.TestCase):
    def setUp(self):
        t, tl, P = paseo(12, 4)
        self.v = [int(x) for x in tl], *(P[:, k].tolist() for k in range(4))

    def test_formatos_de_fecha(self):
        ref = det._fecha("2024-02-27T08:50:00Z", None)
        for x, z in (
            ("1709023800", "UTC"),
            ("1709023800000", "UTC"),
            ("27.02.2024 08:50:00.000", "UTC"),
            ("2024.02.27 08:50", "UTC"),
            ("20240227 035000", "Etc/GMT+5"),
            ("2024-02-27 03:50", "America/New_York"),
        ):
            self.assertEqual(det._fecha(x, ZoneInfo(z)), ref, x)

    def test_orden_de_la_fecha(self):
        self.assertEqual(
            [
                det.orden_de_fecha([x])
                for x in ("27/02/2024 08:50", "02/27/2024 08:50", "05.02.2024 08:50", "2024-02-05 08:50")
            ],
            ["dm", "md", "dm", "dm"],
        )
        self.assertRaisesRegex(ValueError, "AAAA-MM-DD", det.orden_de_fecha, ["02/03/2024 08:50"])
        ref = det._fecha("2024-02-27T21:05:00Z", None)
        z = ZoneInfo("UTC")
        self.assertEqual(det._fecha("2/27/2024 9:05 PM", z, "md"), ref)
        self.assertEqual(det._fecha("27/2/2024 21:05", z, "dm"), ref)

    def test_nombres_de_ventana_zona_e_instrumento(self):
        self.assertEqual(
            [det.ventana_horaria(x) for x in ("Londres", "9:30-11:00", "Asia")],
            ["02:00-05:00", "09:30-11:00", "20:00-21:30"],
        )
        self.assertRaises(ValueError, det.ventana_horaria, "madrugada")
        self.assertEqual(str(det.zona_horaria("Nueva York")), "America/New_York")
        self.assertRaises(ValueError, det.zona_horaria, "Marte")
        self.assertEqual(
            [det.instrumento(x)[1:] for x in ("EUR/USD", "USDJPY", "MNQH2027", "NQ1!", "XAUUSD")],
            [(1020, 0.0001), (1020, 0.01), (1080, 1.0), (1080, 1.0), (1080, 1.0)],
        )

    def test_niveles_repetidos_se_unen(self):
        r = det.juntar(
            [
                (1.1, 100, "PDL", -1, None),
                (1.10002, 50, "EQL", -1, None),
                (1.1, 70, "PDH", 1, None),
                (1.2, 10, "PDL tomado", -1, 90),
            ],
            9e-5,
        )
        self.assertEqual([x[2] for x in r], ["PDL + EQL", "PDH", "PDL tomado"])
        self.assertEqual(r[0][:2], (1.1, 100), "manda el nivel más importante, con su propia mecha")

    def test_reloj(self):
        """Todo se escribe y se lee en UTC-5. En marzo Nueva York ya cambió la hora; en enero coincide."""
        m = det.minuto("2025-03-17 02:42")
        self.assertEqual(det.EPOCA + timedelta(minutes=m), datetime(2025, 3, 17, 3, 42))
        self.assertEqual((det.hora(m), det.desfase(m), det.nombre_reloj(m)), ("2025-03-17 02:42", -60, "UTC-5"))
        self.assertEqual(det.desfase(det.minuto("2025-01-17 02:42")), 0)

    def test_sesgo(self):
        """1D y 4H mandan, y la vela de ayer no puede cerrar en contra."""

        class Falsa:
            def __init__(s, lado, cierre=0):
                s.lado, s.cierre = lado, cierre

            def estado(s, t):
                return s.lado, None, None

            def cierre_previo(s, t):
                return s.cierre

        f = lambda d, h, c=0: det.sesgo({1440: Falsa(d, c), 240: Falsa(h)}, 0)[0]
        self.assertEqual([f(1, 1), f(-1, -1), f(1, 1, 1), f(-1, -1, -1)], [1, -1, 1, -1])
        self.assertEqual([f(1, -1), f(-1, 1), f(0, 1), f(1, 0), f(1, 1, -1), f(-1, -1, 1)], [0] * 6)
        self.assertEqual(det.sesgo({240: Falsa(1)}, 0)[0], 0)

    def test_nota(self):
        f = det.calificar
        self.assertEqual(
            [f([], ["4H"], True), f([], [], True), f([], ["4H"], False), f([], [], False)], ["A+", "A", "A", "B+"]
        )
        self.assertEqual(f([], ["4H"], None), "A (A+ si además hay SMT)")
        self.assertIn("No se opera", f(["4H"], ["4H"], True))

    def test_vela_abierta_no_cuenta(self):
        T, O, H, L, C = self.v
        n = 3000 - (3000 % 15) + 7
        d = det.Datos(T[:n], O[:n], H[:n], L[:n], C[:n], 1020)
        q = d.tf(15)
        self.assertLessEqual(q["i1"][-1], n - 8)
        self.assertEqual(len(q["C"]), n // 15)

    def test_hasta_corta_el_futuro(self):
        T, O, H, L, C = self.v
        d = det.Datos(T, O, H, L, C, 1020)
        tope = T[9 * 1440 + 700]
        a = det.analizar(d.cortar(tope), "EURUSD", "londres")
        k = T.index(tope)
        b = det.analizar(det.Datos(T[:k], O[:k], H[:k], L[:k], C[:k], 1020), "EURUSD", "londres")
        self.assertEqual(a, b)

    def test_informe(self):
        r = det.analizar(det.Datos(*self.v, 1020), "EURUSD", "londres")
        r.pop("_dibujos")
        json.dumps(r)
        s = det.texto(r)
        for x in ("SESGO:", "DE ARRIBA HACIA ABAJO", "1D", "4H", "PDH", "NYMO", "ENTRADAS", "Horas en UTC-5"):
            self.assertIn(x, s)
        self.assertNotIn("{", s)
        self.assertRegex(r["niveles"]["PDH"]["hora"], r"^\d{4}-\d\d-\d\d \d\d:\d\d$")

    def test_cada_linea_sale_de_la_mecha(self):
        """Los niveles y quiebres empiezan en la vela del panel cuya mecha marca ese precio."""
        T, O, H, L, C = self.v
        vistos = set()
        for corte in range(6 * 1440 + 600, len(T), 1440):
            d = det.Datos(T[:corte], O[:corte], H[:corte], L[:corte], C[:corte], 1020)
            r = det.analizar(d, "EURUSD", "londres", tfs=(1, 2, 3, 5), todas=True)
            for x in r["_dibujos"]:
                m = (1440, 240, 15, 5)[x["chartIndex"]]
                v = d.tf(m)
                rotulo = lambda i: (i + 1440 - 1020) * 60000 if m == 1440 else det.ms(i)
                vela = {rotulo(i): k for k, i in enumerate(v["ini"])}
                ts = [a["time"] for a in x["anchors"]]
                self.assertTrue(all(10**12 < q < 10**13 for q in ts))
                self.assertIn(
                    x["tool"], ("TrendLine", "Rectangle", "LongPosition", "ShortPosition", "Text", "VerticalLine")
                )
                if x["tool"] in ("Rectangle", "LongPosition", "ShortPosition"):
                    self.assertGreaterEqual(max(ts) - min(ts), 2 * m * 60000, "OpenMarket rechaza menos de dos velas")
                txt = x.get("text", "")
                if x["tool"] == "TrendLine" and txt.split(" ")[0] not in ("FVG", "OB", "50", "Protegido", "NYMO"):
                    k = vela[ts[0]]
                    p = x["anchors"][0]["price"]
                    self.assertIn(p, (round(v["H"][k], 6), round(v["L"][k], 6)), f"{txt} en el panel de {m}")
                    self.assertGreater(ts[1], ts[0])
                    vistos.add(txt.split(" ")[0])
        self.assertTrue({"BOS", "ChoCH", "BSL", "SSL", "PDH", "PDL"} <= vistos, vistos)

    def test_json_de_openmarket(self):
        with tempfile.TemporaryDirectory() as c:
            f = os.path.join(c, "v.json")
            v = [[1709023800000 + 60000 * k, 1.1, 1.2, 1.0, 1.1, 5] for k in range(5)]
            with open(f, "w") as g:
                json.dump({"summary": {"last_bar_ms": v[-1][0]}, "candles": v}, g)
            self.assertEqual(len(det.leer(f, ZoneInfo("UTC"))[0]), 4, "la vela en vivo se descarta")
            with open(f, "w") as g:
                json.dump({"summary": {"last_bar_ms": v[-1][0] + 10**9}, "candles": v}, g)
            self.assertEqual(len(det.leer(f, ZoneInfo("UTC"))[0]), 5)


class Datos(unittest.TestCase):
    def test_conversion(self):
        import datos

        with tempfile.TemporaryDirectory() as c:
            f = os.path.join(c, "x.csv")
            with open(f, "w", newline="") as g:
                w = csv.writer(g)
                w.writerow(["time", "open", "high", "low", "close"])
                [w.writerow([f"2024-07-01 {h:02d}:{m:02d}", 1.1, 1.2, 1.0, 1.1]) for h in range(3) for m in range(60)]
            z = datos.convertir([f], zona="UTC", spread=0.0001)
            self.assertEqual(len(z["t"]), 180)
            self.assertEqual(int(z["t"][0] - z["tl"][0]), 240, "en julio Nueva York está a UTC-4")
            self.assertAlmostEqual(float(z["ask"][0, 3] - z["bid"][0, 3]), 0.0001, 5)


if __name__ == "__main__":
    unittest.main()
