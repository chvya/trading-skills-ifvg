---
name: tamano-posicion
description: >
  Calcula lotes o contratos según cuenta, riesgo, entrada y stop, y convierte pips, ticks y puntos a dinero. Usar con "¿cuántos lotes meto?", "¿cuántos
  MNQ?", "¿cuánto vale un pip?" o "¿cuánto pierdo si toca el stop?".
---

# Tamaño de posición

El tamaño sale del riesgo y del stop, nunca al revés.

```
Riesgo en dinero = cuenta × porcentaje
Tamaño = riesgo en dinero / (distancia al stop × valor por unidad de precio)
```

## Calculadora

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/calcular.py \
  --instrumento EURUSD --cuenta 50000 --riesgo 0.5 --entrada 1.16274 --stop 1.16176 --objetivo 1.16470 --spread 0.3 --comision 6
```

Devuelve el tamaño redondeado hacia abajo (aquí, 2,33 lotes), riesgo real, RR y RR neto.

| Opción | Qué poner |
|---|---|
| `--spread` | **Pips** en forex, puntos en futuros, dólares en oro. No en precio: 0,3 pips se escribe `0.3` |
| `--comision` | USD por lote o contrato, ida y vuelta |
| `--cotizacion-usd` | Solo en cruces como EUR/GBP: cuántos dólares vale 1 unidad de la segunda moneda |
| `--contrato` | Onzas o unidades por lote, si el broker no usa 100 onzas en oro o 100 000 en forex |
| `--valor-punto` | Para otros instrumentos, como un CFD de índice: USD que vale 1,0 de precio por lote |

Si falta un dato que cambia el resultado, el programa lo pide. Si no se puede ejecutar código, usar las tablas y mostrar la cuenta.

## Forex

| Lote | Unidades | Valor de 1 pip en EUR/USD |
|---|---|---|
| Estándar 1,0 | 100 000 | 10 USD |
| Mini 0,10 | 10 000 | 1 USD |
| Micro 0,01 | 1 000 | 0,10 USD |
| Nano 0,001 | 100 | 0,01 USD |

- El lote se mide en la **moneda base**, la primera del par.
- 1 pip es 0,0001, y 0,01 en pares con yen.
- Si el par no cotiza en USD, convertir el valor del pip con el tipo de cambio.

## Futuros

| Contrato | Valor por punto | Tick | Valor por tick |
|---|---|---|---|
| NQ | 20 USD | 0,25 | 5,00 |
| **MNQ** | 2 USD | 0,25 | 0,50 |
| ES | 50 USD | 0,25 | 12,50 |
| **MES** | 5 USD | 0,25 | 1,25 |
| YM | 5 USD | 1,00 | 5,00 |
| MYM | 0,50 USD | 1,00 | 0,50 |
| RTY | 50 USD | 0,10 | 5,00 |
| M2K | 5 USD | 0,10 | 0,50 |
| GC (oro) | 100 USD | 0,10 | 10,00 |
| MGC (oro) | 10 USD | 0,10 | 1,00 |

GC y MGC no están en el material: los añade este repositorio.

- Los contratos son enteros. Si el cálculo da 0,8, no se opera ese contrato: usar el micro o descartar.
- Vencen en marzo, junio, septiembre y diciembre (H, M, U, Z). Usar el vigente.
- Las especificaciones pueden cambiar. Confirmarlas en la bolsa o el broker.

## Reglas

1. Redondear siempre **hacia abajo**.
2. Incluir spread y comisión en el riesgo.
3. No aumentar el tamaño para compensar una pérdida.
4. Si el tamaño mínimo supera el 0,5 %, la operación no se toma.

El plan de marzo de 2024 fijaba el tamaño en contratos: uno o dos en cuentas de fondeo y uno en la cuenta real. El vigente lo fija en porcentaje.

Fuente: L1.2, L5.3 y sus tablas; plan de L8.3; R18.
