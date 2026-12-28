---
name: cerrar-dia
description: >
  Comando de cierre: registra operaciones y días sin operar en la bitácora y calcula acierto, R promedio, racha y caída. Usar con "cierra el día",
  "anota esta operación", "¿cómo voy este mes?", "revisa mi semana" o "¿soy rentable?".
---

# Cerrar el día

La bitácora y el plan son los dos hábitos que el material señala como decisivos. Se registra **todo**, también los días sin operación.

## Registrar una operación

Pedir solo lo que falte:

| Campo | Ejemplo |
|---|---|
| Fecha y hora (UTC-5) | 2025-10-27 03:20 |
| Activo y lado | EURUSD, compra |
| Sesgo | Compras: 1D, 4H y 15M alcistas |
| Confluencias y nota | Las siete: A+ |
| Riesgo | 0,5 % |
| Zona | FVG de 1H en descuento |
| Entrada, stop y objetivo | 1,16274 / 1,16176 / 1,16470 |
| Resultado en R, con costos | 1,94 |
| ¿Cumplió el plan? | sí / no, y qué regla faltó |
| Emoción | Antes, durante y después |
| Reflexión | Qué se corrige y cómo habría sido la entrada perfecta |
| Capturas | 1D, 4H o 1H, 15M y la entrada en 5M |

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/bitacora.py agregar --archivo bitacora.csv \
  --fecha "2025-10-27 03:20" --activo EURUSD --lado compra --nota A+ --riesgo 0.5 --r 1.94 --plan si \
  --sesgo "1D, 4H y 15M alcistas" --emocion "tranquilo" --reflexion "esperé el cierre de 5M"
```

- **Día sin operación**: `agregar --fecha 2025-10-28 --lado ninguna --reflexion "no hubo barrido"`.
- **Completar o corregir** un registro: `completar --fecha "2025-10-27 03:20" --emocion "ansioso al final"`. Solo cambia los campos indicados.
- `assets/plantilla-bitacora.csv` trae las columnas para una hoja de cálculo.

La bitácora es un archivo de la persona. Preguntar dónde guardarla la primera vez y usar siempre el mismo.

## Revisar el día

1. ¿Se respetaron ventana, límite de pérdidas y regla de parar tras ganar?
2. ¿Hubo sesgo de 1D y 4H, zona, barrido e IFVG en cada entrada?
3. Clasificar cada operación:

| | Ganó | Perdió |
|---|---|---|
| **Cumplió el plan** | Bien | Bien. Pérdida normal |
| **Rompió el plan** | Error con suerte | Error |

4. Escribir **una** corrección concreta para mañana.

## Resumen semanal o mensual

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/bitacora.py resumen --archivo bitacora.csv --desde 2025-10-01
```

Devuelve operaciones, acierto, R promedio con su margen de error, factor de beneficio, caída máxima, mayor racha perdedora y desglose por nota y por cumplimiento.

Revisar después:

- ¿Qué patrón se repite en las pérdidas: hora, día, nota, temporalidad?
- ¿Ganan más las operaciones que cumplen el plan que las que no?
- Una regla se cambia de a una y fuera de sesión (`plan-trading`).

## ¿Ya se sabe si es rentable?

El script responde "muestra demasiado chica" con menos de 30 operaciones y "sin evidencia suficiente" mientras el margen de error incluya el cero. Como referencia, con RR 1:1,5 y una ventaja real de 0,20R hacen falta cerca de **300 operaciones** para distinguirla del azar con buena probabilidad; con 0,10R, cerca de **1 200**. Un mes bueno no alcanza.

Fuente: L6.3, L6.4, L8.2, L9.2 y su gráfico; R5, R22; V2 42:38 a 43:26. La cantidad de operaciones es un cálculo de este repositorio.
