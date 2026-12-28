---
name: sesgo-diario
description: >
  Decide la dirección del día (daily bias): compras, ventas o no operar, según 1D, la vela de ayer y 4H. Usar con "¿cuál es el bias?", "¿hoy busco compras
  o ventas?", "¿hacia dónde va EUR/USD?" o antes de validar una entrada.
---

# Sesgo diario

Responde si hoy se buscan compras, ventas o nada. Es lo primero que se define y no se opera en contra. Usa lo que se leyó con `analisis-macro`.

## Decisión

Hay sesgo solo si se cumplen las tres:

| # | Para comprar | Para vender |
|---|---|---|
| 1 | **1D** alcista: su último quiebre fue hacia arriba | 1D bajista |
| 2 | **Ayer** no cerró bajo el mínimo del día previo | Ayer no cerró sobre el máximo previo |
| 3 | **4H** alcista | 4H bajista |

Si falta una, la respuesta es **no operar**:

| Situación | Qué hacer |
|---|---|
| 1D y 4H van a lados distintos | 4H está en un retroceso de 1D. Esperar a que vuelva a romper a favor |
| Ayer cerró en contra | Dejar pasar el día y volver a mirar mañana |
| 1D o 4H en rango | Esperar a que tome un extremo externo |

Estas no anulan el sesgo:

| Situación | Qué hacer |
|---|---|
| 1W en contra | Decirlo. 1W solo da la vista general |
| 1H en contra | Puede ser el retroceso que lleva el precio a la zona |
| **15M en contra** | Hay sesgo, pero **todavía no se entra**. Esperar a que 15M gire dentro de la ventana |

**Interpretación**: el material pide mirar 1D, el cierre de ayer y respetar siempre 4H, pero no da una tabla cerrada. Su resumen de 2026 es más corto: pide 4H y 1H y dice que muchas veces alcanza con una de las dos. Aquí se usa la versión completa.

## Qué lo refuerza

- Ayer cerró **más allá** del extremo del día previo, a favor.
- El precio ya tomó el PDL (para comprar) o el PDH (para vender).
- Viene de llenar un FVG de 1D y enfrente queda un máximo o mínimo sin tomar.
- El DXY acompaña, si se opera forex (`smt-divergencias`).

## PDH tomado antes de abrir

Es probable que el precio vuelva a equilibrar. Si 15M rompe a la baja, el material admite una venta hasta el equilibrio del tramo, no hasta la SSL lejana. Eso es operar un **retroceso**: lo describe, pero prefiere los impulsos y en otra lección dice que no busca retrocesos. El plan base no lo incluye.

## Reglas de uso

- El sesgo es para **la sesión de hoy**.
- No operar en contra, menos aún quien está empezando.
- Puede cambiar a mitad de sesión si el precio lo muestra con cierres. Decirlo y registrar la hora.
- El objetivo es capturar parte de la expansión de la vela de 1D.

## Salida esperada

```
EUR/USD, 24 dic 2026, 2:00 (UTC-5)
Sesgo: VENTAS
1D     bajista, BOS con cierre en 1,07627 el 10 dic
Ayer   cerró dentro del rango previo: no va en contra
4H     bajista, BOS con cierre en 1,07218 el 16 dic
15M    alcista: todavía no se entra
Se anula con: cierre de 4H sobre 1,07783
```

Fuente: L3.8, L7.1, L9.2, L9.3, L9.6, L9.9, L9.14; R12, R15, R22; V1 34:45 a 39:29; V2 32:46 a 33:31.
