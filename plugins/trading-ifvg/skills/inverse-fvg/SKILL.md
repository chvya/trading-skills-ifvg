---
name: inverse-fvg
description: >
  Valida un Inverse Fair Value Gap (IFVG), la confirmación de entrada del método: FVG único en el camino al barrido y cierre de cuerpo al otro lado.
  Usar con "¿esto es un IFVG?", "¿ya se invirtió?", "¿en qué temporalidad lo miro?" o "¿ya puedo entrar?".
---

# Inverse Fair Value Gap

Un FVG que el precio atravesó con un cierre de cuerpo. Muestra que el movimiento que lo creó perdió el control y que el precio puede buscar la liquidez contraria.

- **IFVG alcista** (compra): una vela cierra **por encima** de un FVG bajista.
- **IFVG bajista** (venta): una vela cierra **por debajo** de un FVG alcista.

## Requisitos

1. Hubo una toma de liquidez previa. Para comprar, un mínimo; para vender, un máximo.
2. En el camino hacia esa liquidez quedó **un solo FVG claro**.
3. Una vela **cierra con el cuerpo** al otro lado de ese FVG. La mecha no cuenta, y que la vela tenga mecha no la anula.
4. El cierre es de la **misma temporalidad** en que se marcó el FVG. No vale un cierre de 3M sobre un FVG de 5M.
5. No hace falta que se forme un FVG nuevo en sentido contrario. Si aparece, suma.

## Si hay dos FVG seguidos

Dos vacíos encadenados en el mismo desplazamiento invalidan la lectura en esa temporalidad. Subir: de 1M a 2M, 3M o 5M, hasta ver uno solo. Si en 5M siguen siendo varios, no hay entrada.

**Interpretación**: se consideran seguidos cuando comparten velas, es decir, cuando el segundo se completa hasta dos velas después del primero. Un FVG anterior, separado por un retroceso, no invalida: se toma el más cercano al extremo barrido. Esta lectura reproduce las entradas de ejemplo del material.

## Elegir la temporalidad

- El material admite 1M, 2M, 3M y 5M, recomienda de 1M a 3M para aprender y pide usar la que muestre un FVG único y evidente.
- **Interpretación**: aquí se empieza en **5M**. El stop queda más ancho y el spread pesa menos, sobre todo en forex. Quien prefiera una menor la escribe en su `plan-trading`.
- Antes de mirar 5M tienen que estar listos 1D, 4H y la zona (`analisis-macro`).

## Cuándo entrar

En el cierre de la vela que invierte, con orden de mercado. No se espera otra vela de confirmación. Si ese cierre queda tan lejos que el objetivo cercano no paga el riesgo, se deja pasar (`stop-y-objetivo`).

El retesteo del FVG invertido es un segundo momento posible y sirve para sumar la segunda mitad de la posición (`modelo-entrada`).

## Procedimiento de validación

1. Pedir o leer las velas de la temporalidad: apertura, máximo, mínimo y cierre.
2. Ubicar el extremo del barrido y su hora.
3. Listar los FVG contrarios a la entrada formados en el tramo que llegó a ese extremo.
4. Comprobar que el más cercano al extremo no tenga otro pegado.
5. Buscar el primer cierre al otro lado. Anotar hora y precio.
6. Responder con uno de estos estados:

| Estado | Significado |
|---|---|
| Confirmado | Se cumplen los cinco requisitos |
| En formación | Hay barrido y FVG único, falta el cierre |
| Inválido | FVG doble, sin barrido previo, solo mecha o temporalidad distinta |

## Ejemplo verificado

EUR/USD, 27 de febrero de 2024, 5M, sesión de Londres:

- Barrido del máximo de 1,08626.
- FVG alcista único entre 1,08608 y 1,08622.
- La vela de las 03:50 cierra en 1,08584, por debajo del FVG.
- Entrada en venta en 1,08583 y objetivo en 1,08469. El precio llegó al objetivo.
- El material puso el stop en 1,08633, detrás de la vela que invierte. El extremo del barrido estaba más arriba, en 1,08659: con la regla principal de `stop-y-objetivo`, el RR baja de 1:2,3 a 1:1,5.

Un ejemplo ganador muestra la forma, no la frecuencia con que funciona.

Fuente: L4.2, L7.1 a L7.3, L9.11; R15; V2 13:23 a 13:51, 18:47 a 19:03, 30:04 a 34:23.
