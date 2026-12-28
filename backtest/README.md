# Medición del método

Comprueba con datos históricos qué pasa al aplicar las reglas de las skills. **No forma parte del plugin** y no hace falta para operar.

## Qué se midió

Velas de 1 minuto con precio de compra y de venta. De enero de 2016 a octubre de 2026. Cada operación se decide de mayor a menor, igual que en la skill `analisis-macro`, y se van sumando condiciones para ver si el acierto sube:

**EUR/USD, entradas en 5M**

| Paso | Condiciones | Operaciones | Acierto | Para no perder | R por operación (margen del 95 %) | Cuenta |
|---|---|---|---|---|---|---|
| P0 | Solo la entrada: barrido de 15M + IFVG de 5M | 3 310 | 39,3 % | 43,9 % | −0,11 (−0,15 a −0,07) | −84,6 % |
| P1 | + macro: 1D, vela de ayer y 4H | 989 | 39,7 % | 43,9 % | −0,10 (−0,17 a −0,02) | −39,6 % |
| P2 | + zona de 1D, 4H o 1H en la mitad correcta | 232 | 44,8 % | 43,9 % | +0,02 (−0,13 a +0,18) | +2,3 % |
| P3 | + 15M a favor | 78 | 46,2 % | 43,2 % | +0,07 (−0,20 a +0,34) | +2,6 % |
| — | Lo obligatorio en las skills: P1 + zona + 15M, sin exigir la mitad correcta | 188 | 43,1 % | 44,4 % | −0,03 (−0,20 a +0,14) | −3,1 % |

Con todas las confluencias extra a la vez (SMT, NYMO, liquidez relevante y camino libre) quedaron 2 operaciones en casi 11 años.

- Riesgo de 0,5 % por operación. Una ganancia o dos pérdidas terminan el día.
- Stop en el extremo del barrido. Objetivo en la primera liquidez de 15M que paga al menos 1:1, con tope de 1:2.
- Forex: Londres, de 2:00 a 5:00, y Nueva York, de 7:00 a 10:00. Índices: de 9:30 a 11:00. Horas de Nueva York, cierre a las 16:00.
- Costos en forex: spread real más 0,6 pips de comisión. En índices: un tick de spread más 0,75 puntos en el Nasdaq y 0,25 en el S&P 500.
- No se entra si queda un CPI, PPI, NFP o FOMC ese día.

Los pasos P0 a P3 se escribieron antes de ver los resultados. La fila de las skills se calculó después.

## Los demás mercados

| Mercado | Entrada en | Solo la entrada | Todo lo obligatorio | Acierto para no perder | R por operación (margen) | Cuenta |
|---|---|---|---|---|---|---|
| EUR/USD | 5M | 3 310 op., 39,3 %, −0,11R | 188 op., **43,1 %** | 44,4 % | −0,03 (−0,20 a +0,14) | −3,1 % |
| EUR/USD | 1M a 5M | 4 203 op., 37,6 %, −0,11R | 466 op., **34,8 %** | 40,9 % | −0,17 (−0,29 a −0,05) | −33,0 % |
| EUR/USD | 15M | 1 252 op., 44,2 %, −0,02R | 47 op., **42,6 %** | 44,3 % | −0,04 (−0,37 a +0,29) | −1,0 % |
| GBP/USD | 5M | 2 803 op., 38,3 %, −0,11R | 189 op., **37,0 %** | 42,8 % | −0,14 (−0,30 a +0,03) | −12,4 % |
| GBP/USD | 1M a 5M | 3 663 op., 35,0 %, −0,15R | 473 op., **35,5 %** | 40,4 % | −0,13 (−0,25 a −0,01) | −27,2 % |
| Nasdaq | 1M a 5M | 3 583 op., 36,3 %, −0,09R | 189 op., **45,5 %** | 39,7 % | +0,15 (−0,04 a +0,34) | +15,0 % |
| Nasdaq | 5M | 1 261 op., 45,0 %, +0,01R | 46 op., **45,7 %** | 45,2 % | +0,01 (−0,33 a +0,35) | +0,1 % |
| S&P 500 | 1M a 5M | 3 329 op., 35,2 %, −0,13R | 201 op., **36,8 %** | 39,5 % | −0,07 (−0,25 a +0,11) | −7,3 % |
| S&P 500 | 5M | 1 181 op., 40,9 %, −0,06R | 40 op., **42,5 %** | 47,0 % | −0,10 (−0,44 a +0,25) | −2,0 % |

