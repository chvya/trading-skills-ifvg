---
name: teoria-quarterly
description: >
  Divide año, semana, día y sesión en cuartos (Quarterly Theory) y usa True Open y la apertura de medianoche (NYMO) como filtro de precio. Usar con "¿en
  qué cuarto estamos?", "¿cuál es el true open?" o "¿estamos sobre o bajo el NYMO?".
---

# Teoría quarterly, True Open y NYMO

Cada ciclo de tiempo se divide en cuatro partes. Cada parte cumple un papel: acumulación (A), manipulación (M), distribución (D) o continuación y retroceso (X).

## Ciclos

| Ciclo | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| Año | Ene a mar | Abr a jun | Jul a sep | Oct a dic |
| Mes | Semana 1 | Semana 2 | Semana 3 | Semana 4 |
| Semana | Lunes | Martes | Miércoles | Jueves |
| Día | Asia | Londres | NY AM | NY PM |

El viernes queda fuera del ciclo semanal porque tiene movimiento propio.

**Cuartos de 90 minutos** (hora de Nueva York)

| Sesión | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| Asia | 18:00 a 19:30 | 19:30 a 21:00 | 21:00 a 22:30 | 22:30 a 00:00 |
| Londres | 00:00 a 1:30 | 1:30 a 3:00 | 3:00 a 4:30 | 4:30 a 6:00 |
| NY AM | 6:00 a 7:30 | 7:30 a 9:00 | 9:00 a 10:30 | 10:30 a 12:00 |
| NY PM | 12:00 a 13:30 | 13:30 a 15:00 | 15:00 a 16:30 | 16:30 a 18:00 |

Son divisiones del tiempo, no killzones.

## Secuencias posibles

| Secuencia | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| AMDX | Acumula | Manipula | Distribuye | Continúa o retrocede |
| XAMD | Continúa | Acumula | Manipula | Distribuye |

Q1 orienta: si se expande, esperar que Q2 consolide. Si consolida, esperar que Q2 se expanda.

## True Open

Precio de apertura del **Q2** de cada ciclo. En la sesión AM es el de las **7:30**; en la PM, el de las **13:30**. **Interpretación**: con la misma definición, en Londres es el de la **1:30** y en Asia el de las **19:30**. El material solo da los dos primeros.

- Comprar solo **por debajo** del True Open.
- Vender solo **por encima**.

## NYMO

Apertura de las **00:00** de Nueva York, también llamada True Day Open. Es la misma idea en el ciclo diario, porque Londres (Q2) empieza a esa hora. Según el material, el algoritmo interbancario (IPDA) vuelve a buscar liquidez desde ese momento.

- Funciona como punto de equilibrio del día al que el precio puede volver.
- Con sesgo alcista y precio **sobre** el NYMO, comprar es caro. Esperar que baje, mejor si además toca un FVG u OB.
- Una toma de SSL o de demanda **bajo** el NYMO interesa para comprar. Una toma de BSL o de oferta **sobre** el NYMO interesa para vender.

## Peso

Confluencia adicional. No define tendencia ni da entrada por sí sola.

## Procedimiento

1. Convertir la hora actual a Nueva York y ubicar sesión y cuarto.
2. Describir lo que hizo el cuarto anterior: rango o expansión.
3. Leer los precios de 00:00 y del True Open de la sesión. El detector de `analizar-mercado` los entrega.
4. Indicar si el precio actual está en el lado correcto para el sesgo.

Fuente: L4.5, L7.2, L9.5.
