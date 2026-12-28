"""Rutas y datos sintéticos compartidos por las pruebas."""

import importlib.util, os, sys
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(RAIZ, "plugins", "trading-ifvg")
SKILLS = os.path.join(PLUGIN, "skills")
sys.path.insert(0, os.path.join(RAIZ, "backtest"))


def cargar(skill, archivo):
    ruta = os.path.join(SKILLS, skill, "scripts", archivo + ".py")
    s = importlib.util.spec_from_file_location(archivo, ruta)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def paseo(dias=25, semilla=1, precio=1.10, paso=0.00006):
    """Camino aleatorio de 1 minuto, 24 horas por día. Devuelve (t, tl, bid) con t igual a tl: la zona horaria no interviene."""
    az = np.random.default_rng(semilla)
    n = dias * 1440
    c = precio + np.cumsum(az.normal(0, paso, n))
    o = np.r_[precio, c[:-1]]
    h = np.maximum(o, c) + np.abs(az.normal(0, paso / 2, n))
    l = np.minimum(o, c) - np.abs(az.normal(0, paso / 2, n))
    t = np.arange(n, dtype=np.int64) + (np.datetime64("2024-01-07T17:00", "m").astype("int64"))
    return t, t.copy(), np.round(np.column_stack([o, h, l, c]), 5)