"Para no perder" es el acierto que hacía falta con la ganancia y la pérdida medias que tuvo cada caso, costos incluidos.

El Nasdaq fue el único positivo. De 2012 a 2015, años que no se habían usado, dio 62 operaciones, 46,8 % y +0,09R. En el S&P 500, que se mueve casi igual, no se repitió. Con 9 combinaciones de mercado y velas probadas, que una salga bien no alcanza como prueba.

## El objetivo cambia el acierto

Las mismas condiciones obligatorias, con entradas en 5M y dos formas de elegir el objetivo: la del plan y la que se recomienda en las clases, el máximo o mínimo más cercano sin pedir una relación mínima.

| Mercado | Objetivo | Operaciones | Ganancia típica | Acierto | Para no perder | R por operación |
|---|---|---|---|---|---|---|
| EUR/USD | Del plan: 1:1 a 1:2 | 188 | 1:1,37 | **43,1 %** | 44,4 % | −0,03 |
| EUR/USD | El más cercano de 15M | 212 | 1:0,54 | **59,9 %** | 66,2 % | −0,10 |
| EUR/USD | El más cercano de 5M | 201 | 1:0,35 | **65,7 %** | 71,1 % | −0,07 |
| GBP/USD | Del plan: 1:1 a 1:2 | 189 | 1:1,42 | **37,0 %** | 42,8 % | −0,14 |
| GBP/USD | El más cercano de 15M | 220 | 1:0,51 | **55,9 %** | 65,2 % | −0,14 |
| GBP/USD | El más cercano de 5M | 212 | 1:0,32 | **67,9 %** | 74,0 % | −0,08 |
| Nasdaq | Del plan: 1:1 a 1:2 | 46 | 1:1,34 | **45,7 %** | 45,2 % | +0,01 |
| Nasdaq | El más cercano de 15M | 78 | 1:0,63 | **64,1 %** | 66,4 % | −0,04 |
| Nasdaq | El más cercano de 5M | 51 | 1:0,49 | **64,7 %** | 71,5 % | −0,10 |
| S&P 500 | Del plan: 1:1 a 1:2 | 40 | 1:1,31 | **42,5 %** | 47,0 % | −0,10 |
| S&P 500 | El más cercano de 15M | 58 | 1:0,57 | **53,4 %** | 59,6 % | −0,10 |
| S&P 500 | El más cercano de 5M | 52 | 1:0,42 | **53,8 %** | 65,9 % | −0,17 |

El 60 a 70 % aparece con el objetivo cercano, pero la ganancia es menor que el riesgo y no compensa. Una entrada sin ventaja acertaría casi lo mismo con objetivos así de cerca: 63,1 % y 71,1 % en EUR/USD, antes de costos.

## Otras variantes

Cambios de a uno sobre las condiciones obligatorias. Salen de lo que dice el material, no de mirar los resultados.

