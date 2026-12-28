#!/usr/bin/env python3
"""Lee velas y aplica el método de arriba hacia abajo: 1D, 4H, 1H, 15M y la entrada en 5M. Solo biblioteca estándar (Python 3.9 o superior; en Windows, además, pip install tzdata).

Uso:
  detectar.py 5m.json 15m.json 1h.json 4h.json 1d.json --instrumento EURUSD --ventana londres --texto
  detectar.py velas_1m.csv velas_1d.csv --zona UTC --hasta "2025-03-17 03:42" --ventana londres --otro gbpusd_1m.csv --texto

Acepta CSV y también el JSON que devuelve chart_read de OpenMarket (descarta la vela en curso).
Los archivos con la misma duración de vela se unen. Con duraciones distintas, el de velas más cortas se usa para niveles y entradas, y cada temporalidad alta toma el que tenga más historia.
Todo se calcula con velas cerradas. --hasta corta los datos para estudiar el pasado sin ver el futuro.
Las horas que se escriben y las que se leen están en UTC-5. --reloj las cambia. Por dentro, sesiones y velas diarias siguen la hora de Nueva York.
Las definiciones están en las skills del plugin y en criterios-de-interpretacion.md (skill convenciones).
"""

import argparse, csv, json, os, re, sys, unicodedata
from bisect import bisect_left, bisect_right
from collections import Counter
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

try:
    NY = ZoneInfo("America/New_York")
except Exception:
    sys.exit(
        json.dumps({"error": "falta la base de zonas horarias. Instalarla con: pip install tzdata"}, ensure_ascii=False)
    )
RELOJ = ZoneInfo("America/Guayaquil")  # hora en la que se escribe y se lee: UTC-5 todo el año
EPOCA = datetime(1970, 1, 1)
VENTANAS = {"londres": "02:00-05:00", "ny": "07:00-10:00", "ny930": "09:30-11:00", "asia": "20:00-21:30"}
ZONAS = {
    "ny": "America/New_York",
    "nueva york": "America/New_York",
    "ecuador": "America/Guayaquil",
    "utc-5": "America/Guayaquil",
    "argentina": "America/Argentina/Buenos_Aires",
    "londres": "Europe/London",
}
TRUE_OPEN = (
    ("Asia", 1170),
    ("Londres", 90),
    ("NY AM", 450),
    ("NY PM", 810),
)  # inicio del segundo cuarto de cada sesión, en minutos del día
CALENDARIO = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "noticias-alto-impacto", "assets", "noticias-usa.csv"
)
HISTORIA = 250  # velas para que la lectura de estructura casi no dependa de dónde empiezan los datos
DIAS_LIQUIDEZ = 15  # antigüedad máxima de los niveles de 15M que se listan
TF_ZONAS = (1440, 240, 60)  # temporalidades donde se buscan los puntos de interés
FUTUROS = (
    "NQ MNQ ES MES YM MYM RTY M2K GC MGC CL MCL XAUUSD XAGUSD US100 NAS100 USTEC US500 SPX500 US30 DJ30".split()
)  # la vela diaria abre a las 18:00
NOMBRE = {
    10080: "1W",
    1440: "1D",
    240: "4H",
    60: "1H",
    30: "30M",
    15: "15M",
    5: "5M",
    3: "3M",
    2: "2M",
    1: "1M",
}


# ---------------------------------------------------------------- lectura
def simple(txt):
    return "".join(c for c in unicodedata.normalize("NFD", txt.lower().strip()) if unicodedata.category(c) != "Mn")


def zona_horaria(txt):
    try:
        return ZoneInfo(ZONAS.get(simple(txt), txt))
    except Exception:
        raise ValueError(f"zona horaria desconocida: {txt}. Usar un nombre como America/New_York, UTC o Etc/GMT+5")


def instrumento(txt):
    """Devuelve (nombre, apertura diaria en minutos, tamaño de 1 pip o punto). Acepta contratos como MNQH2027 o NQ1!."""
    ins = txt.upper().replace("/", "").replace(" ", "")
    m = re.fullmatch(r"([A-Z0-9]*?)(?:[FGHJKMNQUVXZ]\d{1,4}|\d*!)", ins)
    raiz = m[1] if m and m[1] in FUTUROS else ins
    if raiz in FUTUROS:
        return ins, 1080, 1.0
    return ins, 1020, (0.01 if ins.endswith("JPY") else 0.0001) if re.fullmatch(r"[A-Z]{6}", ins) else 1.0


def ventana_horaria(txt):
    """Acepta un nombre (londres, ny, ny930, asia), que devuelve en hora de Nueva York, o HH:MM-HH:MM."""
    v = VENTANAS.get({"nueva york": "ny", "new york": "ny"}.get(simple(txt), simple(txt)), txt.strip())
    m = re.fullmatch(r"(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})", v)
    if not m or int(m[1]) > 24 or int(m[3]) > 24 or int(m[2]) > 59 or int(m[4]) > 59:
        raise ValueError(f"ventana desconocida: {txt}. Usar {', '.join(VENTANAS)} o una hora como 09:30-11:00")
    return f"{int(m[1]):02d}:{m[2]}-{int(m[3]):02d}:{m[4]}"


def orden_de_fecha(fechas):
    """Para fechas como 27/02/2024 decide si van día/mes ('dm') o mes/día ('md') mirando todo el archivo."""
    p = [m for m in (re.match(r'\s*"?(\d{1,2})([/.-])(\d{1,2})[/.-]\d{4}', x) for x in fechas) if m]
    if not p:
        return "dm"
    a, b = max(int(m[1]) for m in p), max(int(m[3]) for m in p)
    if a > 12 >= b:
        return "dm"
    if b > 12 >= a:
        return "md"
    if p[0][2] == "." and a <= 12:
        return "dm"  # con puntos siempre es día.mes.año
    raise ValueError("no se puede saber si las fechas van día/mes o mes/día. Exportar con el formato AAAA-MM-DD")


def _fecha(txt, zona, orden="dm"):
    txt = txt.strip().strip('"')
    if txt.replace(".", "", 1).isdigit() and len(txt.split(".")[0]) in (10, 13):  # época en segundos o milisegundos
        x = float(txt)
        x = x / 1000 if x > 1e11 else x
        return datetime.fromtimestamp(x, timezone.utc)
    t = txt.replace("Z", "+00:00").replace("/", "-").replace("T", " ")
    if len(t) >= 10 and t[4] == "." and t[7] == ".":
        t = t[:10].replace(".", "-") + t[10:]
    q = re.match(r"(\d{1,2})[.-](\d{1,2})[.-](\d{4})", t)
    if q:
        d, m = (q[1], q[2]) if orden == "dm" else (q[2], q[1])
        t = f"{q[3]}-{int(m):02d}-{int(d):02d}{t[q.end():]}"  # DD-MM-AAAA o MM-DD-AAAA
    if t[:8].isdigit() and (len(t) == 8 or t[8] == " "):
        t = f"{t[:4]}-{t[4:6]}-{t[6:8]}{t[8:]}"  # AAAAMMDD
    h = t[11:]
    if h.isdigit() and len(h) == 6:
        t = f"{t[:11]}{h[:2]}:{h[2:4]}:{h[4:]}"
    q = re.fullmatch(r"(\d{1,2}):(\d{2})(:\d{2})?\s*([AaPp])\.?[Mm]\.?", h)
    if q:
        t = f"{t[:11]}{int(q[1]) % 12 + (12 if q[4] in 'Pp' else 0):02d}:{q[2]}{q[3] or ''}"
    elif re.match(r"\d:\d{2}", h):
        t = t[:11] + "0" + h
    f = datetime.fromisoformat(t)
    return f if f.tzinfo else f.replace(tzinfo=zona)


