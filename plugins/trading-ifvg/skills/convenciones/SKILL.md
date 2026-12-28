---
name: convenciones
description: >
  Base común del plugin: horas en UTC-5 y su equivalente en Nueva York, velas cerradas, temporalidades, glosario y criterios donde el material se
  contradice. Usar al empezar un análisis, con "¿qué significa EQH?" u otra sigla, o con "¿el método es rentable?".
---

# Convenciones comunes

Aplican a todas las skills del plugin. Leer una vez por conversación, antes de analizar o validar una operación.

| Archivo | Cuándo abrirlo |
|---|---|
| `references/glosario.md` | Una sigla o un término en inglés |
| `references/criterios-de-interpretacion.md` | El material dice dos cosas distintas, o se pregunta cómo se precisó una regla |
| `references/que-esperar.md` | Alguien pregunta por rentabilidad o acierto |
| `references/trazabilidad.md` | Se quiere saber de qué parte del material sale una skill |

## Hora

- Las respuestas van en **UTC-5** (Ecuador, sin cambio de hora). Si la persona vive en otra zona, usar la suya y decirlo.
- Las sesiones siguen a **Nueva York**, que sí cambia la hora. Por eso en UTC-5 se mueven dos veces al año:

| Época | Nueva York | Ejemplo: 9:30 de Nueva York |
|---|---|---|
| Primer domingo de noviembre a segundo domingo de marzo | Igual que UTC-5 | 9:30 |
| Segundo domingo de marzo a primer domingo de noviembre | Una hora más que UTC-5 | **8:30** |

- Las reglas de este plugin que nombran una sesión, una killzone o el NYMO están en hora de Nueva York y lo dicen. Convertirlas antes de responder, según la fecha.
- La tabla completa está en `sesiones-horarios`.

## Velas

- Toda regla se evalúa con la **vela cerrada**. Una vela en curso no rompe estructura, no invalida un FVG y no da entrada.
- "Cierra al otro lado" significa que el **precio de cierre** queda al otro lado del nivel. Si solo pasa la mecha, el nivel no se rompió.
- **Swing de 3 velas**: hay un máximo cuando la mecha de una vela supera a las de sus dos vecinas, y un mínimo cuando queda por debajo de ambas. Se conoce recién al cerrar la tercera vela.
- **Interpretación**: para 1D, PDH y PDL se usa la vela que abre a las 17:00 de Nueva York en forex y a las 18:00 en futuros de CME. El material no fija esa hora.

## Temporalidades

De mayor a menor, y en ese orden (`analisis-macro`):

| Grupo | Velas | Para qué |
|---|---|---|
| Altas | 1W, 1D, 4H, 1H | Dirección del día y zonas |
| Medias | 30M, 15M | Estructura, liquidez y objetivo |
| Entrada | **5M** | IFVG |

El material también entra en 3M, 2M, 1M y hasta en segundos. Aquí la entrada es en 5M por defecto. Quien use otra la escribe en su `plan-trading`.

## Dirección

Las reglas se redactan para compras. Para ventas se invierte todo: mínimo por máximo, SSL por BSL, descuento por premium, alcista por bajista.

## Cómo leer las etiquetas

- **Sin etiqueta**: está en el material de estudio.
- **Interpretación**: precisión añadida en este repositorio para que la regla se pueda aplicar siempre igual. No es parte del material.
- **Fuente**: `L3.5` es módulo 3, lección 5 del libro; `R15` es la página 15 del resumen; `V1` y `V2` son las dos clases grabadas, con minuto y segundo.

## Conducta al usar estas skills

1. Los precios salen del gráfico, de un archivo o de la persona. Nunca de memoria ni por estimación visual cuando se puedan leer.
2. Si falta un dato (por ejemplo, el cierre de una vela), decir cuál falta y no completar la regla.
3. Todo escenario lleva su punto de invalidación.
4. "No operar" es una respuesta válida y frecuente.
5. La persona decide y ejecuta. No enviar órdenes ni prometer resultados.
6. Las tasas de acierto que cita el material son declaraciones de su autor. Para lo medido, `references/que-esperar.md`.

## Programas

Cada programa está en la carpeta `scripts/` de su skill y requiere solo Python 3.9 o superior. En Windows, si `python3` no existe, usar `python` o `py`; si el detector pide la base de zonas horarias, `pip install tzdata`.