| Variante | EUR/USD, 5M | GBP/USD, 5M | Nasdaq, 1M a 5M | S&P 500, 1M a 5M |
|---|---|---|---|---|
| Regla de las skills | 188 op., 43,1 %, −0,03R | 189 op., 37,0 %, −0,14R | 189 op., 45,5 %, +0,15R | 201 op., 36,8 %, −0,07R |
| Zona también de 15M | 273 op., 43,2 %, −0,03R | 267 op., 39,3 %, −0,09R | 263 op., 42,6 %, +0,07R | 276 op., 36,6 %, −0,08R |
| Dirección solo con 4H | 440 op., 40,9 %, −0,07R | 354 op., 38,1 %, −0,13R | 396 op., 42,9 %, +0,09R | 390 op., 36,7 %, −0,08R |
| Solo si el nivel más cercano paga 1:1 | 56 op., 39,3 %, −0,10R | 62 op., 27,4 %, −0,31R | 152 op., 40,8 %, +0,07R | 171 op., 34,5 %, −0,10R |
| Cerrar a los 15 minutos | 184 op., 45,7 %, −0,10R | 190 op., 43,2 %, −0,07R | 187 op., 47,6 %, −0,02R | 198 op., 43,4 %, −0,09R |
| Barrido de un nivel de 5M | 185 op., 44,3 %, −0,04R | 193 op., 38,3 %, −0,12R | 228 op., 46,1 %, +0,11R | 243 op., 39,9 %, −0,06R |
| Barrido de un nivel de 1M | 25 op., 32,0 %, −0,32R | 25 op., 36,0 %, −0,27R | 193 op., 45,6 %, +0,02R | 203 op., 39,4 %, −0,13R |
| Todo a la vez, con niveles de 5M y el objetivo más cercano | 758 op., 55,1 %, −0,08R | 645 op., 54,0 %, −0,10R | 874 op., 52,4 %, −0,05R | 809 op., 52,4 %, −0,08R |

Ninguna mejora en los cuatro mercados. La regla de las skills se mantiene.

## Revisión a ojo

Se miraron además 120 gráficos de EUR/USD, uno por uno, sin fecha, precio ni resultado, y se escribió la decisión antes de abrirlo:

| Decisión | Operaciones | Acierto | R por operación |
|---|---|---|---|
| Tomarla | 40 | 37,5 % | −0,22 |
| Dudosa | 49 | 42,9 % | −0,08 |
| Descartarla | 31 | 22,6 % | −0,43 |

Descartar las que venían en rango o con una vela de inversión débil ayudó. Elegir las que se veían mejor, no.

## Archivos

`resultados/<mercado>/`:

| Archivo | Contenido |
|---|---|
| `escalera.csv` | Resultado al sumar cada condición |
| `notas.csv` | Lo obligatorio y las notas A+, A y B+ |
| `objetivos.csv` | Las operaciones de P2 con objetivos de 1:0,3 a 1:3 |
| `por_anio.csv` | P2 por año |
| `cercano.csv` | Objetivo del plan y objetivo más cercano, con niveles de 15M y de 5M |
| `variantes.csv` | Los cambios de la tabla "Otras variantes" |
| `operaciones_P2.csv` | Una fila por operación, en UTC-5, con lo que decía cada temporalidad. Solo forex |

## Repetirla

```bash
pip install -r requirements.txt
python3 datos.py EURUSD_bid.csv --ask EURUSD_ask.csv --zona UTC --salida EURUSD.npz
python3 datos.py GBPUSD_bid.csv --ask GBPUSD_ask.csv --zona UTC --salida GBPUSD.npz
python3 escalera.py EURUSD.npz --otro GBPUSD.npz --desde 2016-01-01 --variantes --salida resultados/eurusd_5m
```

El repositorio no incluye precios. Dukascopy permite descargar velas de 1 minuto gratis. Para otros mercados, `--mercado nasdaq` o `--mercado sp500`; para otras velas de entrada, `--entrada 15` o `--entrada 1,2,3,5`.

## Límites

- Mide reglas escritas, no el criterio de una persona.
- Entra al minuto siguiente del cierre. A mano puede salir peor.
- Si el stop y el objetivo caen en el mismo minuto, cuenta el stop.
- Las definiciones exactas están en [`criterios-de-interpretacion.md`](../plugins/trading-ifvg/skills/convenciones/references/criterios-de-interpretacion.md). El detector de las skills y este programa dan las mismas señales: lo comprueba una prueba automática.
