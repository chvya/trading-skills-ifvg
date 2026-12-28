---
name: order-block
description: >
  Marca y valida order blocks, oferta y demanda y breaker blocks: qué vela tomar, cinco requisitos, extremo o decisional, mitigación. Usar con "marca el
  order block", "¿este OB es válido?", "¿cuál elijo?", "¿ya está mitigado?" o "¿es un breaker?".
---

# Order block

Zona donde se originó un movimiento que rompió estructura. Es una versión refinada de la oferta y la demanda: el precio puede volver a ella para completar órdenes pendientes.

## Qué vela marcar

La **última vela contraria** antes del movimiento que rompe estructura.

- Para comprar: la última vela bajista antes de la subida.
- Para vender: la última vela alcista antes de la bajada.

El material nombra el OB por el color de esa vela: "bajista" es el que sirve para comprar. Para evitar confusiones, decir siempre **OB de compra** u **OB de venta**.

**Zona**: rectángulo de mecha a mecha de esa vela. También se acepta abarcar todo el último tramo contrario entre la toma de liquidez y la ruptura.

## Cinco requisitos

| # | Requisito | Skill de apoyo |
|---|---|---|
| 1 | El movimiento que salió de la zona dejó un FVG | `fair-value-gap` |
| 2 | Ese movimiento provocó un BOS o un ChoCH con cierre | `estructura-mercado` |
| 3 | **Antes de formarse**, el precio tomó liquidez | `liquidez` |
| 4 | **Antes de volver a tocarlo**, el precio toma otra liquidez (inducement) | `liquidez` |
| 5 | No fue mitigado: el precio todavía no regresó | — |

El color de la vela importa menos que cumplir estas condiciones.

- Falta el 4 y el OB está cerca del precio: puede ser usado como liquidez para llegar a la zona extrema.
- El precio gira en un FVG antes de llegar al OB: ese giro deja liquidez que luego puede llevarlo al OB.

## Extremo o decisional

- **Extremo**: la última vela contraria en el origen de todo el movimiento, junto al máximo o mínimo.
- **Decisional**: la última vela contraria justo antes de la ruptura.

El decisional se toca antes y exige más: sin liquidez previa, preferir el extremo. Aplica a cualquier temporalidad.

El detector de `analizar-mercado` marca el **extremo**: la última vela contraria hasta el mínimo o máximo donde nació el tramo, ampliada hasta ese punto. Comprueba los requisitos 1, 2, 3 y 5. **Interpretación**: da por cumplido el 3 si la vela del extremo barrió a la anterior. El 4 se revisa a mano.

## Mitigación

Un OB sirve una vez. Después del primer toque se considera usado y deja de ser zona de interés. Lo mismo vale para zonas de oferta y demanda.

## Oferta y demanda

- **Demanda**: zona bajo el precio con interés comprador. **Oferta**: zona sobre el precio con interés vendedor.
- Las que pesan para la dirección del día son las de 1D, 4H y 1H.
- Mientras las demandas se respeten y haya BOS alcistas, se siguen buscando compras.

## Breaker block

Un OB o un swing que **falló**: el precio lo rompió con cierre y ahora lo prueba desde el otro lado.

- Venta: el mínimo que había generado un máximo más alto se rompe a la baja. Al volver, actúa como resistencia.
- Compra: caso inverso.
- También puede ser el swing que causó el barrido, usado después como POI.

**Unicorn**: breaker y FVG en la misma zona. Es una de las combinaciones preferidas del material, y mejora si además está en la mitad correcta del rango y hubo barrido.

## Procedimiento

1. Partir de un BOS o ChoCH ya marcado.
2. Volver al origen del tramo y ubicar la última vela contraria.
3. Revisar los cinco requisitos y anotar cuáles se cumplen.
4. Marcar extremo y decisional si hay dos candidatos.
5. Entregar la zona con precios, temporalidad, requisitos cumplidos y qué cierre la invalida. Para dibujarla, `marcar-grafico`.

La zona indica **dónde** esperar. La entrada la da `inverse-fvg`.

Fuente: L3.1, L3.5, L9.10.
