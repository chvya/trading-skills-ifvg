---
name: analisis-macro
description: >
  Análisis de mayor a menor (macro, top-down): qué mirar y qué marcar en 1W, 1D, 4H, 1H, 15M y 5M antes de buscar una entrada. Usar con "haz el análisis
  macro", "¿qué dice el diario?", "¿por dónde empiezo?" o "¿qué miro en cada temporalidad?".
---

# Análisis macro

Se lee de la temporalidad más grande a la más chica. La grande manda: un quiebre en una temporalidad menor suele ser solo un retroceso de la mayor. No se abre 5M hasta terminar 1D y 4H.

| Orden | Temporalidad | Pregunta | Peso |
|---|---|---|---|
| 1 | **1W** | ¿Qué máximo o mínimo grande falta tomar? | Vista general |
| 2 | **1D** | ¿Hacia dónde se va a expandir la vela de hoy? | Obligatoria |
| 3 | **4H** | ¿La estructura acompaña a 1D? | Obligatoria. Es la más importante |
| 4 | **1H** | ¿Hay una zona cercana donde pueda reaccionar? | Ayuda a elegir la zona |
| 5 | **15M** (o 30M) | ¿Acompaña? ¿Qué mínimos y máximos hay cerca? | Obligatoria antes de entrar |
| 6 | **5M** | ¿Barrió y formó el IFVG? | Entrada |

## 1W

Marcar la BSL y la SSL que sigan intactas. Si 1W y 1D van a lados distintos, se trabaja con 1D y 4H, sabiendo que 1D puede ser un retroceso de 1W.

## 1D

1. **Estructura**: cuál fue el último quiebre con cierre y hacia qué lado (`estructura-mercado`).
2. **Zonas**: qué FVG de 1D pueden hacer reaccionar al precio y si los viene respetando (`fair-value-gap`).
3. **Vela de ayer**: ¿cerró sobre el máximo del día previo, bajo su mínimo o dentro del rango? Cerrar fuera indica continuación hacia ese lado.
4. **PDH y PDL**: de cuál está más cerca el precio y si ya tomó alguno. El más cercano suele ser el primer destino del día.
5. **Liquidez interna y externa**: si viene de llenar un FVG de 1D (interna), lo probable es que busque un máximo o mínimo de 1D (externa). También puede ir de un extremo externo al otro (`liquidez`).

## 4H

1. **Estructura**: qué pasó con el último mínimo que produjo el máximo más alto, o con el máximo equivalente en una bajada. Ese es el nivel protegido: si una vela de 4H cierra al otro lado, la idea se anula.
2. **Zonas**: FVG y order blocks sin usar en el camino.
3. **Equilibrio**: trazar el 50 % del último impulso de 1D o 4H. Sirven las zonas en descuento para comprar y en premium para vender (`premium-descuento`).

## 1H

Buscar un FVG u order block más preciso dentro de la zona de 1D o 4H. Que 1H vaya en contra no anula el análisis: puede ser el retroceso que lleva el precio a la zona.

## 15M o 30M

1. **Estructura**: tiene que coincidir con 1D y 4H antes de entrar. Si va en contra, esperar a que gire.
2. **Liquidez**: marcar los mínimos que el precio puede barrer si se busca comprar, o los máximos si se busca vender. Anotar EQL y EQH.
3. **Objetivo**: la liquidez del otro lado.

## 5M

Recién aquí se espera el barrido y el IFVG, y solo dentro de la ventana (`modelo-entrada`).

## El mejor escenario

Para comprar: 1D y 4H alcistas, el precio toma el PDL, reacciona en un FVG u order block de temporalidad alta y va hacia el PDH. Para vender, al revés.

Si el PDH ya se tomó antes de la sesión, es normal que el precio vuelva a equilibrar. No perseguirlo.

## Qué entregar

Una línea por temporalidad con lo que se vio, el precio y la hora. Después, la conclusión:

```
EUR/USD, 27 oct 2025, 1:00 (UTC-5)
1W   Alcista. BSL pendiente: 1,19186
1D   Alcista. El viernes cerró sobre el máximo previo. PDH 1,16490, PDL 1,16008
4H   Alcista, BOS del 24 oct. Protegido: 1,15853
1H   Alcista. FVG sin usar de 1,16156 a 1,16206, en descuento del rango de 1D
15M  Alcista. Mínimos por barrer: 1,16207 y 1,16181. Encima: 1,16322 y 1,16475
Conclusión: busco compras. Espero que tome 1,16207 o 1,16181 dentro del FVG de 1H
```

La decisión de operar o no la da `sesgo-diario`. Para obtener los datos, `analizar-mercado`. Para dibujarlos, `marcar-grafico`, con un panel por temporalidad.

## Errores frecuentes

- Empezar por 5M y buscar después una razón en 4H.
- Decir que hay un FVG de 4H que en 4H no se ve. Cada zona se comprueba en su propia temporalidad.
- Contar como FVG el hueco de un fin de semana o de un feriado.
- Proyectar varios días. El análisis es para la sesión de hoy.

Fuente: L3.8, L9.3, L9.6, L9.9, L9.11, L9.14; R12, R15, R22; V1 34:45 a 39:29.
