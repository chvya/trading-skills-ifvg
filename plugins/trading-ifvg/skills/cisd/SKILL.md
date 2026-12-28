---
name: cisd
description: >
  Detecta un Change in State of Delivery (CISD): cierre al otro lado de la apertura de las velas que llevaron el precio al extremo. Usar cuando se
  mencione CISD o se busque un indicio de giro anterior al MSS.
---

# CISD

Cambio en la forma en que el precio se entrega: de comprador a vendedor o al revés. Es un indicio de giro, como el MSS y el IFVG.

## Detección

**Giro alcista**

1. El precio baja con velas bajistas consecutivas y toma un mínimo.
2. No logra un nuevo mínimo más bajo.
3. Una vela **cierra con el cuerpo por encima de la apertura** de la vela o serie bajista que llevó al extremo.

**Giro bajista**: el cierre queda por debajo de la apertura de la serie alcista previa.

La referencia es la **apertura** de esa vela, no su máximo ni su mínimo. Puede formarse con dos o tres velas.

## Contexto

- Aparece sobre todo después de una acumulación, cuando la manipulación ya barrió un extremo.
- Las velas de la serie deben ser consecutivas y dejar una secuencia clara.
- Después del CISD hay dos destinos posibles: buscar liquidez, o llenar un FVG o el equilibrio.

## Uso

1. Marcar el nivel de apertura y la zona de esa vela.
2. Esperar que el precio **retroceda** a la zona antes de entrar.
3. Sumar otra confirmación. El CISD solo es un indicio, igual que un MSS o un IFVG sin contexto.

## CISD, IFVG y MSS

| Señal | Qué cierra al otro lado | Uso |
|---|---|---|
| CISD | La apertura de la serie previa | Indicio |
| `inverse-fvg` | El FVG del camino al barrido | La entrada del método |
| MSS | El último swing contrario | Entrada alternativa, si el plan la admite |

**Interpretación**: suelen aparecer en ese orden, porque cada nivel queda más lejos del extremo. El material solo dice que los tres son indicios.

Perder varios FVG pequeños de 1M en un mismo impulso también delata un CISD.

Fuente: L9.3, L9.13.
