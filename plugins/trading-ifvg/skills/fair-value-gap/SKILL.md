---
name: fair-value-gap
description: >
  Identifica Fair Value Gaps (FVG, imbalance, BISI, SIBI) y dice si siguen vigentes, llenos, respetados o invalidados. Usar con "¿qué FVG hay en 1H?",
  "¿hay imbalance?" o "¿respetó el FVG?". Para el FVG invertido, usar inverse-fvg.
---

# Fair Value Gap

Vacío que deja un movimiento rápido entre tres velas. Un lado dominó tanto que el otro no pudo negociar esos precios, y el mercado tiende a volver para equilibrarlos.

## Detección

Con tres velas seguidas:

- **FVG alcista (BISI)**: el mínimo de la tercera queda **por encima** del máximo de la primera. Zona: de `máximo₁` a `mínimo₃`.
- **FVG bajista (SIBI)**: el máximo de la tercera queda **por debajo** del mínimo de la primera. Zona: de `máximo₃` a `mínimo₁`.

Si las mechas de la primera y la tercera se cruzan o se tocan, el precio fue eficiente y no hay FVG. Existe recién al cerrar la tercera vela.

## Estados

| Estado | Condición |
|---|---|
| Vigente | Nadie volvió a la zona |
| Tocado | La mecha entró sin recorrerla completa |
| Lleno | El precio recorrió toda la zona |
| Respetado | Entró y ningún cuerpo cerró al otro lado. Favorece que el movimiento siga |
| Invalidado | Un cuerpo **cerró** al otro lado. Pasa a ser un `inverse-fvg` |

Una mecha que atraviesa la zona no la invalida.

## Usos

1. **Punto de interés**: zona donde esperar la reacción antes de buscar la entrada. Valen los de **1D, 4H y 1H**. En la clase también se usa uno de 15M, que aquí solo cuenta como apoyo.
2. **Lectura de dirección**: si el precio respeta los FVG alcistas y rompe los bajistas, la intención es compradora.
3. **Objetivo**: un FVG sin llenar en el camino puede ser el cierre de la operación o un parcial. También puede frenar el precio antes de un objetivo más lejano.
4. **Liquidez interna** en 1D (`liquidez`).

No es una orden de entrada por sí solo. El material dejó de entrar en el primer toque porque tenía menos probabilidad que esperar la validación o la inversión.

## Procedimiento

1. Marcar los FVG de la temporalidad pedida, del más reciente al más antiguo.
2. Descartar los llenos y los invalidados. Uno tocado sigue sirviendo hasta que se llena.
3. Anotar piso, techo y 50 % de cada uno.
4. Ubicarlos frente al rango: en compras interesan los que están en descuento (`premium-descuento`).
5. Un FVG no obliga al precio a volver enseguida. Puede quedar abierto mucho tiempo.

**Interpretación**: para no contar vacíos insignificantes, el detector exige un tamaño mínimo de 0,3 pips en EUR/USD y 0,005 % del precio en índices (1 punto con el NQ en 20 000). El material solo pide que sea claro.

Con velas en archivo, el detector de `analizar-mercado` los lista por temporalidad. Para dibujarlos, `marcar-grafico`.

## Errores frecuentes

- Marcar la zona con los cuerpos: se usa mecha contra mecha.
- Contar un FVG con la tercera vela abierta.
- Marcar como FVG de 4H o 1H el hueco de un fin de semana o de un feriado. Las tres velas tienen que ser seguidas.
- Dibujar en 5M un FVG de 4H. Ahí no se ven sus tres velas: se marca en 4H.
- Ignorar que hay varios seguidos: para la entrada, eso cambia la temporalidad que se debe mirar (`inverse-fvg`).

Fuente: L3.4, L4.2, L9.6, L9.9; V2 27:06 a 32:23.
