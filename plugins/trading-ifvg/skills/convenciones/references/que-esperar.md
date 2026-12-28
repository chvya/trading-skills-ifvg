# Qué esperar del método

Para responder "¿es rentable?", "¿gana el 60 u 80 %?" o "¿en qué mercado va mejor?". No es parte del material de estudio: es una medición propia. Los programas y las operaciones están en la carpeta `backtest` del repositorio, fuera del plugin.

## En pocas palabras

- **El 60 a 80 % de acierto aparece cuando el objetivo está muy cerca.** Al apuntar al máximo o mínimo más próximo, como recomiendan las clases, EUR/USD acertó el 59,9 % con niveles de 15M y el 65,7 % con niveles de 5M. Pero cada ganancia fue de la mitad o un tercio de lo arriesgado, y no alcanzó.
- **Con el objetivo del plan, de 1:1 a 1:2, el acierto baja a 43,1 %.** Las dos cosas, acertar mucho y ganar más de lo que se arriesga, no se dieron en la misma operación.
- En **EUR/USD**, con todas las condiciones y después de costos, el resultado queda cerca de cero.
- En el **Nasdaq**, el mercado que opera el autor del material, salió positivo. El margen de error todavía incluye el cero y el S&P 500, que se mueve casi igual, no lo confirmó. Es una pista, no una prueba.
- Mirar 1D, 4H, la zona y 15M antes de entrar **ayudó** en el Nasdaq y en el S&P 500 con velas de 1M a 5M, y en EUR/USD con velas de 5M. En GBP/USD no se notó.

## Medición de enero de 2016 a octubre de 2026

Reglas fijas, sin criterio personal. Riesgo de 0,5 %, objetivo de 1:1 a 1:2, una ganancia o dos pérdidas por día. "Solo la entrada" es el barrido con IFVG sin mirar 1D ni 4H. "Todo lo obligatorio" son las cinco condiciones de `setup-a-mas`. "Para no perder" es el acierto que hacía falta, con los costos incluidos.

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

En el Nasdaq, de 2012 a 2015 dio parecido: 62 operaciones, 46,8 % de acierto y +0,09R.

La nota no separó de forma estable las buenas de las malas. En EUR/USD las A+ rindieron menos que las A. En el Nasdaq rindieron más de 2016 a 2026 (30 operaciones, 56,7 %), pero no de 2012 a 2015 (16 operaciones, 43,8 %).

## De dónde sale un 60 a 80 %

**1. Del objetivo más cercano.** Las mismas condiciones y entradas en 5M, cambiando solo el objetivo. "Ganancia típica" es lo que paga una operación del medio de la lista por cada 1 que arriesga:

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

Con un objetivo así de cerca, una entrada sin ninguna ventaja también acertaría mucho: 63,1 % y 71,1 % en EUR/USD, antes de costos. Un acierto alto no dice nada si no se sabe cuánto se gana en cada operación.

**2. De un número escrito en un simulador.** La clase muestra un mes con 11 días ganados y 7 perdidos, arriesgando 1 para ganar 2. Ese 61 % se ingresa a mano en una calculadora; después se cambia por 70 % y por 50 %. En EUR/USD, un objetivo fijo de 1:2 se alcanzó el 28 % de las veces.

**3. Del año que se mire.** EUR/USD en 5M, con 1D, 4H y zona en la mitad correcta:

| Año | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Acierto | 38 % | 22 % | 59 % | 35 % | 37 % | 32 % | 67 % | 53 % | 42 % | 61 % | 13 % |
| Operaciones | 13 | 23 | 32 | 20 | 19 | 22 | 21 | 17 | 26 | 31 | 8 |

**4. De contar como buena una operación que "iba bien".** Dos de cada tres avanzan la mitad del riesgo antes de tocar el stop.

## Qué falta en el material

- **Un registro.** Hay ejemplos elegidos, casi todos ganadores, pero ninguna lista de operaciones con fecha y resultado.
- **Una cifra única.** En un lugar dice 60 a 80 %, en otro 80 a 90 % y en otro más de 90 %. El módulo de hábitos dice que, con muchas operaciones, el acierto se acerca al 50 %.
- **Cómo elegir el objetivo.** En la clase se dice que hay reglas propias para eso, pero no se explican.
- **Qué nivel esperar.** A veces un mínimo de 15M y a veces uno de 1M o 3M: la respuesta de las clases es que depende.
- **Los modelos según la apertura.** Se nombran tres. Solo se desarrolla uno.
- **Cuándo entrar antes del cierre inverso.** Se menciona y no se explica.
- **El modelo de entrada completo.** Se anuncian más de 30 horas de explicación en un curso aparte.

Si alguna de esas reglas cambia el resultado, no se puede saber con estas fuentes. Lo que sí describen se probó y no cambió la conclusión: está en la sección "Otras variantes" de `backtest/README.md`.

## Cómo usar estos números

1. No repetir las tasas del material como si fueran medidas.
2. Al hablar de acierto, decir siempre con qué objetivo.
3. Miden reglas escritas, no a una persona. Quien opere necesita su propio registro (`cerrar-dia`): primero en demo, al menos 100 operaciones con las mismas reglas.
4. Una variante que gana en un mercado y un período se comprueba en otro antes de confiar en ella.
5. Un ejemplo ganador no es una prueba.
