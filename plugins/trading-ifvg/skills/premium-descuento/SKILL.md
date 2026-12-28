---
name: premium-descuento
description: >
  Ubica el precio en un rango con el 50 % y Fibonacci, y dice si está caro o barato. Usar con "¿está en descuento?", "¿está caro para comprar?", "traza
  el fibo", "¿dónde está el equilibrio?" o al comparar dos zonas.
---

# Premium y descuento

El 50 % de un rango es el **equilibrio (EQ)**. Divide el tramo en una mitad cara y una barata.

| Operación | Mitad correcta | Motivo |
|---|---|---|
| Compra | **Debajo** del 50 % (descuento) | Se compra barato y el stop queda más cerca |
| Venta | **Encima** del 50 % (premium) | Se vende caro |

Entrar en la mitad equivocada deja poco recorrido y aumenta la probabilidad de servir de liquidez.

## Cómo trazarlo

1. Elegir el último impulso con ruptura de estructura (`estructura-mercado`).
2. En tendencia alcista: del mínimo que originó el impulso al máximo. En bajista: del máximo al mínimo.
3. Marcar 50 %, 61,8 % y 78,6 % del retroceso.
4. Buscar FVG u OB que caigan más allá del 50 %.

Un retroceso superior al 50 % ya está en la zona de interés, en compras y en ventas.

**Cuidado con las etiquetas**: el material mide el porcentaje de **retroceso** y llama "descuento" a todo lo que pasa del 50 %, también para vender. Por eso en los gráficos bajistas la mitad superior dice "descuento", en el sentido de "buen precio para entrar". Aquí se usa siempre la convención de la tabla.

## Temporalidades

- El rango se traza en **1D o 4H** para elegir la zona, y en 15M para afinar.

## Peso dentro del método

- Es una confluencia: sube la nota, no es obligatoria. Primero va la estructura.
- Es uno de los elementos del `setup-a-mas`.
- La combinación buscada es: toma de liquidez, ruptura de estructura y FVG en la mitad correcta.
- Una zona que reacciona **antes** del 50 % suele ser una trampa que genera liquidez. Esperar la que está más allá.

## Salida esperada

```
EUR/USD, 28 dic 2026, 0:22 (UTC-5)
Rango 4H: 1,06629 a 1,07783 (impulso bajista)
Equilibrio: 1,07206
Precio: 1,06856, al 20 % del rango
Para vender: mitad equivocada; esperar por encima de 1,07206
```

Fuente: L3.7, L9.9.
