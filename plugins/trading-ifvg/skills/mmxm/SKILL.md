---
name: mmxm
description: >
  Identifica el Market Maker Model (MMXM) de compra o venta: consolidación, tramo por escalones hasta una zona de 4H o 1H, giro con barrido y regreso a
  la liquidez de origen. Usar con MMXM, "smart money reversal" o "curva de compra y venta".
---

# MMXM

Modelo que describe un ciclo completo: el precio sale de una consolidación, avanza por escalones hasta una zona de temporalidad alta, gira y regresa a la liquidez que dejó atrás.

Se apoya en tres ideas: el precio busca liquidez, llena ineficiencias y equilibra premium con descuento.

## Modelo de compra

1. **Consolidación original**: rango que deja máximos iguales (EQH) arriba.
2. **Tramo bajista**: el precio rompe a la baja en escalones. Cada pausa deja otro máximo, que será liquidez en el regreso.
3. **Giro**: toma la SSL y entra en un POI de temporalidad alta. Suele hacer un falso rebote y un segundo barrido.
4. **Confirmación**: IFVG. Algunos esperan el MSS; el material se conforma con el IFVG.
5. **Regreso**: el precio recorre los escalones hasta los EQH.

El modelo de venta es el inverso: sube por escalones, gira en una zona cara y vuelve a los EQL.

## Condiciones

- El giro ocurre en un POI de 4H o 1H.
- Hubo toma de liquidez en el extremo.
- Hay IFVG en temporalidad baja (`inverse-fvg`).
- **SMT** en el giro como confirmación adicional (`smt-divergencias`).
- El objetivo final, la liquidez externa de origen, sigue intacto.

No hacen falta máximos iguales exactos: un máximo o mínimo muy claro también sirve como destino.

## Qué no hacer

- Vender mientras la liquidez externa de arriba (EQH) siga intacta en un modelo de compra: el precio está en descuento y puede continuar.
- Contar el modelo como completo antes del giro. Hasta la confirmación, un tramo por escalones es solo una tendencia.

## Relación con el setup A+

Cuando la dirección de la temporalidad alta coincide con la de la baja en el giro, el material lo llama **A+**. Es una definición más corta que la lista de siete de `setup-a-mas`, que es la que se usa aquí. También afirma que, junto con el IFVG, supera el 90 % de acierto. Es una declaración sin registro que la respalde en estas fuentes, y no debe repetirse como dato medido.

## Procedimiento

1. En 1H o 4H, ubicar la consolidación original y sus extremos.
2. Contar los escalones y marcar el extremo que dejó cada uno.
3. Señalar el POI al que se dirige el tramo.
4. En el POI, esperar barrido, SMT e IFVG.
5. Objetivo final: los EQH o EQL de la consolidación original. **Interpretación**: los escalones sirven de parciales solo si el plan los permite.

Fuente: L4.4.
