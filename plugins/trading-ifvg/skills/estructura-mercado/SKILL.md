---
name: estructura-mercado
description: >
  Determina la tendencia y marca BOS, ChoCH y MSS con reglas de cierre; separa impulso de retroceso y explica el orderflow. Usar con "marca la
  estructura", "¿estamos alcistas?", "¿es un BOS o un ChoCH?" o antes de buscar zonas o entradas.
---

# Estructura de mercado

Responde dos preguntas: hacia dónde va el precio y qué nivel cambiaría esa lectura.

## Tendencia

| Estado | Condición |
|---|---|
| Alcista | Máximos más altos (HH) y mínimos más altos (HL). Mínimo: dos mínimos crecientes seguidos |
| Bajista | Mínimos más bajos (LL) y máximos más bajos (LH). Mínimo: dos máximos decrecientes seguidos |
| Lateral | Máximos y mínimos a la misma altura |

Un tercer máximo o mínimo en la misma dirección confirma mejor la tendencia.

**Manda el último cierre que rompió**: un BOS o un ChoCH fija la tendencia hasta que otro cierre la cambie. Un tramo de máximos y mínimos decrecientes dentro de una tendencia alcista es un retroceso mientras no pierda el nivel protegido.

- **Impulso**: tramo que crea el nuevo extremo. **Retroceso**: tramo que equilibra el precio antes de seguir.
- El objetivo es operar el impulso. Su recorrido es mayor que el del retroceso.
- En lateral no se opera. Se espera a que el precio tome un extremo del rango (`amd-power-of-three`).

## BOS: continuidad

En tendencia alcista, una vela **cierra** por encima del último máximo. En bajista, cierra por debajo del último mínimo.

- Confirma el rango y la zona de interés: el tramo que rompió pasa a ser el que se mide (`premium-descuento`) y donde se busca el `order-block`.
- Si solo pasa la mecha, no hay BOS. Puede ser un barrido (`liquidez`).
- Después del BOS, el mínimo que originó ese nuevo máximo pasa a ser el **nivel protegido**. **Interpretación**: es el punto más bajo entre el máximo roto y la vela que lo rompió.

## ChoCH: cambio de carácter

En tendencia alcista, una vela cierra por debajo del nivel protegido, es decir, del mínimo que generó el último máximo más alto. En bajista, cierra por encima del máximo que generó el último mínimo más bajo.

**No es un ChoCH**

- Perder un mínimo intermedio que no llegó a generar un nuevo máximo.
- Cruzar el nivel solo con la mecha.

**Aviso previo**: si el precio intenta un nuevo máximo y no lo logra, hay un indicio de ChoCH. Todavía falta el cierre que lo confirma.

## MSS

El material llama MSS al quiebre contrario, en cualquier temporalidad: lo marca en 4H, 1H y 15M. Se valida igual que el ChoCH.

En 1M a 3M, después de tomar liquidez, lo usa además como entrada alternativa cuando no se forma un IFVG (`modelo-entrada`).

## Procedimiento para marcar

1. Elegir la temporalidad y usar solo velas cerradas.
2. Marcar los swings de 3 velas.
3. Buscar el último cierre que rompió un swing y su sentido.
4. Anotar el nivel protegido: el swing donde nació el tramo que rompió.
5. Etiquetar los cierres siguientes: BOS si rompen a favor, ChoCH si pierden el nivel protegido.
6. Entregar: tendencia, último evento con precio y hora, nivel protegido y siguiente nivel a romper.

`analizar-mercado` incluye un detector que hace estos pasos a partir de velas, y `marcar-grafico` los dibuja.

## Entre temporalidades

- El mercado es fractal: la misma lectura aplica a cualquier temporalidad.
- Un BOS en una temporalidad menor, contrario a la mayor, se lee como **retroceso** de la mayor.
- 1D distinto de 1W: el material dice dos cosas. Aquí se opera con 1D y 4H, y 1W solo da contexto (`criterios-de-interpretacion.md`, skill `convenciones`).
- 4H es la referencia que el material pide respetar siempre. La estructura de 15M o 30M debe coincidir con la dirección antes de buscar la entrada.

**Orderflow**: es la secuencia de zonas respetadas. Mientras cada demanda sostiene al precio y aparecen BOS alcistas, el flujo es comprador. Cuando una zona falla y llega un ChoCH, el flujo cambia. Pesa más en temporalidades altas, sobre todo 4H, y cambia todo el tiempo en las bajas. Preparar siempre dos escenarios y operar el más probable.

## Estructura interna y externa

- **Externa**: los extremos del rango mayor, el mínimo que generó el último máximo y el máximo vigente.
- **Interna**: los swings que se forman dentro de ese rango.
- Las mejores operaciones alinean las dos: el precio toma liquidez externa y la estructura interna gira a favor.

## Fases de una tendencia

- Alcista: acumulación, participación, distribución.
- Bajista: distribución, participación, pánico.

Son fases de la teoría de Dow. No confundir con las tres fases de `amd-power-of-three`.

## Salida esperada

```
EUR/USD 4H, 28 dic 2026, 0:22 (UTC-5)
Tendencia: bajista
Último evento: BOS bajista, cierre 1,07218, vela del 16 dic 5:00
Nivel protegido: 1,07783 (un cierre encima sería ChoCH)
Siguiente nivel: 1,06629
```

Fuente: L2.3 a L2.6, L3.8, L4.5, L9.3, L9.9, L9.11, L9.14; R12; V1 34:45 a 39:29.
