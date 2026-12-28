---
name: modelo-entrada
description: >
  Secuencia completa de la estrategia IFVG, de 1D a 5M: sesgo, liquidez, barrido en una zona, cierre inverso, entrada, stop y objetivo. Usar con "aplica
  la estrategia", "busca una entrada" o "¿qué falta para entrar?". Para revisar una operación concreta, usar validar-entrada.
---

# Modelo de entrada IFVG

Leer antes la skill `convenciones`. Cada paso tiene su skill. Si un paso falla, se detiene la secuencia. Una entrada en 5M sin los pasos 1 a 3 no es este modelo.

## Secuencia

| # | Paso | Temporalidad | Se cumple cuando | Skill |
|---|---|---|---|---|
| 1 | **Sesgo del día** | 1D y 4H | Van al mismo lado y ayer no cerró en contra | `analisis-macro`, `sesgo-diario` |
| 2 | **Zona elegida** | 1D, 4H o 1H | Hay un FVG, OB o BB sin usar, mejor si está en descuento para comprar o en premium para vender | `fair-value-gap`, `order-block`, `premium-descuento` |
| 3 | **Liquidez marcada** | 15M o 30M | Hay niveles del lado que se quiere ver barrido y un objetivo en el otro | `liquidez` |
| 4 | **Noticias** | — | No hay carpeta roja pendiente | `noticias-alto-impacto` |
| 5 | **Apertura** | 15M | Línea vertical al empezar la ventana. Observar qué hace el precio | `sesiones-horarios` |
| 6 | **Manipulación** | 15M | El precio toma uno de esos niveles **dentro de la zona** | `amd-power-of-three` |
| 7 | **15M a favor** | 15M o 30M | Su estructura coincide con el sesgo | `estructura-mercado` |
| 8 | **FVG único** | 5M | En el camino al barrido quedó un solo FVG claro | `inverse-fvg` |
| 9 | **Inversión** | 5M | Una vela cierra con el cuerpo al otro lado | `inverse-fvg` |
| 10 | **Riesgo** | 15M | Hay liquidez que paga al menos 1:1 | `stop-y-objetivo` |
| 11 | **Entrada** | 5M | Orden de mercado en ese cierre, con riesgo de 0,5 % | `gestion-riesgo` |

Los planes de 2024 prohíben entrar contra el sesgo, antes de una noticia roja o sin IFVG; el de marzo añade "sin toma de liquidez". La lista diaria de 2026 exige además una reacción en la zona.

**Temporalidad de entrada**: el material usa de 1M a 5M y sube cuando hay más de un FVG. Aquí se empieza en 5M. Quien trabaje en 1M, 2M o 3M lo escribe en su `plan-trading`.

## Entrada alternativa

Una lección y el resumen de 2026 aceptan entrar sin IFVG, con un **MSS** en 1M a 3M después del barrido y un FVG respetado en el retroceso. Los dos planes de 2024 lo prohíben.

**Interpretación**: aquí se admite solo si la persona la escribió en su `plan-trading`. Decir siempre cuál de las dos se usó, para medirlas por separado.

## Segunda entrada

Variante de un plan anterior: dividir el riesgo en dos mitades de 0,5 %.

1. Primera mitad en el IFVG, con el stop tras el último swing.
2. Segunda mitad cuando aparece un MSS, o cuando el precio retrocede a un FVG u OB y lo respeta.
3. Al abrir la segunda, el stop de la primera pasa al nivel de la segunda. La pérdida total queda por debajo del 1 % y el precio de entrada, promediado entre ambas.

El plan más reciente fija 0,5 % por operación y no describe esta división. Usarla solo si la persona la incluyó en su `plan-trading`.

El material llama "HTF" a esta técnica por *High Frequency Trading*. No es temporalidad alta ni trading algorítmico.

## Reintento

Se permite una segunda operación en el día si la primera perdió y el modelo se cumple otra vez. **Interpretación**: hace falta un extremo nuevo y su propio IFVG, para no repetir la misma entrada. Tras dos pérdidas o una ganancia, el día termina.

## Cuándo no hay operación

- 1D y 4H no coinciden.
- La apertura no barrió nada. Mientras quede ventana, esperar un barrido nuevo.
- El barrido quedó fuera de toda zona de 1D, 4H o 1H.
- Hay FVG dobles hasta 5M.
- El cierre quedó lejos y ninguna liquidez paga el riesgo.
- El precio acumula sin decidir. El método busca movimientos que se resuelven en minutos.
- Se cerró la ventana.

Un día sin operación es un resultado correcto, y lo más frecuente: con todas las condiciones, EUR/USD dio unas 17 entradas al año en 5M.

## Ejemplos

`references/ejemplos.md` contiene casos comprobados con datos históricos, con precios y horas, ganadores y perdedores. Consultarlos para comparar una lectura dudosa.

Fuente: L7.1 a L7.3, L8.3, L9.2, L9.3, L9.7, L9.11; R15, R16, R18, R22; V1 38:07 a 47:06, 49:36 a 55:41; V2 16:22 a 22:53, 33:36 a 35:02.
