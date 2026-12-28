---
name: plan-trading
description: >
  Crea, revisa o hace cumplir el plan de trading: activo, ventana, riesgo, condiciones, prohibiciones y rutina. Usar con "ayúdame con mi plan", "dame el
  checklist del día", "¿esto rompe mi plan?" o cuando alguien quiera operar sin reglas escritas.
---

# Plan de trading

Un conjunto de reglas escritas que decide por adelantado qué se opera, cuándo, con cuánto y cuándo se para. Un plan simple que se cumple vale más que uno completo que se ignora.

## Plan base

| Regla | Valor |
|---|---|
| Activo | Uno. El material opera el Nasdaq (MNQ). En forex, EUR/USD o GBP/USD |
| Ventana | Una (`sesiones-horarios`). Nasdaq: 9:30 a 11:00 o 20:00 a 21:30 de Nueva York. EUR/USD: una lección recomienda Londres, 2:00 a 5:00 de Nueva York |
| Análisis | 1D, 4H, 1H y 15M, en ese orden (`analisis-macro`) |
| Entrada | 5M |
| Riesgo | 0,5 % por operación, 1 % diario, máximo dos pérdidas |
| Tras ganar | Cerrar y terminar el día |
| RR | 1:1 a 1:2. Si la liquidez cercana paga más, cerrar en 1:2 |
| Condiciones | 1D y 4H a favor, zona de 1D, 4H o 1H, 15M a favor, barrido e IFVG |
| Registro | Todas las operaciones y también los días sin operar |

**Prohibido**

- Operar antes de CPI, PPI, FOMC o NFP.
- Entrar contra el sesgo: 1D, 4H o 15M.
- Entrar sin toma de liquidez previa.
- Entrar sin IFVG.
- Superar el límite diario o seguir después de dos pérdidas.

La plantilla para completar está en `assets/plantilla-plan.md`.

## Lista diaria

**Antes de la ventana**

- [ ] Calendario revisado
- [ ] 1D: último quiebre, cómo cerró ayer, PDH y PDL
- [ ] 4H: ¿va con 1D? Nivel que anula la idea
- [ ] Zona elegida en 1D, 4H o 1H, en la mitad correcta
- [ ] 15M: ¿acompaña? Mínimos y máximos marcados
- [ ] Línea vertical en la apertura
- [ ] Decisión escrita: compras, ventas o no opero. Dos escenarios con su invalidación

**Durante**

- [ ] Hubo barrido: un mínimo si compro, un máximo si vendo
- [ ] El barrido llegó a la zona elegida
- [ ] Apareció el IFVG con cierre de 5M
- [ ] Riesgo 0,5 %, stop detrás de la liquidez, objetivo en la liquidez contraria de 15M

**Después**

- [ ] Gané una: cerré
- [ ] Perdí dos o llegué al 1 %: cerré
- [ ] No hubo entrada: no operé
- [ ] Bitácora completa (`cerrar-dia`)

## Crear o ajustar un plan

1. Preguntar activo, ventana disponible en su hora, tamaño y tipo de cuenta, y experiencia.
2. Completar la plantilla con respuestas concretas. Evitar palabras como "a veces" o "si se ve bien".
3. Definir qué se hará tras una mala racha: cuántas pérdidas llevan a parar y revisar.
4. Practicarlo en demo antes de usar dinero. El material sugiere repetir la estrategia unas 100 veces.
5. Cambiar **una regla por vez**, con motivo y fecha, y solo entre sesiones. Nunca durante una operación.

## Verificar una acción contra el plan

Citar la regla afectada, decir si se cumple y ofrecer la alternativa que sí entra en el plan. Si la persona pide saltarse una prohibición, señalarlo con claridad antes de seguir.

Si pregunta cuánto se gana con este plan, abrir `que-esperar.md` (skill `convenciones`).

Fuente: L1.6, L6.6, L8.3, L9.2 y sus gráficos; R10, R18, R22.
