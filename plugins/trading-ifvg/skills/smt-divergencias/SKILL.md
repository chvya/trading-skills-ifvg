---
name: smt-divergencias
description: >
  Detecta divergencias SMT entre mercados correlacionados (NQ con ES, EUR/USD con GBP/USD) y usa el DXY como factor del sesgo. Usar con "¿hay SMT?",
  "¿qué hace el DXY?", "¿GBP/USD confirma?" o al revisar un barrido.
---

# SMT y factores externos

Dos mercados que normalmente se mueven juntos dejan de coincidir en un extremo. Uno toma la liquidez y el otro no. Es un indicio de que el movimiento no tiene respaldo.

## Pares de comparación

| Mercado operado | Comparar con | Correlación |
|---|---|---|
| NQ / MNQ | ES / MES | Directa |
| EUR/USD | GBP/USD | Directa |
| EUR/USD | DXY | **Inversa** |

## Detección

**Para compras**

1. EUR/USD hace un mínimo más bajo y barre la SSL.
2. En el mismo momento, GBP/USD **no** pierde su mínimo equivalente.
3. Hay SMT alcista. También vale al revés: lo barre el otro y el operado no.

**Para ventas**: uno supera su máximo y el otro no.

Comparar siempre el mismo par de swings, en la misma temporalidad y con las horas alineadas. En el material aparecen ejemplos en 3M y 5M.

## Uso

- Es **confirmación**. Requiere barrido, zona e IFVG.
- Forma parte del `setup-a-mas` y del giro en `mmxm`.
- Si la SMT aparece sin ninguna zona de interés, anotarla y no operar por ella.

## DXY como factor externo

1. Mirar el DXY en 4H y bajar a 15M.
2. Definir si 15M va a favor de 4H o en retroceso.
3. Si 4H es bajista y 15M alcista, el dólar está en retroceso: por el momento se espera fuerza del dólar, es decir, presión a la baja en EUR/USD y GBP/USD.
4. Contrastar esa lectura con el sesgo del par. **Interpretación**: si se contradicen, bajar la confianza.

## Procedimiento

1. Abrir ambos gráficos con la misma temporalidad.
2. Marcar en cada uno el último extremo relevante anterior al barrido.
3. Registrar cuál lo superó y cuál no, con precio y hora.
4. Responder: SMT a favor, sin SMT o sin datos.

Fuente: L4.1, L9.11.
