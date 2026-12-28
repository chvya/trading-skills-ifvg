---
name: validar-entrada
description: >
  Comando para comprobar una operación concreta y responder VÁLIDA, EN ESPERA o INVÁLIDA, con evidencia, nota, tamaño y RR. Usar con "valida esta
  entrada", "¿entro?", "revisa este setup" o ante una captura, precios o velas de una operación.
---

# Validar entrada

Revisar una operación paso a paso, de la temporalidad mayor a la menor, y dar un veredicto. No buscar razones para aprobarla: buscar la primera regla que falla.

La tabla del paso 2 alcanza para decidir. Abrir la skill citada solo si ese punto genera duda: la vela que invierte dura pocos minutos.

## 1. Reunir datos

Obtener de la plataforma, de un archivo, de la captura o de la persona:

- Activo, fecha y hora (UTC-5), dirección.
- Entrada, stop y objetivo.
- Velas de 1D, 4H, 1H, 15M y 5M.
- Resultado del día hasta ahora: ganadas, perdidas y porcentaje.

Con velas, ejecutar el detector. Responde los puntos 3 a 11:

```bash
python3 ${CLAUDE_SKILL_DIR}/../analizar-mercado/scripts/detectar.py 5m.json 1h.json 4h.json 1d.json --otro gbpusd_5m.json \
  --instrumento EURUSD --ventana londres --spread 0.3 --texto
```

Con una captura, leer solo lo que se distingue y pedir los precios que falten. No estimar un cierre a ojo cuando decide la regla.

## 2. Revisar en orden

| # | Pregunta | Si falla |
|---|---|---|
| 1 | ¿Permite operar el límite del día? (`gestion-riesgo`) | INVÁLIDA |
| 2 | ¿Está dentro de la ventana? (`sesiones-horarios`) | INVÁLIDA |
| 3 | ¿Queda carpeta roja pendiente hoy? (`noticias-alto-impacto`) | INVÁLIDA |
| 4 | ¿**1D** va a favor y ayer no cerró en contra? (`sesgo-diario`) | INVÁLIDA |
| 5 | ¿**4H** va a favor? (`sesgo-diario`) | INVÁLIDA |
| 6 | ¿Tomó un mínimo (compra) o un máximo (venta) antes? (`liquidez`) | EN ESPERA |
| 7 | ¿El barrido llegó a una zona de **1D, 4H o 1H**? (`order-block`, `fair-value-gap`) | INVÁLIDA |
| 8 | ¿**15M** va a favor? (`estructura-mercado`) | EN ESPERA |
| 9 | ¿Quedó un solo FVG claro en el camino? (`inverse-fvg`) | Subir de temporalidad. Si en 5M siguen dos, INVÁLIDA |
| 10 | ¿Hay cierre de cuerpo al otro lado, en la misma temporalidad? | EN ESPERA |
| 11 | ¿Hay liquidez de 15M que pague al menos 1:1? (`stop-y-objetivo`) | INVÁLIDA |

Detenerse en la primera falla que invalida, pero mencionar las demás que se vean.

## 3. Completar

- Nota con `setup-a-mas`.
- Tamaño y RR neto con `tamano-posicion`. Si la liquidez paga más de 1:2, cerrar en 1:2.
- Punto exacto de invalidación.

## 4. Responder

```
Veredicto: VÁLIDA, nota A+
Compra EUR/USD, 27 oct 2025, 3:20 (UTC-5)

1  Cumple   Sin operaciones hoy
2  Cumple   Londres, de 1:00 a 4:00 en UTC-5
3  Cumple   Sin CPI, PPI, NFP ni FOMC. El próximo es FOMC, el miércoles
4  Cumple   1D alcista. El viernes cerró sobre el máximo previo
5  Cumple   4H alcista, BOS del 24 oct
6  Cumple   Barrió 1,16181 a las 3:01
7  Cumple   Extremo 1,16176, dentro del FVG de 1H de 1,16156 a 1,16206
8  Cumple   15M alcista
9  Cumple   Un solo FVG de 5M, de 1,16233 a 1,16240
10 Cumple   La vela de 5M que cerró a las 3:20 terminó en 1,16272
11 Cumple   El máximo de Asia, 1,16475, paga más de 1:2. Se cierra en 1:2

Entrada 1,16274 | Stop 1,16176 | Objetivo 1,16470
Tamaño con 50 000 USD y 0,5 %: 2,33 lotes. RR neto 1:1,75
Se anula si pierde 1,16176
Suma: SMT con GBP/USD y zona en descuento del rango de 1D
Cuidado: antes del objetivo hay un máximo en 1,16321 y un FVG contrario de 1H
```

Cinco minutos antes la respuesta era **EN ESPERA**: todo cumplía salvo el punto 10. "Falta un cierre de 5M sobre 1,16240".

Usar **Cumple**, **Falta**, **No cumple** o **Sin dato** en cada línea, con precio y hora.

## Reglas de respuesta

1. Veredicto primero.
2. "Sin dato" en cualquier punto impide decir VÁLIDA. Decir qué falta y cómo conseguirlo.
3. Si la operación ya se ejecutó, separar calidad y resultado: puede ganar con reglas rotas o perder con reglas cumplidas.
4. VÁLIDA significa que cumple el método, no que vaya a ganar.
5. No enviar órdenes. La persona decide.
