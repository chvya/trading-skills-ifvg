#!/usr/bin/env python3
"""Bitácora de operaciones en CSV. Solo biblioteca estándar.

bitacora.py agregar --archivo bitacora.csv --fecha "2025-10-27 03:20" --activo EURUSD --lado compra --nota A+ --riesgo 0.5 --r 1.94 --plan si
bitacora.py agregar --archivo bitacora.csv --fecha 2025-10-28 --lado ninguna --reflexion "no hubo barrido"
bitacora.py completar --archivo bitacora.csv --fecha "2025-10-27 03:20" --emocion "tranquilo"
bitacora.py resumen --archivo bitacora.csv --desde 2025-03-01
"""

import argparse, csv, json, math, os, sys
from datetime import datetime

CAMPOS = [
    "fecha",
    "activo",
    "lado",
    "sesgo",
    "nota",
    "confluencias",
    "riesgo",
    "entrada",
    "stop",
    "objetivo",
    "r",
    "plan",
    "emocion",
    "reflexion",
    "capturas",
]


def leer(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        filas = list(csv.DictReader(f))
    falta = [c for c in ("fecha", "lado", "r") if filas and c not in filas[0]]
    if falta:
        raise ValueError(f"faltan columnas: {', '.join(falta)}")
    return filas


def num(x):
    x = (x or "").strip().replace(",", ".").rstrip("%Rr ")
    return float(x) if x else None


def escribir(ruta, filas, columnas):
    with open(ruta + ".tmp", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, columnas, extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)
    os.replace(ruta + ".tmp", ruta)


def completar(a):
    """Añade o corrige datos de un registro que ya existe. Solo cambia los campos indicados."""
    F = leer(a.archivo)
    q = [f for f in F if f["fecha"] == a.fecha and (not a.activo or f.get("activo") == a.activo)]
    if not q:
        raise ValueError(f"no hay ningún registro con la fecha {a.fecha}")
    if len(q) > 1:
        raise ValueError(f"hay {len(q)} registros con la fecha {a.fecha}: indicar --activo")
    nuevo = {c: getattr(a, c) for c in CAMPOS if c not in ("fecha", "activo") and getattr(a, c, None) is not None}
    if not nuevo:
        raise ValueError("falta indicar qué campo se completa")
    if nuevo.get("lado", "compra") not in ("compra", "venta", "ninguna"):
        raise ValueError("lado debe ser compra, venta o ninguna")
    q[0].update(nuevo)
    columnas = list(F[0])
    escribir(a.archivo, F, columnas + [c for c in CAMPOS if c not in columnas])
    return {"completado": a.fecha, "campos": sorted(nuevo), "archivo": a.archivo}


def agregar(a):
    d = {c: getattr(a, c, None) or "" for c in CAMPOS}
    datetime.fromisoformat(d["fecha"])  # valida el formato
    if d["lado"] not in ("compra", "venta", "ninguna"):
        raise ValueError("lado debe ser compra, venta o ninguna")
    if d["lado"] != "ninguna" and not d["activo"]:
        raise ValueError("falta el activo (--activo)")
    if d["lado"] != "ninguna" and a.r is None:
        raise ValueError("falta el resultado en R (--r)")
    d["r"] = "" if a.r is None else a.r
    nuevo = not os.path.exists(a.archivo)
    if not nuevo and any(
        f["fecha"] == d["fecha"] and f.get("activo") == d["activo"] and f["lado"] == d["lado"] for f in leer(a.archivo)
    ):
        raise ValueError("ese registro ya existe: usar completar para añadir o corregir datos")
    with open(a.archivo, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, CAMPOS)
        if nuevo:
            w.writeheader()
        w.writerow(d)
    return {"registrado": d["fecha"], "archivo": a.archivo}


def medir(R):
    n = len(R)
    if not n:
        return {"operaciones": 0}
    m = sum(R) / n
    g = sum(x for x in R if x > 0)
    p = -sum(x for x in R if x <= 0)
    s = {
        "operaciones": n,
        "acierto_pct": round(100 * sum(x > 0 for x in R) / n, 1),
        "R_promedio": round(m, 3),
        "R_total": round(sum(R), 2),
        "factor_de_beneficio": round(g / p, 2) if p else None,
    }
    if n >= 30:  # con menos operaciones el margen no es fiable
        de = math.sqrt(sum((x - m) ** 2 for x in R) / (n - 1))
        e = 1.96 * de / math.sqrt(n)
        s["margen_95pct"] = [round(m - e, 3), round(m + e, 3)]
    return s


def resumen(a):
    F = [
        f
        for f in leer(a.archivo)
        if (not a.desde or f["fecha"][:10] >= a.desde) and (not a.hasta or f["fecha"][:10] <= a.hasta)
    ]
    F.sort(key=lambda f: f["fecha"])
    O = [f for f in F if f["lado"] != "ninguna" and num(f["r"]) is not None]
    R = [num(f["r"]) for f in O]
    r = medir(R)
    r["dias_sin_operar"] = sum(f["lado"] == "ninguna" for f in F)
    if not R:
        return r
    ac = pico = caida = racha = peor = 0.0
    for x in R:
        ac += x
        pico = max(pico, ac)
        caida = max(caida, pico - ac)
        racha = racha + 1 if x <= 0 else 0
        peor = max(peor, racha)
    r["caida_maxima_R"] = round(caida, 2)
    r["mayor_racha_perdedora"] = int(peor)
    rs = [num(f.get("riesgo")) for f in O]
    if all(x is not None for x in rs):
        r["resultado_pct_de_cuenta"] = round(sum(x * y for x, y in zip(R, rs)), 2)
    grupo = lambda c: {
        k: medir([num(f["r"]) for f in O if (f.get(c) or "sin dato").strip().lower() == k])
        for k in sorted({(f.get(c) or "sin dato").strip().lower() for f in O})
    }
    r["por_nota"] = {k if k == "sin dato" else k.upper(): v for k, v in grupo("nota").items()}
    r["por_plan"] = grupo("plan")
    lo, hi = r.get("margen_95pct", [-9, 9])
    r["conclusion"] = (
        "muestra demasiado chica: hacen falta al menos 30 operaciones para estimar un margen"
        if len(R) < 30
        else (
            "ganancia respaldada por la muestra"
            if lo > 0
            else (
                "pérdida respaldada por la muestra"
                if hi < 0
                else "sin evidencia suficiente: el margen de error incluye el cero"
            )
        )
    )
    dias = {}
    for f in O:
        dias.setdefault(f["fecha"][:10], []).append(num(f["r"]))
    avisos = (
        [f"{d}: {len(v)} operaciones, más de dos" for d, v in dias.items() if len(v) > 2]
        + [f"{d}: se siguió operando después de ganar" for d, v in dias.items() if any(x > 0 for x in v[:-1])]
        + [f"{f['fecha'][:10]}: riesgo {f['riesgo']} mayor que 0,5 %" for f in O if (num(f.get("riesgo")) or 0) > 0.5]
    )
    if avisos:
        r["fuera_del_plan"] = avisos
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    for orden, obligatorios in (("agregar", ("fecha", "lado")), ("completar", ("fecha",))):
        g = s.add_parser(orden)
        g.add_argument("--archivo", required=True)
        g.add_argument("--r", type=float)
        for c in CAMPOS:
            if c != "r":
                g.add_argument("--" + c, required=c in obligatorios)
    m = s.add_parser("resumen")
    m.add_argument("--archivo", required=True)
    m.add_argument("--desde")
    m.add_argument("--hasta")
    a = p.parse_args()
    try:
        print(
            json.dumps(
                {"agregar": agregar, "completar": completar, "resumen": resumen}[a.cmd](a), ensure_ascii=False, indent=2
            )
        )
    except FileNotFoundError as e:
        print(json.dumps({"error": f"no existe el archivo {e.filename}"}, ensure_ascii=False))
        sys.exit(2)
    except (ValueError, OSError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        sys.exit(2)


if __name__ == "__main__":
    main()
