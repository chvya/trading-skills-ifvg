---
name: stop-y-objetivo
description: >
  Decide dónde van stop y objetivo, cuándo mover a break even, si tomar parciales y qué orden usar. Usar con "¿dónde pongo el stop?", "¿cuál es el TP?",
  "¿muevo a BE?", "¿tomo parciales?", "¿mercado o límite?" o para calcular el RR.
---

# Stop, objetivo y manejo

Stop y objetivo se definen **antes** de entrar. Ninguna operación va sin stop.

## Stop

Va donde la idea queda invalidada.

| Opción | Ubicación | Cuándo |
|---|---|---|
| **Principal** | Detrás del mínimo que tomó la liquidez (compras) o del máximo (ventas) | Por defecto. Es la del plan actual |
| Alternativa | Detrás de la vela que creó el IFVG | Solo si la principal deja un RR muy malo |

- La alternativa es la única excepción. No acercar más el stop para "fabricar" una relación aceptable: si no paga, no se toma.
- En forex, un stop muy corto entrega gran parte del riesgo al costo. Con 0,9 pips entre spread y comisión, un stop de 5 pips ya pierde 0,18R antes de empezar.
- No alejar el stop con la operación abierta.

## Objetivo

La **liquidez contraria más cercana** en 15M o 5M: un máximo intacto en compras, un mínimo en ventas.

1. Tomar el swing de 15M más próximo a la entrada.
2. Calcular el RR. El plan vigente trabaja entre 1:1 y 1:2, cerca de 1:1,5.

| Si el nivel cercano paga | Qué hacer |
|---|---|
| Menos de 1:1 | En las clases se aconseja evitar la operación, porque el precio suele reaccionar en ese nivel. **Interpretación**: también vale apuntar a la siguiente liquidez de 15M que pague al menos 1:1, avisando del nivel intermedio. Elegir una de las dos reglas en `plan-trading`. Si ninguna liquidez paga 1:1, descartar |
| Entre 1:1 y 1:2 | Ese es el objetivo |
| Más de 1:2 | El plan no lo aclara. **Interpretación**: cerrar en 1:2 |

3. Revisar obstáculos: un FVG u OB contrario antes del objetivo puede girar el precio. El material también usa un FVG sin llenar **como objetivo**, parcial o total.
4. EQH y EQL suelen ser el destino final, porque concentran más liquidez.

El resumen muestra una operación que pagaba 1:1,3 en el primer máximo y cerca de 1:3 si se dejaba correr hasta el siguiente. Dejar correr es una decisión del plan: escribirla antes, no durante la operación.

**No bajar de 1:1 para acertar más.** Con el objetivo muy cerca se gana más veces, pero cada pérdida borra dos o tres ganancias. Los números están en `convenciones/references/que-esperar.md`.

En la clase se mencionan reglas propias para elegir el objetivo, sin explicarlas. Aquí solo consta la publicada: el máximo o mínimo cercano.

## Manejo

El material cambió de criterio con el tiempo:

| Plan | Break even y parciales |
|---|---|
| Marzo 2024 | Ni BE ni parciales |
| Septiembre 2024 | Ambos, solo con sesgo muy claro |
| Diciembre 2026 | Mover el stop a una zona sin pérdida cuando la operación avanza |

La lección sobre el tema fija el momento: mover a BE **recién al llegar a 1:1**. Elegir una política, escribirla en `plan-trading` y no alternarla entre operaciones.

Durante la operación es normal que el precio vaya en contra sin tocar el stop. No cerrar por ansiedad.

## Tipo de orden

| Orden | A favor | En contra |
|---|---|---|
| **Mercado** | Entra de inmediato en el cierre que confirma. Es la que usa el método | En forex el precio final puede diferir |
| Límite | Precio fijo, útil con spread alto o mucha volatilidad | Puede no ejecutarse o activarse cuando la idea ya no vale |

Referencia: *buy limit* bajo el precio y *sell limit* sobre él; *buy stop* sobre el precio y *sell stop* bajo él.

## Cálculo

```
RR = |objetivo - entrada| / |entrada - stop|
RR neto = (|objetivo - entrada| - costo) / (|entrada - stop| + costo)
```

`tamano-posicion` incluye un script que devuelve RR, RR neto y tamaño.

Fuente: L3.4, L5.5, L5.6, L6.4, L8.2, L8.3, L9.2; R15, R16, R18; V1 52:56 a 53:11, 55:24, 67:09; V2 21:02 a 22:53, 34:23 a 35:02.
