---
name: liquidez
description: >
  Ubica dónde se acumulan los stops (BSL, SSL, EQH, EQL, PDH, PDL, sesiones, inducement) y distingue un barrido de una ruptura. Usar con "marca la
  liquidez", "¿qué nivel va a buscar el precio?", "¿fue un liquidity sweep?" o al elegir el objetivo.
---

# Liquidez

Son las órdenes en reposo: stops de quienes ya están dentro y órdenes pendientes de quienes quieren entrar. Las instituciones las necesitan como contrapartida, por eso el precio tiende a visitar esos niveles.

- **BSL** (compradora): sobre los máximos. Ahí están los stops de quienes vendieron.
- **SSL** (vendedora): bajo los mínimos. Ahí están los stops de quienes compraron.

## Dónde marcarla

| Nivel | Detalle |
|---|---|
| Swing visible | Máximo o mínimo claro en 15M o 30M |
| EQH / EQL | Dos o más extremos casi al mismo precio. Suelen ser el objetivo final |
| PDH / PDL | Máximo y mínimo del día anterior |
| Extremos de sesión | Asia y Londres. Asia suele crear la liquidez que toman Londres o Nueva York |
| Bordes de un rango | Ambos lados acumulan órdenes |
| Línea de tendencia | Los stops se escalonan detrás de los puntos que la forman |
| Data high / data low | Mechas de la vela de una noticia importante (`noticias-alto-impacto`) |

Un nivel vale mientras esté **intacto**. Una vez barrido, deja de ser objetivo.

## La regla central

- Para comprar, el precio tiene que tomar antes un **mínimo**.
- Para vender, tiene que tomar antes un **máximo**.
- El objetivo es la liquidez del lado contrario.

Sin esa toma previa, lo más probable es que la entrada propia sea la liquidez que falta.

## Barrido o ruptura

| | Barrido (sweep) | Ruptura (BOS / ChoCH) |
|---|---|---|
| Qué cruza el nivel | La mecha, sin desplazamiento | El cierre del cuerpo, con desplazamiento |
| Qué sigue | Giro en sentido contrario | Continuación |
| Cómo se opera | Esperar la confirmación contraria | No operar en contra |

**Interpretación**: también se acepta como barrido un cierre breve que vuelve. En el ejemplo de EUR/USD de L7.3 dos velas de 5M cierran sobre el máximo antes del giro.

Mientras no haya confirmación, un barrido y una ruptura se ven igual. La confirmación es el `inverse-fvg`; un MSS solo si el plan lo admite (`modelo-entrada`).

## Qué barrido vale más

1. Uno que ocurre **dentro de un punto de interés** (FVG, OB o BB de temporalidad alta). En la clase de preguntas, este es el filtro que más se destaca.
2. Uno que toma un nivel evidente: PDH, PDL, EQH, EQL o extremo de sesión.
3. Uno que va a favor del sesgo del día.

La temporalidad del nivel depende del contexto: a veces hace falta un extremo de 15M y otras alcanza uno de 1M o 3M.

## Interna y externa

- **Externa (ERL)**: máximos y mínimos que limitan el rango, sobre todo en 1D.
- **Interna (IRL)**: todo lo que queda dentro del rango, tanto los FVG como los máximos y mínimos menores.
- El precio alterna: después de llenar un FVG interno suele buscar un extremo externo. Muchas veces también va de un extremo externo al otro.
- Antes de cada sesión, anotar de cuál viene y hacia cuál apunta. Es insumo de `sesgo-diario`.

## Inducement

Es la liquidez que se forma **antes** de llegar a la zona de interés. Atrae a quienes entran temprano y el precio la toma de camino.

- Un OB sin liquidez previa delante es más débil: el propio OB puede ser la liquidez (`order-block`).
- Una toma interna también sirve: si el precio no alcanzó el extremo del día, pero barrió liquidez interna, entró en un FVG u OB y formó un IFVG, la secuencia es válida.

## Procedimiento

1. En 1D: PDH, PDL y swings intactos.
2. En 1H y 4H: EQH, EQL y extremos del rango.
3. En 15M o 30M: swings intactos cercanos al precio de apertura de la ventana.
4. Clasificar cada nivel: ya tomado, intacto encima o intacto debajo.
5. Señalar el más cercano a favor del sesgo (objetivo) y el que conviene ver barrido antes de entrar.

Con velas en archivo, el detector de `analizar-mercado` lista los niveles de 15M sin tomar. Para dibujarlos, `marcar-grafico`.

Fuente: L3.2, L3.3, L3.6, L4.3, L9.4, L9.6, L9.9; R13; V1 40:14 a 44:33; V2 15:58 a 18:42, 36:42 a 37:49.
