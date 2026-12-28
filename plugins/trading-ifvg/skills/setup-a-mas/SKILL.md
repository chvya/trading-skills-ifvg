---
name: setup-a-mas
description: >
  Califica una oportunidad (A+, A, B+, B) con siete confluencias: sesgo, zona, estructura de 15M, descuento, barrido, IFVG y SMT. Usar con "¿qué nota le
  pones?", "¿es un A+?", "¿cuántas confluencias tiene?" o "¿vale la pena?".
---

# Setup A+

Un A+ reúne todas las confluencias. Cada una viene de un tema distinto del método: una operación no se justifica con un solo concepto.

## Lista de siete

| # | Confluencia | Se cumple cuando | Skill |
|---|---|---|---|
| 1 | **Sesgo del día** * | 1D y 4H van al mismo lado y ayer no cerró en contra | `sesgo-diario` |
| 2 | **Reacción en una zona** * | El barrido llega a un FVG, OB o BB de **1D, 4H o 1H** sin usar | `fair-value-gap`, `order-block` |
| 3 | **Estructura de 15M** * | Su último BOS o ChoCH va a favor. Mejor si dejó un FVG | `estructura-mercado` |
| 4 | Mitad correcta del rango | La zona está en descuento (compra) o en premium (venta) del rango de 4H o 1D | `premium-descuento` |
| 5 | **Toma de liquidez** * | Barrió un mínimo (compra) o un máximo (venta) | `liquidez` |
| 6 | **IFVG** * | Cierre al otro lado de un único FVG, en 5M o menos | `inverse-fvg` |
| 7 | SMT | EUR/USD con GBP/USD, o NQ con ES | `smt-divergencias` |

\* Obligatorias. Si falta una, no se opera.

## Nota

| Nota | Condición |
|---|---|
| **A+** | Siete de siete |
| **A** | Las cinco obligatorias y una de las otras dos |
| **B+** | Solo las cinco obligatorias |
| **B** | Falta una obligatoria. Se anota para aprender, no se opera |

**Interpretación**: el material nombra las cuatro notas y da la lista del A+, pero no dice dónde corta cada una. Pide que cada persona construya sus propias confluencias. Esta tabla es una propuesta para poder medir.

## Qué nota se puede operar

| Plan | Notas que autoriza | Riesgo |
|---|---|---|
| Marzo de 2024 | Solo A+ | Hasta 1,5 % |
| Septiembre de 2024 | A y A+ | 0,5 % y 1 % |
| Diciembre de 2026 | No usa notas. Pide dirección, liquidez tomada, zona correcta y modelo de entrada | 0,5 % siempre |

Con el plan vigente, una B+ cumple lo pedido. Quien prefiera ser más selectivo escribe en su `plan-trading` que solo toma A y A+. No subir el riesgo por una nota mientras el registro propio no muestre que esa nota gana más.

## Cómo calificar

1. Revisar las siete en orden y citar la **evidencia** de cada una: precio, hora y temporalidad.
2. Marcar "sin dato" si no se pudo comprobar. No cuenta como cumplida.
3. Dar la nota y la confluencia que más falta.
4. Registrar la nota en la bitácora (`cerrar-dia`).

El detector de `analizar-mercado` calcula la nota de cada entrada. Para la SMT necesita además las velas del otro mercado (`--otro`).

Otros factores que suman contexto, sin entrar en la nota: NYMO, True Open, macro, EQH o EQL como destino, breaker, data high o low, y que no haya una zona contraria antes del objetivo.

Fuente: L4.4, L8.3, L9.2, L9.11; gráficos de los planes; R18, R22.
