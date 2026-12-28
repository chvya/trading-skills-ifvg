---
name: amd-power-of-three
description: >
  Reconoce acumulación, manipulación y distribución (AMD, PO3), los rangos y los motivos del movimiento. Usar con "¿esto es
  manipulación?", "¿en qué fase está el precio?", "me sacó y después se fue a mi favor" o "¿opero este rango?".
---

# Acumulación, manipulación y distribución

Patrón base del método. Se repite en cualquier mercado y temporalidad, y con frecuencia una vez al día.

| Fase | Qué hace el precio | Qué hacer |
|---|---|---|
| **1. Acumulación** | Se mueve de costado y deja máximos y mínimos llenos de stops | Marcar ambos extremos. No operar |
| **2. Manipulación** | Rompe un extremo, toma esa liquidez y convence de una dirección falsa | Esperar. No adivinarla |
| **3. Distribución** | Movimiento fuerte hacia el lado contrario | Entrar con confirmación (`inverse-fvg`) |

- **Día alcista**: la manipulación va hacia abajo. **Día bajista**: va hacia arriba.
- El sesgo del día (`sesgo-diario`) dice qué manipulación conviene esperar.

**Regla**: si nada fue barrido, lo más probable es que la manipulación todavía falte. Entrar ahí es ponerse del lado que será barrido.

## Rangos

- Un rango queda definido con tres puntos: dos en un borde y uno en el otro.
- Puede ser horizontal o inclinado. El inclinado forma parte de una tendencia.
- Dentro del rango es el peor momento para operar. Esperar a que tome un extremo **externo**.
- Mientras más veces se prueba un borde sin romperlo, más liquidez acumula y más fuerte puede ser la salida.
- Un rango demasiado largo es menos fiable: suele terminar en un retroceso. Si lo que promueve es un impulso, mejora.
- Si el movimiento no cabe en la pantalla, subir de temporalidad: el patrón se está formando en una mayor.

## Cuatro motivos del movimiento

1. **Generar liquidez**: rangos y movimientos falsos que acumulan stops.
2. **Balancear ineficiencias**: volver a llenar un FVG.
3. **Balancear el equilibrio**: regresar a la mitad barata o cara del rango.
4. **Buscar liquidez**: ir hacia máximos o mínimos intactos.

Una operación completa reúne las cuatro. En una venta: hay liquidez arriba y abajo, el precio toma la de arriba, entra en un FVG situado sobre el 50 % y quedan mínimos intactos como destino.

## Lectura de la apertura

El material distingue lo que hace el precio al abrir la ventana:

- **Manipula**: toma un extremo y reacciona. Es el caso principal.
- **Expande sin manipular**: no perseguirlo. Esperar un punto de interés que se forme durante el avance y una toma de liquidez menor en él, para buscar continuación.
- **Sigue lateral**: no hay operación.

El material menciona tres modelos según la apertura, pero en estas fuentes solo desarrolla el primero y describe el segundo por encima. No completar los que faltan.

## Procedimiento

1. Delimitar el rango previo a la ventana (Asia, o lo que haya antes de la apertura).
2. Marcar sus extremos y el sesgo del día.
3. Al abrir, anotar qué extremo toma y con qué: mecha o cierre.
4. Declarar la fase actual y qué falta para pasar a la siguiente.

Fuente: L4.3, L9.9; R14, R15; V1 42:02 a 45:20, 53:30 a 57:13; V2 16:26 a 18:29, 35:27 a 37:41.
