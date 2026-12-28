# Ejemplos comprobados

Los casos 1 a 5 son operaciones que muestra el material, contrastadas con datos históricos de 1 minuto. Fueron elegidas por su autor y todas ganaron: **no** indican con qué frecuencia funciona el modelo. Los casos 6 y 7 son propios, con el análisis completo de 1D a 5M: uno gana y otro pierde con las mismas reglas.

En los casos 1 a 5 las horas son de Nueva York. "Detector" es la lectura automática de `analizar-mercado`.

## 1. EUR/USD, 7 feb 2024, 2M, venta

| Elemento | Dato |
|---|---|
| Nivel barrido | 1,0778 (máximo de las 9:00) |
| Extremo | 1,0780 a las 10:41 |
| FVG alcista | 1,07757 a 1,07770 |
| Vela que invierte | 10:42, cierra en 1,07753 |
| Entrada | 1,07754 (detector: 1,07754) |
| Stop | 1,07783, sobre la vela que invierte (detector: 1,07785) |
| Objetivo | 1,07643 (detector: 1,07643) |

## 2. EUR/USD, 27 feb 2024, 5M, venta, sesión de Londres

| Elemento | Dato |
|---|---|
| Nivel barrido | 1,08626 |
| FVG alcista | 1,08608 a 1,08622 |
| Vela que invierte | 3:50, cierra en 1,08584 |
| Entrada | 1,08583 (detector: 1,08583) |
| Stop | 1,08633, sobre la vela que invierte (detector: 1,08634) |
| Objetivo | 1,08469, mínimos iguales (detector: 1,08470) |

En 5M había otro FVG más abajo, separado por un retroceso. No se contó como doble.

## 3. NQ, 7 feb 2024, 2M, venta

| Elemento | Dato |
|---|---|
| Nivel barrido | 17 853,50 |
| FVG alcista | 17 837,75 a 17 844,50 |
| Vela que invierte | 12:20, cierra en 17 832,00 |
| Entrada | 17 832,00 (detector: igual) |
| Stop | 17 846,25 (detector: igual) |
| Objetivo | 17 802,25 (detector: igual) |

## 4. NQ, 5 feb 2024, 5M, compra

- Barrido de mínimos y extremo en 17 554,25.
- Dos FVG bajistas seguidos: 17 602,00 a 17 606,50 y 17 583,50 a 17 599,50.
- Vela de las 11:05, cierra en 17 616,00, por encima de ambos.
- Entrada en 17 613,50, stop en 17 584,25, objetivo en 17 719,50.

Con la regla estricta, 5M queda invalidado por FVG doble. El ejemplo muestra que en la práctica se los trató como una sola zona. Es una contradicción del material, registrada en `criterios-de-interpretacion.md` (skill `convenciones`).

Los casos 3 y 4 ocurrieron después de las 11:00. Con la ventana del plan vigente no se habrían tomado.

## 5. NQ, 28 ago 2024, 1M, venta

- Precio bajo tendencia de temporalidad mayor, barrido de un máximo a la apertura (9:30), sobre el NYMO.
- FVG alcista de 19 626,25 a 19 640,75.
- Vela de las 9:35, cierra en 19 619,75. Entrada en ese precio (detector: igual).
- Stop en 19 652,50 y objetivo en 19 441,50, la SSL externa.

## 6. EUR/USD, 27 oct 2025, 5M, compra, A+ (gana)

Horas en UTC-5.

| Elemento | Dato |
|---|---|
| 1D | Alcista. El viernes cerró sobre el máximo del día previo |
| 4H y 1H | Alcistas, BOS del 24 oct. Protegido de 4H: 1,15853 |
| 15M | Alcista |
| Zona | FVG de 1H de 1,16156 a 1,16206, en descuento del rango de 1D |
| Nivel barrido | 1,16181, a las 3:01 |
| Extremo | 1,16176 a las 3:09, dentro del FVG de 1H |
| SMT | GBP/USD no perdió su mínimo equivalente |
| NYMO | 1,16276: la entrada queda debajo, lado correcto para comprar |
| FVG bajista | 5M, de 1,16233 a 1,16240 |
| Vela que invierte | Cierra a las 3:20 en 1,16272 |
| Entrada, stop y objetivo | 1,16274, 1,16176 y 1,16470, tope de 1:2 |
| Resultado | Llegó al objetivo a las 6:57: **+1,94R** después de costos |

Antes del objetivo había un máximo en 1,16321 y un FVG contrario de 1H. El precio los superó.

## 7. EUR/USD, 10 oct 2023, 5M, venta, A+ (pierde)

Horas en UTC-5.

| Elemento | Dato |
|---|---|
| 1D | Bajista, BOS del 2 oct. La vela de ayer cerró dentro del rango previo |
| 4H | Bajista. Protegido: 1,06169 |
| 1H | Alcista: era el retroceso que llevó el precio a la zona |
| 15M | Bajista |
| Zona | FVG de 1H de 1,05922 a 1,05973, en premium de los rangos de 4H y 1D |
| Nivel barrido | 1,05953, a las 8:15 |
| Extremo | 1,05968 a las 8:15 |
| SMT | GBP/USD no superó su máximo equivalente |
| FVG alcista | 5M, de 1,05902 a 1,05937 |
| Vela que invierte | Cierra a las 8:25 en 1,05877 |
| Entrada, stop y objetivo | 1,05878, 1,05971 y 1,05742. Pagaba 1:1,46 |
| Resultado | Stop a las 9:00: **−1,06R** |

Cumplía las siete confluencias y no tenía obstáculos antes del objetivo. Una nota alta no asegura el resultado de una operación.

## Qué se aprende

- En los ejemplos del material, el stop se puso detrás de la **vela que invierte** o del último swing menor, no siempre detrás del extremo del barrido.
- El objetivo fue una liquidez clara, a veces más lejos que la más cercana.
- La relación riesgo-beneficio de esos ejemplos (de 2 a 5) es mayor que la del plan actual (de 1 a 2).
