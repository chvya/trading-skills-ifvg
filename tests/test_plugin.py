"""Formato del plugin, enlaces entre skills y contenido que no debe aparecer."""

import csv, glob, hashlib, json, os, py_compile, re, unittest
from decimal import ROUND_HALF_UP, Decimal
from comun import PLUGIN, RAIZ, SKILLS

NOMBRES = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SKILLS, "*")) if os.path.isdir(p))


def LEER(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


TEXTOS = (
    [
        p
        for e in ("md", "py", "json", "csv", "txt", "yml")
        for p in glob.glob(os.path.join(RAIZ, "**", "*." + e), recursive=True)
    ]
    + glob.glob(os.path.join(RAIZ, ".claude-plugin", "*.json"))
    + glob.glob(os.path.join(PLUGIN, ".claude-plugin", "*.json"))
)
SALIDAS = {
    "bitacora.csv",
    "5m.json",
    "1h.json",
    "4h.json",
    "1d.json",
    "gbpusd_5m.json",
}  # los crea o entrega la persona
VETADAS = {
    "5d942a1d73fd8f28",
    "57d7663b957603bf",
    "025c16160bb7379d",
    "1f953288e3383968",
    "324ca5355e9d7d5f",
    "540e7c476f490c06",
}  # huellas de nombres propios: aquí no se escriben


def partes(k):
    s = LEER(os.path.join(SKILLS, k, "SKILL.md"))
    m = re.match(r"---\nname: (\S+)\ndescription: >\n((?:  .+\n)+)---\n", s)
    return s, m


class Manifiestos(unittest.TestCase):
    def test_coinciden(self):
        a = json.loads(LEER(os.path.join(RAIZ, ".claude-plugin", "marketplace.json")))
        b = json.loads(LEER(os.path.join(PLUGIN, ".claude-plugin", "plugin.json")))
        p = a["plugins"][0]
        self.assertEqual((p["name"], p["version"]), (b["name"], b["version"]))
        self.assertTrue(os.path.isdir(os.path.join(RAIZ, p["source"])))
        self.assertFalse(os.path.exists(os.path.join(PLUGIN, "bin")))
        self.assertIn(f"{len(NOMBRES)} skills", p["description"])
        self.assertIn(f"{len(NOMBRES)} skills", LEER(os.path.join(RAIZ, "README.md")))


class Skills(unittest.TestCase):
    def test_encabezado(self):
        total = 0
        for k in NOMBRES:
            with self.subTest(k):
                s, m = partes(k)
                self.assertIsNotNone(m, "encabezado mal formado")
                d = " ".join(x.strip() for x in m.group(2).split("\n")).strip()
                total += len(d)
                self.assertEqual(m.group(1), k)
                self.assertRegex(k, r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertLessEqual(len(k), 64)
                self.assertLessEqual(len(d), 300)
                self.assertIn("Usar", d)
                self.assertLess(len(s.split("\n")), 500)
        self.assertLess(total, 8000, "las descripciones juntas no deben saturar el listado de skills")

    def test_fuente(self):
        for k in set(NOMBRES) - {"convenciones", "validar-entrada", "marcar-grafico"}:
            with self.subTest(k):
                self.assertRegex(partes(k)[0], r"\nFuente[^\n]*: [^\n]*(L\d|R\d|V\d)")

    def test_todas_en_el_readme(self):
        t = LEER(os.path.join(RAIZ, "README.md"))
        for k in NOMBRES:
            self.assertIn(f"`{k}`", t)

    def test_enlaces(self):
        archivos = {os.path.basename(p) for p in glob.glob(os.path.join(RAIZ, "**", "*"), recursive=True)}
        for p in glob.glob(os.path.join(PLUGIN, "**", "*.md"), recursive=True):
            t = re.sub(r"```.*?```", "", LEER(p), flags=re.S)
            for x in re.findall(r"`([^`\n]+)`", t):
                with self.subTest(archivo=os.path.relpath(p, RAIZ), marca=x):
                    if re.fullmatch(r"[a-z]+(-[a-z0-9]+)+", x):
                        self.assertIn(x, NOMBRES + ["trading-ifvg"])
                    f = re.fullmatch(r"(?:\S*/)?([\w-]+\.(?:md|py|csv|json|png|pdf|txt))", x)
                    if f:
                        self.assertTrue(f.group(1) in archivos | SALIDAS, f"{x} no existe")

    def test_rutas_de_programas(self):
        for k in NOMBRES:
            for x in re.findall(r"\$\{CLAUDE_SKILL_DIR\}(/[\w./-]+)", partes(k)[0]):
                with self.subTest(skill=k, ruta=x):
                    self.assertTrue(os.path.exists(os.path.normpath(os.path.join(SKILLS, k) + x)))
            self.assertNotIn("CLAUDE_PLUGIN_ROOT", partes(k)[0])

    def test_programas_compilan(self):
        for p in glob.glob(os.path.join(RAIZ, "**", "*.py"), recursive=True):
            py_compile.compile(p, doraise=True)

    def test_el_plugin_no_lleva_el_backtest(self):
        """Las skills son para analizar y operar. La medición vive aparte, en la carpeta backtest."""
        self.assertNotIn("backtest", NOMBRES)
        for k in NOMBRES:
            with self.subTest(k):
                self.assertNotRegex(partes(k)[0].lower(), r"backtest|\n## prueba\n")
        for p in glob.glob(os.path.join(SKILLS, "*", "scripts", "*.py")):
            self.assertNotRegex(LEER(p), r"(?m)^\s*(import|from) (numpy|pandas|numba)", p)

    def test_macro_antes_de_la_entrada(self):
        """1D y 4H son obligatorios en las skills que deciden."""
        for k in ("analisis-macro", "sesgo-diario", "setup-a-mas", "validar-entrada", "modelo-entrada", "plan-trading"):
            with self.subTest(k):
                s = partes(k)[0]
                self.assertIn("1D", s)
                self.assertIn("4H", s)
                self.assertTrue("analisis-macro" in s or "sesgo-diario" in s)


class Contenido(unittest.TestCase):
    def test_sin_nombres_propios_del_material(self):
        for p in TEXTOS:
            w = {hashlib.sha256(x.encode()).hexdigest()[:16] for x in re.findall(r"[a-záéíóúñ]+", LEER(p).lower())}
            with self.subTest(os.path.relpath(p, RAIZ)):
                self.assertFalse(w & VETADAS)

    def test_resultados_citados(self):
        """Los números del README, de la skill y de la carpeta backtest salen de los archivos de resultados."""

        def n(x, d=1):
            q = Decimal(x).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP)
            return ("−" if q < 0 else "") + f"{abs(q):,}".replace(",", " ").replace(".", ",")

        def fila(p, archivo, clave, valor):
            with open(os.path.join(RAIZ, "backtest", "resultados", p, archivo), encoding="utf-8") as f:
                return next(r for r in csv.DictReader(f) if r[clave] == valor)

        def esta(texto, *trozos):
            self.assertTrue(any(all(x in linea for x in trozos) for linea in texto.split("\n")), trozos)

        skill = LEER(os.path.join(SKILLS, "convenciones", "references", "que-esperar.md"))
        aparte = LEER(os.path.join(RAIZ, "backtest", "README.md"))
        portada = LEER(os.path.join(RAIZ, "README.md"))
        nombres = {"eurusd": "EUR/USD", "gbpusd": "GBP/USD", "nasdaq": "Nasdaq", "sp500": "S&P 500"}
        velas = {"5m": "| 5M |", "15m": "| 15M |", "1a5m": "| 1M a 5M |"}
        vistos = 0
        for p in sorted(os.listdir(os.path.join(RAIZ, "backtest", "resultados"))):
            m = re.fullmatch(r"([a-z0-9]+)_(5m|15m|1a5m)", p)
            e, o = fila(p, "escalera.csv", "peldano", "P0"), fila(p, "notas.csv", "nota", "obligatorias")
            with self.subTest(p):
                if not m:
                    esta(skill, n(o["operaciones"], 0) + " operaciones", n(o["acierto_pct"]) + " %")
                    continue
                for t in (skill, aparte):
                    esta(
                        t,
                        f"| {nombres[m[1]]} {velas[m[2]]}",
                        f"{n(e['operaciones'], 0)} op., {n(e['acierto_pct'])} %",
                        f"{n(o['operaciones'], 0)} op., **{n(o['acierto_pct'])} %**",
                        n(o["para_no_perder_pct"]) + " %",
                        n(o["R_promedio"], 2),
                        n(o["cuenta_pct"]) + " %",
                    )
                vistos += 1
        self.assertEqual(vistos, 9)
        for p, x in (
            ("eurusd_5m", "EUR/USD"),
            ("gbpusd_5m", "GBP/USD"),
            ("nasdaq_1a5m", "Nasdaq"),
            ("sp500_1a5m", "S&P 500"),
        ):
            o = fila(p, "notas.csv", "nota", "obligatorias")
            with self.subTest(portada=p):
                esta(
                    portada,
                    x,
                    f"| {n(o['operaciones'], 0)} | {n(o['acierto_pct'])} % | {n(o['para_no_perder_pct'])} % |",
                    n(o["R_promedio"], 2) + "R",
                )
        for k in ("P0", "P1", "P2", "P3"):
            r = fila("eurusd_5m", "escalera.csv", "peldano", k)
            with self.subTest(paso=k):
                esta(aparte, f"| {k} |", f"| {n(r['operaciones'], 0)} | {n(r['acierto_pct'])} %", n(r["R_promedio"], 2))
        formas = {("15M", "plan"): "Del plan", ("15M", "cercano"): "cercano de 15M", ("5M", "cercano"): "cercano de 5M"}
        for p, x in (
            ("eurusd_5m", "EUR/USD"),
            ("gbpusd_5m", "GBP/USD"),
            ("nasdaq_5m", "Nasdaq"),
            ("sp500_5m", "S&P 500"),
        ):
            with open(os.path.join(RAIZ, "backtest", "resultados", p, "cercano.csv"), encoding="utf-8") as f:
                filas = {(r["niveles"], r["objetivo"]): r for r in csv.DictReader(f)}
            for k, nombre in formas.items():
                r = filas[k]
                with self.subTest(p, objetivo=nombre):
                    for t in (skill, aparte):
                        esta(
                            t,
                            f"| {x} | ",
                            nombre,
                            f"| {n(r['operaciones'], 0)} | 1:{n(r['rr_tipico'], 2)} | **{n(r['acierto_pct'])} %** |",
                            f"| {n(r['para_no_perder_pct'])} % | ",
                            n(r["R_promedio"], 2),
                        )

    def test_acierto_y_resultado_coinciden(self):
        """Si el acierto supera al necesario, el resultado es positivo; si no llega, es negativo."""
        base = os.path.join(RAIZ, "backtest", "resultados")
        vistas = 0
        for p in sorted(os.listdir(base)):
            for a in ("escalera", "notas", "por_anio", "cercano", "variantes"):
                with open(os.path.join(base, p, a + ".csv"), encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        if not r.get("para_no_perder_pct"):
                            continue
                        falta = float(r["acierto_pct"]) - float(r["para_no_perder_pct"])
                        if abs(falta) > 0.15:
                            with self.subTest(p, archivo=a, fila=list(r.values())[:2]):
                                self.assertEqual(falta > 0, float(r["R_promedio"]) > 0)
                            vistas += 1
        self.assertGreater(vistas, 200)


if __name__ == "__main__":
    unittest.main()
