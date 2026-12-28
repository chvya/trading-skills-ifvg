---
name: gestion-riesgo
description: >
  Aplica los límites de riesgo por operación y por día, y calcula esperanza matemática y acierto necesario. Usar con "¿cuánto arriesgo?", "¿puedo operar
  otra vez hoy?", "ya perdí dos, ¿sigo?", "¿con 40 % de acierto gano?" o al revisar una racha.
---

# Gestión de riesgo

## Reglas vigentes

| Regla | Valor |
|---|---|
| Riesgo por operación | **0,5 %** de la cuenta |
| Pérdida máxima diaria | **1 %** |
| Pérdidas por día | **Máximo dos** |
| Después de una ganancia | Se termina el día |
| RR | Entre 1:1 y 1:2, cerca de 1:1,5 (`stop-y-objetivo`) |
| Ventana | Una sola (`sesiones-horarios`) |

Vienen del plan más reciente. El de marzo de 2024 permitía 1,5 % por día y una sola operación; el de septiembre ya fijaba 1 % por día, en una operación de 1 % o dos de 0,5 %. Ver `criterios-de-interpretacion.md` (skill `convenciones`).

## ¿Se puede operar otra vez?

Revisar en orden. La primera condición que se cumpla cierra el día:

| Situación | Respuesta |
|---|---|
| Ya hubo una ganancia hoy | No se opera más |
| Ya hubo dos pérdidas | No se opera más |
| Lo perdido más el nuevo riesgo supera el 1 % | No se opera más |
| Terminó la ventana | No se opera más |
| Ninguna de las anteriores | Se puede, si el modelo se cumple otra vez con un extremo e IFVG nuevos |

Aplicar esta lista aunque la persona insista. Si pide saltarla, recordar la regla que ella misma fijó y ofrecer `psicotrading`.

## Esperanza matemática

```
Esperanza (R) = acierto × RR − (1 − acierto) − costo en R
Acierto de equilibrio = (1 + costo en R) / (1 + RR)
```

| RR | Acierto de equilibrio sin costos | Con costo de 0,10R |
|---|---|---|
| 1:1 | 50 % | 55 % |
| 1:1,5 | 40 % | 44 % |
| 1:2 | 33 % | 37 % |
| 1:3 | 25 % | 28 % |
| 1:5 | 17 % | 18 % |

Un RR alto permite ganar con pocos aciertos, y un acierto alto permite un RR bajo. Hace falta medir **ambos** con operaciones propias. Ninguno por separado indica rentabilidad.

El costo en R es `(spread + comisión) / distancia al stop`. Crece mucho con stops cortos.

## Ejemplo de mes del material

Cuenta de 50 000 USD, 0,5 % de riesgo (250) para buscar 500, 18 días operados:

- 11 ganados y 7 perdidos: 11 × 500 − 7 × 250 = **3 750 USD** (7,5 %).
- 9 y 9: **2 250 USD** (4,5 %).

Son supuestos de 61 % y 50 % de acierto con RR 1:2 sin costos. No son un resultado registrado. Con 34 % de acierto y el mismo RR, el mes queda en cero antes de costos.

## Cuántas pérdidas aguanta la cuenta

```
Pérdidas seguidas = caída máxima aceptada / riesgo por operación
```

Con 0,5 % por operación y una caída máxima de 10 % son 20. En una cuenta de fondeo el tope es su límite, no el saldo (`cuentas-fondeo`). Como referencia, con reglas fijas y todas las condiciones hubo rachas de 7 a 12 pérdidas seguidas, según el mercado.

| Caída | Ganancia necesaria para volver |
|---|---|
| 5 % | 5,3 % |
| 10 % | 11,1 % |
| 20 % | 25 % |
| 50 % | 100 % |

Arriesgar 5 % por operación lleva a −50 % con unas 10 a 14 pérdidas seguidas. Con 0,5 %, 10 pérdidas seguidas cuestan cerca de 5 %.

## Hacer cumplir el límite

El material advierte que el límite diario se rompe por impulso y usa un programa que bloquea la cuenta al alcanzarlo. Si la plataforma o la cuenta de fondeo permiten fijar una pérdida diaria máxima, configurarla **antes** de la sesión. Si no, cerrar la plataforma al llegar al límite.

## Meta mensual

El material habla de 3 % a 8 % al mes. Es su objetivo declarado, no una medida. Fijar metas de proceso (cumplir el plan, registrar) y dejar que el porcentaje sea un resultado.

## Principios

- Usar solo dinero que se pueda perder.
- No intentar recuperar. La siguiente oportunidad llega mañana.
- No mover el stop ni el objetivo por miedo o codicia.
- Pensar en porcentajes o en R, no en dinero.
- Perder con el plan bien aplicado es parte del negocio. Perder fuera del plan es un error que se corrige.

Dos problemas típicos: **operar de más** (ambición, enojo, poca disciplina) y **cerrar antes de tiempo** (miedo, falta de confianza en el sesgo).

Fuente: L5.1, L5.2, L5.4, L8.1 a L8.3, L9.2; R7, R8, R18 a R20; V1 48:40 a 49:21, 58:36 a 59:53, 61:59 a 64:10.
