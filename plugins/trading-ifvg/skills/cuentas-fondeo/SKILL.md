---
name: cuentas-fondeo
description: >
  Explica las empresas de fondeo (prop firms): prueba, límites, drawdown, reparto y retiros, y simula la probabilidad de aprobar. Usar con "¿qué cuenta
  de fondeo me conviene?", "¿cuánto puedo perder?", "¿cómo paso la prueba?" o "¿replico cuentas?".
---

# Cuentas de fondeo

Una empresa evalúa a quien opera y, si aprueba, le permite operar capital a cambio de una parte de la ganancia. Lo único propio que se arriesga es el costo de las pruebas.

## Proceso

1. **Prueba**: se paga y se opera en una cuenta simulada.
2. **Objetivo**: alcanzar una ganancia sin tocar los límites.
3. **Cuenta fondeada**: tras un nuevo porcentaje de ganancia, se puede retirar.

| Condición | Referencia del material |
|---|---|
| Costo | Cerca de 100 USD para 50 000; hay desde 40 |
| Objetivo en futuros | 6 % en una fase. En cuentas pequeñas, de 1 500 a 3 000 USD |
| Objetivo en forex | Dos fases, cerca de 8 % y 5 a 6 % |
| Pérdida máxima | Cerca de 4 % |
| Reparto | 80/20 o 90/10. Algunas dan el 100 % hasta cierta cantidad |
| Primer retiro | Tras un nuevo 6 % (resumen) u 8 % (libro) en la cuenta fondeada |

El material sugiere contar con al menos 500 USD para todo el proceso, porque es común perder pruebas.

Son cifras de 2024 y 2026 que **cambian con frecuencia**. Antes de pagar, leer las reglas vigentes en la web oficial y anotar la fecha.

Superar el límite de pérdida diaria, si la empresa lo tiene, también cierra la cuenta.

## Drawdown

| Tipo | Cómo se mueve | Efecto |
|---|---|---|
| Dinámico | Sube con el balance en todo momento | El más exigente. El material pide evitarlo |
| Fin de día (EOD) | Se recalcula al cerrar la jornada | Más favorable |

En el dinámico, confirmar si la empresa cuenta también la ganancia abierta: cambia mucho el margen real.

## Qué revisar

- [ ] Tipo de drawdown y si se detiene en el saldo inicial
- [ ] Límite de pérdida diaria
- [ ] Máximo de contratos o lotes
- [ ] Días mínimos y regla de consistencia
- [ ] Noticias, cierre al final del día y uso de replicadores o automatización
- [ ] Condiciones de retiro: mínimo, frecuencia y saldo que debe quedar
- [ ] Países admitidos

La consistencia, las noticias y los países son puntos que añade este repositorio.

## Margen real

```
Pérdidas seguidas que soporta = pérdida máxima / riesgo por operación
```

Con 4 % de límite y 0,5 % por operación son **8**. El riesgo efectivo se mide contra el drawdown, no contra el saldo: 250 USD en una cuenta de 50 000 con 2 000 de margen son el **12,5 %** de lo que se puede perder.

Probabilidad de aprobar una prueba con 0,5 % por operación, objetivo de 6 %, pérdida máxima de 4 % con drawdown de fin de día y las reglas diarias del plan (simulación propia):

| Acierto y RR | Esperanza | Aprueba |
|---|---|---|
| 60 % con 1:1,5 | +0,50R | 98 % |
| 50 % con 1:1,5 | +0,25R | 82 % |
| 45 % con 1:1,5 | +0,13R | 57 % |
| 40 % con 1:1,5 | 0,00R | 26 % |
| 35 % con 1:2 y 0,13R de costo | −0,08R | 16 % |

Aprobar una prueba no demuestra ventaja: sin ninguna, una de cada cuatro se aprueba por azar.

Calcularla con los datos propios:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/simular_prueba.py --acierto 45 --rr 1.5 --riesgo 0.5 --objetivo 6 --limite 4
python3 ${CLAUDE_SKILL_DIR}/scripts/simular_prueba.py --acierto 45 --rr 1.5 --riesgo 0.5 --objetivo 8 5 --limite 4
```

La segunda línea es una prueba de **dos fases**, como las de forex: hay que aprobar las dos. Con 45 % de acierto y 1:1,5, la probabilidad baja de 57 % a 32 %. Añadir `--costo` con el costo medio en R (`tamano-posicion` lo calcula).

## Replicar cuentas

Un replicador copia la misma operación en varias cuentas. Multiplica ganancias **y** pérdidas. No diversifica: todas pierden el mismo día. El material lo deja para después de lograr retiros con una sola.

## Ruta que propone el material

1. Unas tres semanas de estudio, práctica con días pasados y demo.
2. Entre cinco y siete semanas para pasar una prueba. Es común perder una o dos.
3. Unas seis semanas para generar colchón y retirar.
4. Después del segundo retiro, comprar un replicador y sumar pruebas para operarlas a la vez.

Son plazos estimados por su autor para un alumno con 60 % de acierto. No tomarlos como previsión.

## Al aconsejar

- No recomendar comprar una prueba si la persona no tiene un registro propio con esperanza positiva después de costos.
- Contar el costo total de los intentos fallidos.
- Los impuestos y la apertura de empresas en el exterior quedan fuera de esta skill: consultar a un profesional.

Fuente: L1.7, L9.2, L9.15; R8, R9, R18, R20, R21; V1 59:53 a 64:10, 85:26 a 86:36; V2 07:20 a 12:50, 51:49.