def leer(ruta, zona):
    """Devuelve listas paralelas: minuto local de Nueva York, O, H, L, C. Ordenadas y sin repetidos."""
    with open(ruta, encoding="utf-8-sig", newline="") as fh:
        texto = fh.read()
    if texto.lstrip()[:1] == "{":
        j = json.loads(texto)
        velas = j.get("candles") or []
        if len(velas) < 2:
            raise ValueError(f"{ruta}: el JSON no trae velas (pedir chart_read con bars mayor que 0)")
        if velas[-1][0] >= (j.get("summary") or {}).get("last_bar_ms", 0):
            velas = velas[:-1]  # la vela en vivo aún no cerró
        d = {
            int(
                (
                    datetime.fromtimestamp(x[0] / 1000, timezone.utc).astimezone(NY).replace(tzinfo=None) - EPOCA
                ).total_seconds()
                // 60
            ): tuple(map(float, x[1:5]))
            for x in velas
        }
        T = sorted(d)
        return T, *([d[t][k] for t in T] for k in range(4))
    primera = texto.split("\n", 1)[0]
    sep = max(";\t,", key=primera.count)
    filas = [f for f in csv.reader(texto.splitlines(), delimiter=sep) if f and any(c.strip() for c in f)]
    if not filas:
        raise ValueError("el archivo está vacío")
    cab = [c.strip().strip("<>").lower() for c in filas[0]]
    alias = {
        "f": ("time", "date", "datetime", "timestamp", "fecha", "gmt time", "local time", "open time", "ts"),
        "h2": ("time", "hora"),
        "o": ("open", "apertura", "o"),
        "h": ("high", "max", "maximo", "máximo", "alto", "h"),
        "l": ("low", "min", "minimo", "mínimo", "bajo", "l"),
        "c": ("close", "cierre", "last", "c"),
    }

    def col(k):
        return next((cab.index(a) for a in alias[k] if a in cab), None)

    if all(col(k) is not None for k in "ohlc"):
        cf = cab.index("date") if "date" in cab and "time" in cab else col("f")
        ch = (
            cab.index("time")
            if "date" in cab and "time" in cab
            else (cab.index("hora") if "hora" in cab and "fecha" in cab else None)
        )
        co, cH, cl, cc = (col(k) for k in "ohlc")
        filas = filas[1:]
        if cf is None:
            raise ValueError("falta la columna de fecha")
    else:  # sin encabezado: fecha[, hora], O, H, L, C
        ch = 1 if ":" in filas[0][1] else None
        cf = 0
        b = 2 if ch else 1
        co, cH, cl, cc = b, b + 1, b + 2, b + 3
    d = {}
    orden = orden_de_fecha([f[cf] for f in filas])
    for f in filas:
        q = _fecha(f[cf] + (" " + f[ch] if ch is not None else ""), zona, orden).astimezone(NY).replace(tzinfo=None)
        o, h, l, c = (float(f[k].replace(",", ".")) for k in (co, cH, cl, cc))
        if not (l <= min(o, c) and h >= max(o, c)):
            raise ValueError(f"vela incoherente en {q}: O={o} H={h} L={l} C={c}")
        d[int((q - EPOCA).total_seconds() // 60)] = (o, h, l, c)
    T = sorted(d)
    return T, [d[t][0] for t in T], [d[t][1] for t in T], [d[t][2] for t in T], [d[t][3] for t in T]


def ms(m):
    return int(
        (EPOCA + timedelta(minutes=m)).replace(tzinfo=NY).timestamp() * 1000
    )  # minuto local a época UTC en milisegundos


def en_reloj(m):
    return (EPOCA + timedelta(minutes=m)).replace(tzinfo=NY).astimezone(RELOJ)


def hora(m):
    """Minuto de Nueva York escrito en la hora de la persona."""
    return en_reloj(m).strftime("%Y-%m-%d %H:%M")


def desfase(m):
    """Minutos que la hora de la persona adelanta a la de Nueva York en ese momento."""
    return int((en_reloj(m).replace(tzinfo=None) - EPOCA).total_seconds() // 60) - m


def minuto(txt):
    """Hora escrita por la persona, en minutos de Nueva York."""
    f = datetime.fromisoformat(txt).replace(tzinfo=RELOJ).astimezone(NY).replace(tzinfo=None)
    return int((f - EPOCA).total_seconds() // 60)


def nombre_reloj(m):
    h = en_reloj(m).utcoffset().total_seconds() / 3600
    return f"UTC{h:+.0f}" if h == int(h) else f"UTC{h:+.1f}"


class Datos:
    """Velas base y agrupación. apertura: minuto en que abre la vela diaria (1020 forex, 1080 futuros)."""

    def __init__(s, T, O, H, L, C, apertura):
        s.T, s.O, s.H, s.L, s.C, s.ap = T, O, H, L, C, apertura
        s.n = len(T)
        s.base = Counter(b - a for a, b in zip(T, T[1:])).most_common(1)[0][0] if len(T) > 1 else 1
        s.dia = [(t - apertura) // 1440 for t in T]
        s.mi = [t % 1440 for t in T]
        s._tf = {}

    def cortar(s, tope):
        """Conserva solo las velas que ya cerraron en el minuto tope."""
        k = bisect_right(s.T, tope - s.base)
        b = s.base
        r = Datos(s.T[:k], s.O[:k], s.H[:k], s.L[:k], s.C[:k], s.ap)
        r.base = b
        return r

    def tf(s, m):
        """Velas de m minutos: dict con O, H, L, C, i0, i1 (índices base), ini y cerrada (bool de la última)."""
        if m in s._tf:
            return s._tf[m]
        O, H, L, C, I0, I1, K = [], [], [], [], [], [], []
        des = s.ap + (3 * 1440 if m == 10080 else 0)
        prev = None  # semana: abre el domingo
        for i in range(s.n):
            k = (s.T[i] - des) // m
            if k != prev:
                O.append(s.O[i])
                H.append(s.H[i])
                L.append(s.L[i])
                C.append(s.C[i])
                I0.append(i)
                I1.append(i)
                K.append(k)
                prev = k
            else:
                if s.H[i] > H[-1]:
                    H[-1] = s.H[i]
                if s.L[i] < L[-1]:
                    L[-1] = s.L[i]
                C[-1] = s.C[i]
                I1[-1] = i
        cerrada = s.T[-1] + s.base >= des + (K[-1] + 1) * m or (m >= 1440 and s.mi[-1] + s.base == s.ap % 1440)
        if not cerrada:
            for x in (O, H, L, C, I0, I1, K):
                x.pop()
        s._tf[m] = dict(O=O, H=H, L=L, C=C, i0=I0, i1=I1, min=m, ini=[des + k * m for k in K])
        return s._tf[m]


def unir(F):
    """Junta los tramos que tienen la misma duración de vela."""
    r = {}
    for x in F:
        r.setdefault(x.base, []).append(x)
    sal = []
    for b, L in r.items():
        d = {t: v for x in L for t, v in zip(x.T, zip(x.O, x.H, x.L, x.C))}
        T = sorted(d)
        y = Datos(T, *([d[t][k] for t in T] for k in range(4)), L[0].ap)
        y.base = b
        sal.append(y)
    return sal


# ---------------------------------------------------------------- conceptos
def swings(H, L):
    n = len(H)
    a = [False] * n
    b = [False] * n
    for i in range(1, n - 1):
        a[i] = H[i] > H[i - 1] and H[i] >= H[i + 1]
        b[i] = L[i] < L[i - 1] and L[i] <= L[i + 1]
    return a, b


def estructura(H, L, C):
    """Tras el cierre de cada vela: tendencia, evento (±1 BOS, ±2 ChoCH), nivel protegido, extremo vigente, índice del protegido,
    siguiente nivel a romper, y el nivel roto con su vela (solo cuando hay evento)."""
    n = len(H)
    sal = []
    T = 0
    P = ref = X = a = b = None
    ip = ir = ix = ia = ib = 0
    ini = lambda k, s: (
        k if (s > 0 and C[k] - L[k] < H[k] - C[k]) or (s < 0 and H[k] - C[k] < C[k] - L[k]) else k + 1
    )  # primera vela del retroceso tras el swing k
    amin = lambda i, j: min(range(i, j + 1), key=lambda k: (L[k], k))
    amax = lambda i, j: min(range(i, j + 1), key=lambda k: (-H[k], k))
    for i in range(n):
        e = 0
        q = iq = None
        if i >= 2:
            ph = H[i - 1] > H[i - 2] and H[i - 1] >= H[i]
            pl = L[i - 1] < L[i - 2] and L[i - 1] <= L[i]
            if T == 0:
                if ph:
                    a, ia = H[i - 1], i - 1
                if pl:
                    b, ib = L[i - 1], i - 1
            elif T == 1 and ph and i - 1 > ip and (ref is None or H[i - 1] > ref):
                ref, ir = H[i - 1], i - 1
            elif T == -1 and pl and i - 1 > ip and (ref is None or L[i - 1] < ref):
                ref, ir = L[i - 1], i - 1
        if T == 0:
            if a is not None and C[i] > a:
                ip = amin(ini(ia, 1), i)
                T, P, e, q, iq = 1, L[ip], 2, a, ia
            elif b is not None and C[i] < b:
                ip = amax(ini(ib, -1), i)
                T, P, e, q, iq = -1, H[ip], -2, b, ib
            if T:
                ref = None
                ix = amax(ip, i) if T == 1 else amin(ip, i)
                X = H[ix] if T == 1 else L[ix]
        elif T == 1:
            if H[i] > X:
                X, ix = H[i], i
            if C[i] < P:
                q, iq = P, ip
                T, P, ip, e, ref = -1, X, ix, -2, None
                ix = amin(ip, i)
                X = L[ix]
            elif ref is not None and C[i] > ref:
                q, iq = ref, ir
                ip = amin(ini(ir, 1), i)
                P, e, ref = L[ip], 1, None
        else:
            if L[i] < X:
                X, ix = L[i], i
            if C[i] > P:
                q, iq = P, ip
                T, P, ip, e, ref = 1, X, ix, 2, None
                ix = amax(ip, i)
                X = H[ix]
            elif ref is not None and C[i] < ref:
                q, iq = ref, ir
                ip = amax(ini(ir, -1), i)
                P, e, ref = H[ip], -1, None
        sal.append((T, e, P, X, ip, ref, q, iq))
    return sal


def fvgs(H, L, C, minimo):
    """(lado, piso, techo, vela que lo completa, vela que lo invalida o None, estado)."""
    n = len(H)
    r = []
    for k in range(2, n):
        if L[k] - H[k - 2] >= minimo:
            s, lo, hi = 1, H[k - 2], L[k]
        elif L[k - 2] - H[k] >= minimo:
            s, lo, hi = -1, H[k], L[k - 2]
        else:
            continue
        fin = None
        est = "vigente"
        for i in range(k + 1, n):
            if (s == 1 and C[i] < lo) or (s == -1 and C[i] > hi):
                fin = i
                est = "invalidado"
                break
            if (s == 1 and L[i] <= lo) or (s == -1 and H[i] >= hi):
                est = "lleno"
            elif est == "vigente" and ((s == 1 and L[i] < hi) or (s == -1 and H[i] > lo)):
                est = "tocado"
        r.append((s, lo, hi, k, fin, est))
    return r


def order_blocks(v, est, minimo):
    """(lado, piso, techo, vela origen, vela de confirmación, mitigado). Exige ruptura, FVG en el tramo y barrido de la vela previa."""
    O, H, L, C = v["O"], v["H"], v["L"], v["C"]
    n = len(H)
    r = []
    for i, x in enumerate(est):
        e, p = x[1], x[4]
        if e == 0 or p < 1:
            continue
        s = 1 if e > 0 else -1
        q = p
        while q > max(p - 5, 0) and s * (C[q] - O[q]) >= 0:
            q -= 1
        hay = any(
            k >= 2 and ((s == 1 and L[k] - H[k - 2] >= minimo) or (s == -1 and L[k - 2] - H[k] >= minimo))
            for k in range(p + 1, i + 1)
        )
        if not hay or not ((s == 1 and L[p] < L[p - 1]) or (s == -1 and H[p] > H[p - 1])):
            continue
        lo, hi = (min(L[q], L[p]), H[q]) if s == 1 else (L[q], max(H[q], H[p]))
        mit = any((s == 1 and L[j] <= hi) or (s == -1 and H[j] >= lo) for j in range(i + 1, n))
        r.append((s, lo, hi, q, i, mit))
    return r


def pivotes(d, m=15, vida=8640):
    """Swings de m minutos: precio, primer y último minuto base, minuto en que se conoce y minuto en que se rompe (None si sigue intacto)."""
    v = d.tf(m)
    a, b = swings(v["H"], v["L"])
    r = {-1: [], 1: []}
    for s, marca, X, P in ((-1, b, d.L, v["L"]), (1, a, d.H, v["H"])):
        for k in range(len(P)):
            if not marca[k]:
                continue
            j = next((i for i in range(v["i1"][k] + 1, min(d.n, v["i1"][k] + vida)) if s * (X[i] - P[k]) > 0), None)
            r[s].append((P[k], v["i0"][k], v["i1"][k], v["i1"][k + 1], j))
    return r


# ---------------------------------------------------------------- secuencia IFVG
def secuencias(d, piv, a, z, ia, ib, tfs, gmin, max_edad=2880, max_demora=90, rr_min=1.0, spread=0.0):
    """Busca en [ia, ib] la secuencia completa: barrido de un swing de 15M, FVG único en el camino y cierre al otro lado.
    a y z son los límites del día operativo. Devuelve (confirmadas, en_formacion)."""
    V = [d.tf(m) for m in tfs]
    INF = d.n + 1
    conf = []
    pend = []
    for s in (1, -1):  # 1 compra (barre mínimos), -1 venta
        X, Y = (d.L, d.H) if s == 1 else (d.H, d.L)
        P = piv[-s]
        Tg = piv[s]
        P = [p for p in P if p[2] >= a - max_edad]
        Tg = [p for p in Tg if p[2] >= a - max_edad]
        ev = [p for p in P if p[3] <= ib and p[4] is not None and ia <= p[4] <= ib and p[2] < ib]
        act = False
        ext = sw = leg = usado = -1
        niv = None
        ultimo = None
        for i in range(max(a, ia), ib + 1):
            for p in ev:
                if p[4] == i and p[3] < i:
                    if sw != i or s * (niv[0] - p[0]) > 0:
                        niv = p
                    act = True
                    sw = ext = i
                    leg = -1
            if not act:
                continue
            if s * (X[ext] - X[i]) > 0:
                ext = i
                leg = -1
            if leg < 0:  # inicio del tramo que llegó al extremo
                previos = [p for p in P if p[2] < ext and p[3] < ext]
                j0 = max(previos, key=lambda p: p[2])[1] if previos else max(a - 240, 0)
                m = j0
                for j in range(j0, ext + 1):
                    if s * (Y[j] - Y[m]) >= 0:
                        m = j
                leg = m
            if i - ext > max_demora or usado == ext:
                ultimo = None
                continue
            ultimo = None
            for v in V:
                I1 = v["i1"]
                b = bisect_left(I1, i)
                if b >= len(I1):
                    cierra, u, b = False, len(I1) - 1, len(I1)
                else:
                    cierra = I1[b] == i
                    u = b if cierra else b - 1
                be, bl = bisect_left(I1, ext), bisect_left(I1, leg)
                H, L, C = v["H"], v["L"], v["C"]
                kg = None
                cnt = 0
                ult = 0
                for k in range(min(be + 1, u), max(bl + 2, 2) - 1, -1):
                    g = (L[k - 2] - H[k]) if s == 1 else (L[k] - H[k - 2])
                    if g < gmin:
                        continue
                    tk = L[k - 2] if s == 1 else H[k - 2]
                    if any(s * (C[j] - tk) > 0 for j in range(k + 1, u if cierra else u + 1)):
                        continue
                    if kg is None:
                        kg, cnt, top, bot, ult = k, 1, tk, (H[k] if s == 1 else L[k]), k
                    elif ult - k <= 2:
                        cnt += 1
                        ult = k
                    else:
                        break
                if kg is None or cnt > 1:
                    if ultimo is None or ultimo["estado"] != "en formación":
                        ultimo = dict(estado="FVG doble" if cnt > 1 else "sin FVG en el camino", tf=v["min"])
                    continue
                ultimo = dict(estado="en formación", tf=v["min"], fvg=(min(top, bot), max(top, bot)), fvg_i=I1[kg])
                if not cierra or b <= kg or s * (C[b] - top) <= 0:
                    break
                e = d.C[i] + (spread if s == 1 else 0)
                S = X[ext] + (spread if s == -1 else 0)
                c0 = I1[b - 1] + 1
                Sv = min(d.L[c0 : i + 1]) if s == 1 else max(d.H[c0 : i + 1]) + spread
                r = s * (e - S)
                usado = ext
                if r <= 0:
                    break
                obj = sorted(
                    (p[0] for p in Tg if p[2] < i and p[3] <= i and (p[4] is None or p[4] > i) and s * (p[0] - e) > 0),
                    key=lambda q: s * q,
                )
                conf.append(
                    dict(
                        i=i,
                        lado=s,
                        tf=v["min"],
                        nivel=niv[0],
                        nivel_ini=niv[1],
                        nivel_i=niv[2],
                        barrido=sw,
                        tramo=leg,
                        extremo_i=ext,
                        extremo=X[ext],
                        fvg=(min(top, bot), max(top, bot)),
                        fvg_i=I1[kg],
                        entrada=e,
                        stop=S,
                        stop_vela=Sv,
                        objetivo_cercano=obj[0] if obj else None,
                        objetivo_rr1=next((q for q in obj if s * (q - e) >= rr_min * r), None),
                        cierre=C[b],
                    )
                )
                ultimo = dict(estado="confirmada", tf=v["min"])
                break
        if act and ultimo and ib - ext <= max_demora and ultimo["estado"] != "confirmada":
            pend.append(
                dict(
                    lado=s,
                    nivel=niv[0],
                    nivel_ini=niv[1],
                    nivel_i=niv[2],
                    barrido=sw,
                    tramo=leg,
                    extremo=X[ext],
                    extremo_i=ext,
                    **ultimo,
                )
            )
    return sorted(conf, key=lambda q: q["i"]), pend


# ---------------------------------------------------------------- lectura por temporalidad
SUBE = {1: "alcista", -1: "bajista", 0: "sin definir"}
MES = "ene feb mar abr may jun jul ago sep oct nov dic".split()


class Lectura:
    """Estructura, FVG y order blocks de una temporalidad, con la hora en que cierra cada vela."""

    def __init__(s, g, m, gmin):
        s.g, s.m, s.v, s.gmin = g, m, g.tf(m), gmin
        v = s.v
        s.n = len(v["C"])
        s.cierre = [v["ini"][k] + m if m >= 1440 else g.T[v["i1"][k]] + g.base for k in range(s.n)]
        s.E = estructura(v["H"], v["L"], v["C"])
        s.F = fvgs(v["H"], v["L"], v["C"], gmin)
        if m < 1440:  # un hueco de fin de semana o feriado no es un FVG: sus tres velas deben ser seguidas
            s.F = [f for f in s.F if v["ini"][f[3]] - v["ini"][f[3] - 2] == 2 * m]
        s.B = order_blocks(v, s.E, gmin) if m < 1440 else []

    def ultima(s, t):
        return bisect_right(s.cierre, t) - 1

    def estado(s, t):
        """(tendencia, nivel protegido, extremo del rango) con las velas cerradas en el minuto t."""
        k = s.ultima(t)
        return (s.E[k][0], s.E[k][2], s.E[k][3]) if k >= 0 else (0, None, None)

    def cierre_previo(s, t):
        """1 si la última vela cerró sobre el máximo de la anterior, -1 si cerró bajo su mínimo, 0 si quedó dentro."""
        k, v = s.ultima(t), s.v
        if k < 1:
            return 0
        return 1 if v["C"][k] > v["H"][k - 1] else -1 if v["C"][k] < v["L"][k - 1] else 0

    def mitad(s, t, lado, x):
        """¿El precio x está en descuento (compra) o en premium (venta) del rango vigente? None sin rango."""
        T, P, X = s.estado(t)
        if not T or X == P:
            return None
        pos = (x - min(P, X)) / abs(X - P)
        return pos < 0.5 if lado == 1 else pos > 0.5

    def zonas(s):
        """(tipo, lado, piso, techo, hora en que nace, hora en que un cierre la invalida o None, vela donde empieza)."""
        for f in s.F:
            yield "FVG", f[0], f[1], f[2], s.cierre[f[3]], None if f[4] is None else s.cierre[f[4]], f[3] - 2
        for o in s.B:
            yield "OB", o[0], o[1], o[2], s.cierre[o[4]], None, o[3]


def usada(d, r, tipo, lado, piso, techo, nace, antes):
    """¿Se usó la zona entre que nació y el minuto `antes`? Un order block se usa al primer toque; un FVG, cuando el precio lo llena.
    Mira las velas finas y, donde no llegan, las de la propia temporalidad."""
    limite = (techo if tipo == "OB" else piso) if lado == 1 else (piso if tipo == "OB" else techo)
    llega = lambda H, L: L <= limite if lado == 1 else H >= limite
    if nace < d.T[0]:
        v = r.v
        if any(nace <= v["ini"][k] and r.cierre[k] <= d.T[0] and llega(v["H"][k], v["L"][k]) for k in range(r.n)):
            return True
    return any(llega(d.H[i], d.L[i]) for i in range(bisect_left(d.T, nace), bisect_left(d.T, antes)))


def puntos_de_interes(d, R, c):
    """Zonas de 1D, 4H o 1H del mismo lado donde cayó el extremo del barrido: conocidas antes, no invalidadas y sin usar hasta el tramo que llegó a ellas."""
    s, x, sw, ext, tramo = (
        c["lado"],
        c["extremo"],
        d.T[c["barrido"]],
        d.T[c["extremo_i"]] + d.base,
        d.T[max(c["tramo"], 0)],
    )
    sal = []
    for m in TF_ZONAS:
        if m not in R:
            continue
        for tipo, lado, lo, hi, nace, muere, k in R[m].zonas():
            if (
                lado == s
                and lo <= x <= hi
                and nace <= sw
                and (muere is None or muere > ext)
                and not usada(d, R[m], tipo, lado, lo, hi, nace, tramo)
            ):
                sal.append(dict(tipo=tipo, temporalidad=NOMBRE[m], piso=lo, techo=hi, desde=R[m].v["ini"][k]))
    return sal


def zonas_libres(d, r, t, px, lado=0):
    """Zonas de una temporalidad que siguen sin usar en el minuto t, de la más cercana al precio a la más lejana."""
    claro = 3 * r.gmin if r.m >= 60 else r.gmin
    q = [
        z
        for z in r.zonas()
        if (not lado or z[1] == lado)
        and z[4] <= t
        and (z[5] is None or z[5] > t)
        and z[3] - z[2] >= claro
        and not usada(d, r, *z[:5], t)
    ]
    return sorted(q, key=lambda z: abs((z[2] + z[3]) / 2 - px))


def obstaculo(d, R, s, e, tp, t):
    """Primera zona contraria de 4H o 1H, vigente y sin usar, entre la entrada y el objetivo."""
    q = []
    for m in (240, 60):
        if m not in R:
            continue
        for tipo, lado, lo, hi, nace, muere, k in R[m].zonas():
            b = lo if s == 1 else hi
            if lado == -s and nace <= t and (muere is None or muere > t) and s * (b - e) > 0 and s * (tp - b) > 0:
                if not usada(d, R[m], tipo, lado, lo, hi, nace, t):
                    q.append((b, f"{tipo} {NOMBRE[m]}"))
    return min(q, key=lambda x: s * x[0]) if q else None


def smt(d, otro, c, hasta):
    """¿El otro mercado conservó su extremo cuando este barrió el suyo? True si hay divergencia, None sin datos.
    Compara el otro alrededor del nivel (20 minutos antes a 15 después) con el momento del barrido (15 antes hasta la señal).
    """
    if otro is None:
        return None
    s = c["lado"]

    def peor(a, z):
        i, j = bisect_left(otro.T, a), bisect_right(otro.T, z)
        if j - i < ((z - a) // otro.base + 1) / 2:
            return None
        return min(otro.L[i:j]) if s == 1 else -max(otro.H[i:j])

    a = peor(d.T[c["nivel_i"]] - 20, d.T[c["nivel_i"]] + 15)
    b = peor(d.T[c["barrido"]] - 15, d.T[hasta])
    return None if a is None or b is None else b > a


def sesgo(R, t):
    """Dirección del día: 1D y 4H del mismo lado, y la vela de ayer sin cerrar en contra. Devuelve (lado, motivo)."""
    if 1440 not in R or 240 not in R:
        return 0, "falta historia de 1D o de 4H"
    a, b, c = R[1440].estado(t)[0], R[240].estado(t)[0], R[1440].cierre_previo(t)
    if not a or not b:
        return 0, "1D o 4H todavía no tienen una tendencia definida"
    if a != b:
        return 0, f"1D es {SUBE[a]} y 4H {SUBE[b]}: esperar a que 4H vuelva a romper a favor de 1D"
    if c == -a:
        return 0, f"1D y 4H son {SUBE[a]}s, pero ayer cerró {'bajo el mínimo' if a == 1 else 'sobre el máximo'} previo"
    return a, f"1D y 4H son {SUBE[a]}s y ayer no cerró en contra"


# ---------------------------------------------------------------- dibujos para OpenMarket (chart_drawing_add)
LIQ, ALZA, BAJA, ZONA, INV, GRIS = "#C2740A", "#0F8F72", "#DC3A4C", "#2563EB", "#6D3FC0", "#64748B"
PANELES = {"1D": 1440, "4H": 240, "1H": 60, "30M": 30, "15M": 15, "5M": 5, "3M": 3, "2M": 2, "1M": 1}


class Lapiz:
    """Dibujos de un panel. Cada punto cae en la vela de ese panel que contiene la mecha."""

    def __init__(s, indice, m, apertura, ahora):
        s.indice, s.m, s.ap, s.G = indice, m, apertura, []
        s.fin = s.vela(ahora - 1)

    def vela(s, t):
        """Hora con la que el gráfico rotula la vela que contiene el minuto t. La diaria lleva la fecha de su cierre."""
        k = (t - s.ap) // s.m
        return (k + 1) * 1440 * 60000 if s.m >= 1440 else ms(s.ap + k * s.m)

    def punto(s, rol, x, p):
        return dict(role=rol, time=x, price=round(p, 6))

    def poner(s, tool, anchors, style, text=None):
        if any(x["tool"] == tool and x["anchors"] == anchors for x in s.G):
            return  # el mismo nivel ya está dibujado con otro nombre
        x = dict(chartIndex=s.indice, tool=tool, anchors=anchors, style=style)
        s.G.append(dict(x, text=text) if text else x)

    def raya(s, t0, t1, p, txt, color, arriba=True, estilo="solid", donde="center"):
        """Línea horizontal desde la vela de t0 hasta la de t1; t1=None la lleva hasta la última vela."""
        a = s.vela(t0)
        z = max(s.fin if t1 is None else s.vela(t1), a + s.m * 60000)
        s.poner(
            "TrendLine",
            [s.punto("start", a, p), s.punto("end", z, p)],
            dict(
                color=color,
                fontColor=color,
                lineWidth=1,
                lineStyle=estilo,
                fontSize=11,
                textPosition=donde,
                textVerticalPosition="top" if arriba else "bottom",
            ),
            txt,
        )

    def zona(s, t0, lo, hi, txt):
        a = s.vela(t0)
        z = max(s.fin, a + 3 * s.m * 60000)
        s.poner(
            "Rectangle",
            [s.punto("from", a, hi), s.punto("to", z, lo)],
            dict(color=ZONA + "22", borderColor=ZONA, lineWidth=1),
        )
        s.raya(t0, None, (lo + hi) / 2, txt, ZONA, estilo="dashed")

    def invertido(s, t0, t1, lo, hi):
        a = s.vela(t0)
        s.poner(
            "Rectangle",
            [s.punto("from", a, hi), s.punto("to", max(s.vela(t1), a + 2 * s.m * 60000), lo)],
            dict(color=INV + "33", borderColor=INV, lineWidth=1, middleLine=True, middleLineColor=INV),
        )

    def operacion(s, lado, t, e, st, tp, velas=12):
        a = s.vela(t)
        z = a + velas * s.m * 60000
        s.poner(
            "LongPosition" if lado == 1 else "ShortPosition",
            [s.punto("entry", a, e), s.punto("stop", z, st), s.punto("target", z, tp)],
            dict(positionStats=["riskReward"], compactStats=True),
        )

    def texto(s, t, p, txt, color):
        s.poner("Text", [s.punto("point", s.vela(t), p)], dict(fontColor=color, fontSize=11), txt)

    def vertical(s, t, p, txt):
        s.poner(
            "VerticalLine",
            [s.punto("point", s.vela(t), p)],
            dict(color=GRIS, fontColor=GRIS, lineWidth=1, lineStyle="dotted", fontSize=11),
            txt,
        )


def juntar(niveles, tol):
    """Une los niveles que están casi al mismo precio. niveles: (precio, minuto de la mecha, texto, lado, minuto en que se tomó o None), del más al menos importante."""
    sal = []
    for p, t, txt, lado, fin in niveles:
        q = next((x for x in sal if abs(x[0] - p) <= tol and x[3] == lado and (x[4] is None) == (fin is None)), None)
        if q is None:
            sal.append([p, t, [txt], lado, fin])
        elif txt not in q[2]:
            q[2].append(txt)
    return [(p, t, " + ".join(x), lado, fin) for p, t, x, lado, fin in sal]


def dibujar(d, R, A, paneles):
    """Lista de llamadas para chart_drawing_add. Cada panel lleva solo lo suyo. A: lo que reunió analizar()."""
    G = []
    ahora, px, s = A["ahora"], d.C[-1], A["lado"]
    fino = min(PANELES[x] for x in paneles)
    tocadas = [q for c in A["entradas"] for q in c["poi"]]  # zonas donde reaccionó una entrada: van primero

    def zonas(z, m, cuantas, cerca=None):
        """Las zonas tocadas por una entrada y, si queda lugar, las más cercanas al precio que siguen sin usar."""
        q = [(x["tipo"], x["piso"], x["techo"], x["desde"]) for x in tocadas if x["temporalidad"] == NOMBRE[m]]
        q += [
            (x[0], x[2], x[3], R[m].v["ini"][x[6]])
            for x in zonas_libres(d, R[m], ahora, px, s)
            if cerca is None or min(abs(x[2] - px), abs(x[3] - px)) <= cerca
        ]
        for tipo, lo, hi, t in list(dict.fromkeys(q))[:cuantas]:
            z.zona(t, lo, hi, f"{tipo} {NOMBRE[m]}")

    for i, nom in enumerate(paneles):
        m = PANELES[nom]
        z = Lapiz(i, m, d.ap, ahora)
        r = R.get(m)
        if m >= 60 and r:
            v = r.v
            for k in [k for k in range(r.n) if r.E[k][1]][-2:]:
                e = r.E[k]
                z.raya(
                    v["ini"][e[7]],
                    v["ini"][k],
                    e[6],
                    "ChoCH" if abs(e[1]) == 2 else "BOS",
                    ALZA if e[1] > 0 else BAJA,
                    e[1] > 0,
                )
            zonas(z, m, 1 if m == 1440 else 2)
        if m == 1440 and r:
            v = r.v
            for lado, X in ((1, v["H"]), (-1, v["L"])):  # liquidez externa: el swing intacto más cercano
                a, b = swings(v["H"], v["L"])
                q = [
                    k
                    for k in range(r.n)
                    if (a if lado == 1 else b)[k]
                    and lado * (X[k] - px) > 0
                    and all(lado * (X[j] - X[k]) <= 0 for j in range(k + 1, r.n))
                ]
                if q:
                    k = min(q, key=lambda k: lado * X[k])
                    z.raya(v["ini"][k], None, X[k], "BSL" if lado == 1 else "SSL", LIQ, lado == 1)
        elif m >= 60 and r:
            T, P, X = r.estado(ahora)
            if T:
                ip = r.E[-1][4]
                z.raya(r.v["ini"][ip], None, P, "Protegido", GRIS, T == -1, "dotted", "right")
                if X != P:
                    z.raya(r.v["ini"][ip], None, (P + X) / 2, "50 %", GRIS, False, "dashed", "right")
        elif m == 15:
            if A["apertura_ventana"] is not None:
                z.vertical(A["apertura_ventana"], px, "Abre " + hora(A["apertura_ventana"])[11:])
            for l in (1, -1):  # PDH y PDL siempre; de los demás, los dos más cercanos de cada lado
                q = [x for x in A["niveles_15M"] if x[3] == l]
                dia = [x for x in q if x[2].startswith("PD")]
                resto = sorted((x for x in q if x not in dia), key=lambda x: abs(x[0] - px))[:2]
                for p, t, txt, lado, fin in dia + resto:
                    z.raya(t, fin, p, txt, LIQ, lado == 1)
            if A["nymo"]:
                z.raya(A["nymo"][1], None, A["nymo"][0], "NYMO", GRIS, True, "dotted", "right")
            if 60 in R and "1H" not in paneles:
                zonas(z, 60, 1, A["rango_diario"])
        if m <= 15:
            for c in A["entradas"]:
                sg = c["lado"]
                z.raya(
                    c["t_nivel"], c["t_barrido"], c["nivel"], "SSL tomada" if sg == 1 else "BSL tomada", LIQ, sg == -1
                )
                if m == max(c["tf"], fino):
                    z.invertido(c["t_fvg"], c["t_senal"] - 1, *c["fvg"])
                    arriba = c["objetivo"] if sg == 1 else c["stop"]
                    z.texto(c["t_senal"], arriba + 0.12 * abs(c["entrada"] - c["stop"]), f"IFVG {NOMBRE[c['tf']]}", INV)
                z.operacion(sg, c["t_senal"], c["entrada"], c["stop"], c["objetivo"], 12 if m <= 5 else 8)
            for c in A["pendientes"]:
                sg = c["lado"]
                z.raya(
                    c["t_nivel"], c["t_barrido"], c["nivel"], "SSL tomada" if sg == 1 else "BSL tomada", LIQ, sg == -1
                )
                if m == max(c["tf"], fino):
                    z.invertido(c["t_fvg"], ahora - 1, *c["fvg"])
                    z.texto(c["t_fvg"], c["fvg"][1], "Falta cierre " + ("arriba" if sg == 1 else "abajo"), INV)
        G += z.G
    return G


# ---------------------------------------------------------------- informe
def noticias(ahora):
    """CPI, PPI, NFP y FOMC del día según el calendario incluido: publicadas, pendientes y la siguiente. None si el calendario no cubre la fecha."""
    if not os.path.exists(CALENDARIO):
        return None
    with open(CALENDARIO, encoding="utf-8", newline="") as f:
        E = [
            (int((datetime.fromisoformat(x["hora_ny"]) - EPOCA).total_seconds() // 60), x["noticia"])
            for x in csv.DictReader(f)
        ]
    if not E or not E[0][0] <= ahora <= E[-1][0]:
        return None
    hoy = [e for e in E if e[0] // 1440 == ahora // 1440]
    sig = next(e for e in E if e[0] > ahora or e == E[-1])
    f = lambda L: [dict(noticia=n, hora=hora(t)) for t, n in L]
    return dict(
        pendientes_hoy=f([e for e in hoy if e[0] > ahora]),
        publicadas_hoy=f([e for e in hoy if e[0] <= ahora]),
        siguiente=f([sig])[0],
    )


def resumen_tf(d, r, ahora, px, red):
    """Resumen de una temporalidad: tendencia, último quiebre, rango y zonas sin usar más cercanas."""
    v, E = r.v, r.E
    T, _, P, X, _, ref = E[-1][:6]
    q = next((k for k in range(r.n - 1, -1, -1) if E[k][1]), None)
    b = dict(tendencia=SUBE[T], velas=r.n)
    if q is not None:
        b["ultimo_quiebre"] = dict(
            tipo=("ChoCH" if abs(E[q][1]) == 2 else "BOS") + (" alcista" if E[q][1] > 0 else " bajista"),
            cierre=red(v["C"][q]),
            hora_cierre=hora(r.cierre[q]),
        )
        b["protegido"] = red(P)
        b["extremo"] = red(X)
        b["siguiente_a_romper"] = red(ref)
        if X != P:
            pos = (px - min(P, X)) / abs(X - P)
            b["equilibrio"] = red((P + X) / 2)
            b["posicion_en_rango_pct"] = round(100 * pos, 1)
            b["mitad"] = (
                "bajo el rango" if pos < 0 else "sobre el rango" if pos > 1 else "descuento" if pos < 0.5 else "premium"
            )
    b["zonas_sin_usar"] = [
        dict(
            tipo=z[0],
            para="compra" if z[1] == 1 else "venta",
            piso=red(z[2]),
            techo=red(z[3]),
            desde=hora(v["ini"][z[6]]),
        )
        for z in zonas_libres(d, r, ahora, px)[:4]
    ]
    return b


def extremos(d, a, z):
    """Índices del máximo y del mínimo entre las velas a y z."""
    return min(range(a, z), key=lambda i: (-d.H[i], i)), min(range(a, z), key=lambda i: (d.L[i], i))


def calificar(falta, mitad, div):
    """Nota de setup-a-mas. falta: condiciones obligatorias que no se cumplen. div: SMT (None sin datos)."""
    if falta:
        return "B, falta " + " y ".join(falta) + ". No se opera"
    n = bool(mitad) + (div is True)
    if div is None:
        return "A (A+ si además hay SMT)" if mitad else "B+ (A si además hay SMT)"
    return ("B+", "A", "A+")[n]


def analizar(
    fuentes,
    nombre,
    ventana=None,
    gmin=None,
    spread=0.0,
    tfs=(5,),
    otro=None,
    paneles=("1D", "4H", "15M", "5M"),
    todas=False,
):
    """fuentes: uno o varios Datos. otro: Datos del mercado con el que se compara la SMT. gmin y spread, en precio."""
    fuentes = sorted(fuentes if isinstance(fuentes, (list, tuple)) else [fuentes], key=lambda x: x.base)
    d = fuentes[0]
    ahora = d.T[-1] + d.base
    _, _, uni = instrumento(nombre)
    px = d.C[-1]
    dec = 2 if px > 500 else 3 if px > 20 else 5
    red = lambda x: None if x is None else round(x, dec)
    gmin = gmin if gmin is not None else 0.3 * uni if uni < 1 else 0.00005 * px
    tol = 3 * gmin  # 0,9 pips en forex; 0,015 % del precio en lo demás
    res = dict(
        instrumento=nombre,
        reloj=nombre_reloj(ahora),
        ultima_vela=hora(d.T[-1]),
        cierre=red(px),
        velas_base_min=d.base,
        decimales=dec,
        sesgo=None,
        temporalidades={},
        avisos=[],
    )
    if d.base > 5:
        res["avisos"].append("Las velas más cortas son mayores a 5M: no se buscan entradas.")
    R = {}
    for m in (10080, 1440, 240, 60, 15):
        val = [x for x in fuentes if x.base <= m and x.n]
        if not val:
            continue
        g = max(val, key=lambda x: (len(x.tf(m)["C"]), -x.base))
        n = len(g.tf(m)["C"])
        if n < 10:
            res["avisos"].append(f"{NOMBRE[m]}: solo {n} velas cerradas, lectura omitida.")
            continue
        if n < HISTORIA and m < 10080:
            res["avisos"].append(
                f"{NOMBRE[m]}: {n} velas. Con menos de {HISTORIA} la tendencia puede cambiar al sumar historia."
            )
        fin = g.T[-1] + g.base
        if g is not d and (d.n - bisect_left(d.T, fin)) * d.base > m:
            res["avisos"].append(
                f"{NOMBRE[m]}: su archivo termina el {hora(fin)} y faltan velas hasta {hora(ahora)}. Actualizarlo."
            )
        r = R[m] = Lectura(g, m, gmin)
        res["temporalidades"][NOMBRE[m]] = resumen_tf(d, r, ahora, px, red)

    lado = lambda m, t=ahora: R[m].estado(t)[0] if m in R else 0
    s, motivo = sesgo(R, ahora)
    nom = lambda x, y: None if not x else "a favor" if x == y else "en contra" if x == -y else "sin definir"
    ayer = R[1440].cierre_previo(ahora) if 1440 in R else 0
    res["sesgo"] = dict(
        direccion={1: "compras", -1: "ventas", 0: "no operar"}[s],
        motivo=motivo,
        cierre_de_ayer={1: "sobre el máximo previo", -1: "bajo el mínimo previo", 0: "dentro del rango previo"}[ayer],
        se_anula_con=red(R[240].estado(ahora)[1]) if s else None,
        **{NOMBRE[m]: nom(s, lado(m)) for m in (10080, 1440, 240, 60, 15) if m in R},
    )
    res["noticias"] = noticias(ahora)

    # niveles del día anterior, sesiones y apertura de medianoche
    N = {}
    hoy = d.dia[-1]
    idx0 = bisect_left(d.dia, hoy)
    rango = lambda x, y: [i for i in range(idx0, d.n) if x <= d.mi[i] < y]
    niv = lambda p, t: dict(precio=red(p), hora=None if t is None else hora(t))
    nombrados = []  # (precio, minuto de la mecha, texto, lado, desde qué vela puede tomarse)
    D = max(fuentes, key=lambda x: len(x.tf(1440)["C"]) if x.base <= 1440 and x.n else -1).tf(1440)
    u = len(D["C"]) - 1
    tam = sorted(h - l for h, l in zip(D["H"][-21:], D["L"][-21:]))
    rango_diario = tam[len(tam) // 2]
    while u > 0 and D["H"][u] - D["L"][u] < 0.2 * rango_diario:
        res["avisos"].append(
            f"{hora(D['ini'][u] + 1440)[:10]} casi no tuvo movimiento (feriado): PDH y PDL salen del día anterior."
        )
        u -= 1
    if u >= 0:
        t0 = D["ini"][u]
        a, z = bisect_left(d.T, t0), bisect_left(d.T, t0 + 1440)
        th = tl = None
        if z > a:
            i, j = extremos(d, a, z)
            th = d.T[i] if abs(d.H[i] - D["H"][u]) <= tol else None
            tl = d.T[j] if abs(d.L[j] - D["L"][u]) <= tol else None
        N["PDH"], N["PDL"] = niv(D["H"][u], th), niv(D["L"][u], tl)
        nombrados += [
            (D["H"][u], th, "PDH", 1, idx0),
            (D["L"][u], tl, "PDL", -1, idx0),
        ]
    for k, x, y in (("Asia", 1200, 1440), ("Londres", 120, 300)):
        q = rango(x, y)
        if not q:
            continue
        i, j = extremos(d, q[0], q[-1] + 1)
        lista = d.mi[q[-1]] + d.base >= y or q[-1] < d.n - 1
        N[k] = dict(maximo=niv(d.H[i], d.T[i]), minimo=niv(d.L[j], d.T[j]), completa=lista)
        if lista:
            nombrados += [
                (d.H[i], d.T[i], f"Máx. {k}", 1, q[-1] + 1),
                (d.L[j], d.T[j], f"Mín. {k}", -1, q[-1] + 1),
            ]
    q = rango(0, d.base)
    nymo = (d.O[q[0]], d.T[q[0]]) if q else None
    if nymo:
        N["NYMO"] = niv(*nymo)
    q = [(i, k) for k, x in TRUE_OPEN for i in rango(x, x + d.base)]
    if q:
        i, k = max(q)
        N["true_open"] = dict(sesion=k, **niv(d.O[i], d.T[i]))
    res["niveles"] = N

    # liquidez de 15M todavía intacta
    A = dict(
        ahora=ahora,
        lado=s,
        nymo=nymo,
        rango_diario=rango_diario,
        apertura_ventana=None,
        niveles_15M=[],
        entradas=[],
        pendientes=[],
    )
    piv = None
    velas_dia = 1440 // d.base
    mecha = lambda p, s1: d.T[extremos(d, p[1], p[2] + 1)[0 if s1 == 1 else 1]]
    if d.base <= 15:
        piv = pivotes(d, vida=DIAS_LIQUIDEZ * velas_dia)
        libres = []
        for p, t, txt, l, k in nombrados:
            X = d.H if l == 1 else d.L
            i = next((i for i in range(k, d.n) if l * (X[i] - p) > 0), None)  # vela que lo tomó
            if t is not None and (i is None or txt in ("PDH", "PDL")):
                libres.append((p, t, txt if i is None else txt + " tomado", l, None if i is None else d.T[i]))
        intactos = {}
        for s1, k in ((1, "BSL_encima"), (-1, "SSL_debajo")):
            q = sorted(
                [
                    p
                    for p in piv[s1]
                    if p[4] is None and p[2] > d.n - 1 - DIAS_LIQUIDEZ * velas_dia and s1 * (p[0] - px) > 0
                ],
                key=lambda p: s1 * p[0],
            )
            vistos = []
            for p in q:  # los que están casi al mismo precio cuentan como iguales
                if vistos and abs(p[0] - vistos[-1][0][0]) <= tol:
                    vistos[-1][1] += 1
                else:
                    vistos.append([p, 1])
            intactos[k] = [dict(precio=red(p[0]), hora=hora(mecha(p, s1)), iguales=n - 1) for p, n in vistos[:6]]
            libres += [
                (
                    p[0],
                    mecha(p, s1),
                    ("EQH" if s1 == 1 else "EQL") if n > 1 else ("BSL" if s1 == 1 else "SSL"),
                    s1,
                    None,
                )
                for p, n in vistos[:2]
            ]
        res["liquidez_15M"] = intactos
        A["niveles_15M"] = juntar(libres, 3 * tol)  # en el gráfico, dos líneas a menos de 3 pips se pisan

    # entradas dentro de la ventana
    if d.base <= 5 and piv:
        v = ventana_horaria(ventana) if ventana else "00:00-24:00"
        h0, h1 = (int(x[:2]) * 60 + int(x[3:]) for x in v.split("-"))
        if ventana and re.match(r"\d", ventana.strip()):  # escrita en la hora de la persona
            h0, h1 = h0 - desfase(ahora), h1 - desfase(ahora)
        r0, r1 = (h0 - d.ap) % 1440, (h1 - d.ap) % 1440 or 1440
        if v == "00:00-24:00":
            r0, r1 = 0, 1440
        if r1 <= r0:
            raise ValueError(
                f"la ventana {ventana} cruza la apertura del día ({hora(hoy * 1440 + d.ap)[11:]}): partirla en dos"
            )
        abre, cierra = (hoy * 1440 + d.ap + x for x in (r0, r1))
        res["ventana"] = f"{hora(abre)[11:]} a {hora(cierra)[11:]}" if ventana else "todo el día"
        q = [i for i in range(idx0, d.n) if r0 <= (d.mi[i] - d.ap) % 1440 < r1]
        if ventana:
            A["apertura_ventana"] = abre
        conf, pend = (
            secuencias(
                d,
                piv,
                idx0,
                d.n - 1,
                q[0],
                q[-1],
                tuple(m for m in tfs if m >= d.base),
                gmin,
                2 * velas_dia,
                90 // d.base,
                spread=spread,
            )
            if q
            else ([], [])
        )

        if q and q[-1] < d.n - 1:
            pend = []  # la ventana ya terminó

        def barrio(c):
            """Niveles con nombre que este tramo superó por primera vez en el día."""
            s1, x, X = c["lado"], c["extremo"], d.L if c["lado"] == 1 else d.H
            q = [
                txt.replace("Máx.", "máximo de").replace("Mín.", "mínimo de")
                for p, _, txt, l, k in nombrados
                if l == -s1
                and k <= c["barrido"]
                and s1 * (p - x) > 0
                and all(s1 * (X[j] - p) >= 0 for j in range(k, c["barrido"]))
            ]
            igual = sum(
                abs(p[0] - c["nivel"]) <= tol and p[3] <= c["barrido"] and (p[4] is None or p[4] >= c["barrido"])
                for p in piv[-s1]
            )
            return q + (["mínimos iguales" if s1 == 1 else "máximos iguales"] if igual > 1 else [])

        def condiciones(c, t):
            """Lo que dice cada temporalidad en el minuto t: (nombre, True, False o None sin dato, detalle)."""
            s1 = c["lado"]
            ok = lambda m: None if m not in R else lado(m, t) == s1
            ca = R[1440].cierre_previo(t) * s1 if 1440 in R else None
            poi = puntos_de_interes(d, R, c)
            mit = [NOMBRE[m] for m in (240, 1440) if m in R and R[m].mitad(t, s1, c["extremo"])]
            return dict(
                D=ok(1440),
                ayer=None if ca is None else ca >= 0,
                H4=ok(240),
                H1=ok(60),
                W=ok(10080),
                M15=ok(15),
                poi=[dict(z, piso=red(z["piso"]), techo=red(z["techo"]), desde=hora(z["desde"])) for z in poi],
                mitad=mit,
                smt=smt(d, otro, c, bisect_left(d.T, t) - 1),
                liquidez=barrio(c),
            )

        def faltan(k):
            q = [
                n
                for n, x in (
                    ("1D", k["D"]),
                    ("el cierre de ayer", k["ayer"]),
                    ("4H", k["H4"]),
                    ("zona", bool(k["poi"])),
                    ("15M", k["M15"]),
                )
                if not x
            ]
            return q

        res["ifvg_confirmados"] = []
        for c in conf:
            s1 = c["lado"]
            t = d.T[c["i"]] + d.base
            e, st = c["entrada"], c["stop"]
            r = abs(e - st)
            tp = c["objetivo_rr1"]
            fin = None if tp is None else e + 2 * s1 * r if abs(tp - e) > 2 * r else tp
            rr = lambda y: None if y is None else round(abs(y - e) / r, 2)
            k = condiciones(c, t)
            falta = faltan(k)
            nt = noticias(t)
            if nt and nt["pendientes_hoy"]:
                falta.append("que salga la noticia")
            if fin is None:
                falta.append("un objetivo que pague 1:1")
            ob = obstaculo(d, R, s1, e, fin, t) if fin is not None else None
            res["ifvg_confirmados"].append(
                dict(
                    lado="compra" if s1 == 1 else "venta",
                    hora_senal=hora(t),
                    temporalidad=NOMBRE[c["tf"]],
                    nota=calificar(falta, k["mitad"], k["smt"]),
                    entrada=red(e),
                    stop=red(st),
                    objetivo=red(fin),
                    RR=rr(fin),
                    liquidez_mas_cercana=red(c["objetivo_cercano"]),
                    RR_mas_cercana=rr(c["objetivo_cercano"]),
                    nivel_barrido=red(c["nivel"]),
                    hora_barrido=hora(d.T[c["barrido"]]),
                    extremo=red(c["extremo"]),
                    hora_extremo=hora(d.T[c["extremo_i"]]),
                    fvg=[red(x) for x in c["fvg"]],
                    cierre=red(c["cierre"]),
                    stop_tras_la_vela=red(c["stop_vela"]),
                    condiciones=dict(
                        k,
                        nymo=None if not nymo or nymo[1] > t else s1 * (nymo[0] - e) > 0,
                        camino_libre=None if fin is None else ob is None,
                        obstaculo=None if not ob else dict(zona=ob[1], precio=red(ob[0])),
                    ),
                )
            )
            if todas or not falta:
                A["entradas"].append(
                    dict(
                        lado=s1,
                        tf=c["tf"],
                        poi=puntos_de_interes(d, R, c),
                        t_nivel=mecha((0, c["nivel_ini"], c["nivel_i"]), -s1),
                        t_barrido=d.T[c["barrido"]],
                        nivel=c["nivel"],
                        fvg=c["fvg"],
                        t_fvg=d.T[c["fvg_i"]] - 2 * c["tf"],
                        t_senal=t,
                        entrada=e,
                        stop=st,
                        objetivo=fin if fin is not None else e + 1.5 * s1 * r,
                    )
                )
        res["en_formacion"] = []
        for p in pend:
            s1 = p["lado"]
            k = condiciones(p, ahora)
            f = dict(
                lado="compra" if s1 == 1 else "venta",
                nivel_barrido=red(p["nivel"]),
                hora_barrido=hora(d.T[p["barrido"]]),
                extremo=red(p["extremo"]),
                hora_extremo=hora(d.T[p["extremo_i"]]),
                estado=p["estado"],
                temporalidad=NOMBRE[p["tf"]],
                faltan_condiciones=faltan(k),
                condiciones=k,
            )
            if "fvg" in p:
                if todas or not f["faltan_condiciones"]:
                    A["pendientes"].append(
                        dict(
                            lado=s1,
                            tf=p["tf"],
                            t_nivel=mecha((0, p["nivel_ini"], p["nivel_i"]), -s1),
                            t_barrido=d.T[p["barrido"]],
                            nivel=p["nivel"],
                            fvg=p["fvg"],
                            t_fvg=d.T[p["fvg_i"]] - 2 * p["tf"],
                        )
                    )
                f["fvg"] = [red(x) for x in p["fvg"]]
                f["falta"] = f"un cierre de {NOMBRE[p['tf']]} " + (
                    f"sobre {p['fvg'][1]:.{dec}f}" if s1 == 1 else f"bajo {p['fvg'][0]:.{dec}f}"
                )
            res["en_formacion"].append(f)
    res["_dibujos"] = dibujar(d, R, A, paneles)
    return res


def texto(r):
    """Versión legible del informe. La hora de un quiebre o de una señal es la del cierre de la vela."""
    f = lambda x: "sin definir" if x is None else f"{x:.{r['decimales']}f}"
    anio = r["ultima_vela"][:4]
    h = lambda x: f"{int(x[8:10])} {MES[int(x[5:7]) - 1]} " + ("" if x[:4] == anio else x[:4] + " ") + x[11:]
    en = lambda n: f(n["precio"]) + (f" ({h(n['hora'])})" if n["hora"] else "")
    sg = {True: "+", False: "-", None: "?"}
    s = r["sesgo"]
    TF = r["temporalidades"]
    tend = lambda m: TF[m]["tendencia"] if m in TF else "sin velas"
    L = [
        f"{r['instrumento']}. Última vela {h(r['ultima_vela'])[:-6]} {anio} a las {r['ultima_vela'][11:]}, cierre {f(r['cierre'])}. Horas en {r['reloj']}",
        "Signos: + a favor, - en contra, ? sin dato",
        "",
        f"SESGO: {s['direccion'].upper()}. {s['motivo'][0].upper() + s['motivo'][1:]}"
        + (f". Se anula con un cierre de 4H más allá de {f(s['se_anula_con'])}" if s["se_anula_con"] else ""),
        "",
        "DE ARRIBA HACIA ABAJO",
    ]
    for k, b in TF.items():
        q = b.get("ultimo_quiebre")
        L.append(
            f"  {k:4s}{sg[{'a favor': True, 'en contra': False}.get(s.get(k))]} {b['tendencia']}"
            + (f". {q['tipo']}, cerró en {f(q['cierre'])} el {h(q['hora_cierre'])}" if q else "")
            + (f". Protegido {f(b['protegido'])}, siguiente a romper {f(b['siguiente_a_romper'])}" if q else "")
            + (
                f". Precio en {b['mitad']}: {b['posicion_en_rango_pct']:.0f} % del rango, equilibrio {f(b['equilibrio'])}"
                if "mitad" in b
                else ""
            )
        )
    L.append(f"  Ayer cerró {s['cierre_de_ayer']}")
    quiere = {"compras": "compra", "ventas": "venta"}.get(s["direccion"])
    L += ["", "ZONAS SIN USAR" + (f" PARA {quiere.upper()}" if quiere else "") + " (la más cercana primero)"]
    for k in ("1D", "4H", "1H"):
        q = [x for x in TF.get(k, {}).get("zonas_sin_usar", []) if not quiere or x["para"] == quiere][:2]
        L += [
            f"  {k:4s}{x['tipo']}"
            + ("" if quiere else f" de {x['para']}")
            + f" de {f(x['piso'])} a {f(x['techo'])}, empieza {h(x['desde'])}"
            for x in q
        ] or [f"  {k:4s}ninguna"]
    N = r["niveles"]
    L += ["", "NIVELES"] + [f"  {k:8s}{en(N[k])}" for k in ("PDH", "PDL", "NYMO") if k in N]
    if "true_open" in N:
        L.append(f"  True Open {N['true_open']['sesion']} {en(N['true_open'])}")
    L += [
        f"  {k:8s}máximo {en(N[k]['maximo'])}, mínimo {en(N[k]['minimo'])}" + ("" if N[k]["completa"] else ", en curso")
        for k in ("Asia", "Londres")
        if k in N
    ]
    if "liquidez_15M" in r:
        L += ["", f"LIQUIDEZ DE 15M SIN TOMAR ({DIAS_LIQUIDEZ} días)"]
        for k, n in (("BSL_encima", "Encima"), ("SSL_debajo", "Debajo")):
            L.append(
                f"  {n:8s}"
                + (
                    ", ".join(
                        f(p["precio"]) + (f" x{p['iguales'] + 1}" if p["iguales"] else "") + f" ({h(p['hora'])})"
                        for p in r["liquidez_15M"][k]
                    )
                    or "ninguna en ese plazo; mirar los extremos de 1H y 4H"
                )
            )
    q = r["noticias"]
    dia = lambda x: x["noticia"] + " " + x["hora"][11:]
    L += [
        "",
        "NOTICIAS DE EE. UU. (solo CPI, PPI, NFP y FOMC)",
        (
            "  Fuera del calendario incluido: revisar uno en línea"
            if q is None
            else (
                "  PENDIENTE HOY: " + ", ".join(map(dia, q["pendientes_hoy"])) + ". No operar antes"
                if q["pendientes_hoy"]
                else "  Ninguna pendiente hoy"
                + (". Ya salió " + ", ".join(map(dia, q["publicadas_hoy"])) if q["publicadas_hoy"] else "")
                + f". Siguiente: {q['siguiente']['noticia']}, {h(q['siguiente']['hora'])}"
            )
        ),
    ]
    if "ventana" in r:
        zona = lambda P: (
            ", ".join(f"+ {z['tipo']} {z['temporalidad']} de {f(z['piso'])} a {f(z['techo'])}" for z in P)
            if P
            else "- no llegó a una zona de 1D, 4H o 1H"
        )

        def modulos(k):
            return [
                f"    Macro     {sg[k['D']]} 1D, {sg[k['ayer']]} cierre de ayer, {sg[k['H4']]} 4H. Contexto: {sg[k['H1']]} 1H, {sg[k['W']]} 1W",
                f"    Zona      {zona(k['poi'])}, "
                + (f"+ mitad correcta en {' y '.join(k['mitad'])}" if k["mitad"] else "- mitad equivocada del rango"),
                f"    15M       {sg[k['M15']]} estructura",
            ]

        L += ["", f"ENTRADAS, ventana {r['ventana']}"]
        for c in r["ifvg_confirmados"]:
            k = c["condiciones"]
            ob = k["obstaculo"]
            L += [
                f"  {c['lado'].upper()} en {c['temporalidad']}, confirmada {h(c['hora_senal'])}. Nota: {c['nota']}",
                f"    Orden     entrada {f(c['entrada'])}, stop {f(c['stop'])}, objetivo {f(c['objetivo'])}"
                + (f" (1:{c['RR']:.2f})" if c["RR"] is not None else "")
                + (
                    f". Antes hay liquidez en {f(c['liquidez_mas_cercana'])} (1:{c['RR_mas_cercana']:.2f})"
                    if c["RR_mas_cercana"] is not None and c["RR_mas_cercana"] < 1
                    else ""
                ),
                *modulos(k),
                f"    Liquidez  barrió {f(c['nivel_barrido'])} a las {c['hora_barrido'][11:]}"
                + (f" ({', '.join(k['liquidez'])})" if k["liquidez"] else "")
                + f", extremo {f(c['extremo'])} a las {c['hora_extremo'][11:]}",
                f"    IFVG      FVG de {f(c['fvg'][0])} a {f(c['fvg'][1])}, cierre {f(c['cierre'])}",
                f"    Confirma  {sg[k['smt']]} SMT, {sg[k['nymo']]} lado correcto del NYMO, {sg[k['camino_libre']]} camino al objetivo"
                + (f": hay un {ob['zona']} contrario en {f(ob['precio'])}" if ob else ""),
            ]
        for p in r["en_formacion"]:
            L += [
                f"  {p['lado'].upper()} sin confirmar. Barrió {f(p['nivel_barrido'])} a las {p['hora_barrido'][11:]}, extremo {f(p['extremo'])} a las {p['hora_extremo'][11:]}. "
                + (
                    f"FVG de {p['temporalidad']} de {f(p['fvg'][0])} a {f(p['fvg'][1])}. Falta {p['falta']}"
                    if "fvg" in p
                    else f"{p['estado'][0].upper() + p['estado'][1:]}"
                ),
                *modulos(p["condiciones"]),
            ]
        if not r["ifvg_confirmados"] and not r["en_formacion"]:
            L.append("  Ninguna")
    return "\n".join(L + ([""] + [f"Aviso. {a}" for a in r["avisos"]] if r["avisos"] else []))


def main():
    global RELOJ
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("archivos", nargs="+", help="uno o más archivos de velas, CSV o JSON")
    p.add_argument("--instrumento", default="EURUSD")
    p.add_argument("--otro", nargs="+", help="velas de 1M o 5M del mercado con el que se compara la SMT")
    p.add_argument(
        "--zona",
        default="America/New_York",
        help="zona horaria de los CSV: UTC, Etc/GMT+5, America/New_York... Los JSON no la necesitan",
    )
    p.add_argument(
        "--reloj", default="ecuador", help="hora en la que se escribe y se lee (ecuador, ny, argentina, UTC...)"
    )
    p.add_argument("--hasta", help="corta los datos en esta hora (AAAA-MM-DD HH:MM)")
    p.add_argument("--ventana", help="londres, ny, ny930, asia o HH:MM-HH:MM")
    p.add_argument("--entrada", default="5", help="minutos de la vela de entrada: 5, 15 o 1,2,3,5")
    p.add_argument(
        "--spread", type=float, default=0.0, help="en pips (forex) o puntos (futuros), igual que en calcular.py"
    )
    p.add_argument(
        "--fvg-minimo",
        type=float,
        help="tamaño mínimo en pips (0.3 por defecto) o puntos (0,005 %% del precio por defecto)",
    )
    p.add_argument("--texto", action="store_true", help="resumen legible en lugar de JSON")
    p.add_argument("--dibujos", action="store_true", help="en lugar del informe, las llamadas para chart_drawing_add")
    p.add_argument("--paneles", default="1D,4H,15M,5M", help="temporalidad de cada panel del gráfico, en orden")
    p.add_argument("--todas", action="store_true", help="dibuja también las entradas que no cumplen el método")
    p.add_argument("--ultima-abierta", action="store_true", help="descarta la última vela del CSV porque aún no cerró")
    a = p.parse_args()
    ins, apertura, uni = instrumento(a.instrumento)
    try:
        if uni < 1 and 0 < a.spread < 0.01:
            raise ValueError("--spread va en pips: para 0,9 pips escribir 0.9")
        RELOJ = zona_horaria(a.reloj)
        zona = zona_horaria(a.zona)
        paneles = [x.strip().upper() for x in a.paneles.split(",")]
        if not all(x in PANELES for x in paneles):
            raise ValueError(f"--paneles admite {', '.join(PANELES)}")
        F = unir([Datos(*leer(c, zona), apertura) for c in a.archivos])
        G = unir([Datos(*leer(c, zona), apertura) for c in a.otro]) if a.otro else []
        fina = min(F, key=lambda x: x.base)
        fin = fina.T[-1] + fina.base
        aviso = None
        tope = fin
        if a.hasta:
            try:
                tope = minuto(a.hasta)
            except ValueError:
                raise ValueError(f"--hasta no se entiende: {a.hasta}. Usar AAAA-MM-DD HH:MM")
            if tope > fin + max(15, 2 * fina.base):
                aviso = f"Las velas de {fina.base}M terminan el {hora(fin)}. El análisis se corta ahí, no en {a.hasta}."
            tope = min(tope, fin)
        if a.ultima_abierta and not a.hasta:
            tope -= fina.base
        F = [x.cortar(tope) for x in F]
        fina = min(F, key=lambda x: x.base)
        if fina.n < 50:
            raise ValueError(f"solo hay {fina.n} velas hasta esa hora; hacen falta al menos 50")
        otro = min(G, key=lambda x: x.base).cortar(tope) if G else None
        if otro and otro.base > 5:
            raise ValueError("--otro necesita velas de 1M o 5M")
        r = analizar(
            F,
            ins,
            a.ventana,
            None if a.fvg_minimo is None else a.fvg_minimo * uni,
            a.spread * uni,
            tuple(int(x) for x in a.entrada.split(",")),
            otro,
            paneles,
            a.todas,
        )
        if aviso:
            r["avisos"].insert(0, aviso)
    except (ValueError, OSError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        sys.exit(2)
    D = r.pop("_dibujos")
    if a.dibujos:
        print("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in D) + "\n]")
        return
    print(texto(r) if a.texto else json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
