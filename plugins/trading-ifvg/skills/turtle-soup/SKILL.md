---
name: turtle-soup
description: >
  Aplica el modelo turtle soup: barrido de un máximo o mínimo antiguo sobre un nivel clave para ir a la liquidez externa contraria. Usar con turtle
  soup, "falsa ruptura de un máximo viejo" o "tomó el mínimo anterior y volvió".
---

# Turtle soup

Une la estructura interna con la externa: el precio toma un extremo **interno** del rango y viaja hacia la liquidez **externa** del otro lado.

- **Compra**: el precio perfora un mínimo antiguo, vuelve por encima y va hacia la BSL.
- **Venta**: el precio supera un máximo antiguo, vuelve por debajo y va hacia la SSL.

## Condiciones

1. Existe una liquidez externa clara hacia donde ir. Sin ella, no hay modelo.
2. El extremo que se barre coincide con un **nivel clave**: FVG, OB, breaker u OTE.
3. El precio muestra que rechaza ese lado: vuelve al rango.
4. Suma una SMT en el mismo punto (`smt-divergencias`).

El material nombra el OTE sin definirlo. En la escuela ICT se refiere al retroceso profundo del tramo, cerca de 62 % a 79 %. Tratarlo como dato externo.

## Variante con MSS previo

Caso de venta:

1. En temporalidad baja ya hubo un MSS a la baja.
2. El precio toca un FVG y vuelve a bajar, pero sin romper el mínimo anterior.
3. Vuelve a subir y barre el máximo que había dejado esa bajada.
4. Forma un IFVG bajista.

El máximo barrido pasa a estar **protegido**: causó el barrido y el IFVG, así que sirve de referencia para el stop. El material considera esta una de sus entradas con más confluencias.

Un BOS posterior y un FVG respetado refuerzan que el precio llegue al objetivo.

## Procedimiento

1. **Antes de la sesión**: marcar el rango, la liquidez interna y la externa. Escribir el modelo posible.
2. Bajar de temporalidad y ubicar el extremo que podría ser barrido sobre un nivel clave.
3. Esperar el barrido. No anticiparlo con una orden pendiente.
4. Confirmar con `inverse-fvg`.
5. Stop detrás del extremo barrido y objetivo en la liquidez externa.

## Diferencia con otros modelos

| | Turtle soup | `amd-power-of-three` | `mmxm` |
|---|---|---|---|
| Foco | Un nivel antiguo concreto | Las tres fases de una sesión | El ciclo completo por escalones |
| Destino | Liquidez externa contraria | Lado contrario al barrido | Consolidación de origen |

Fuente: L9.4, L9.5.
