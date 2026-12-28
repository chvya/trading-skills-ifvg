# Trading IFVG para Claude

Plugin en español que enseña a Claude un método de day trading ICT/SMC. Analiza el mercado de mayor a menor (1D, 4H, 1H, 15M) y busca la entrada en 5M con un **Inverse Fair Value Gap**. También marca el gráfico en OpenMarket, revisa operaciones, calcula el tamaño y lleva la bitácora.

Son 31 skills, una por tema. Cada una remite a las demás en lugar de repetirlas. Las horas están en **UTC-5**.

## Instalar

**En Claude (web o escritorio)**: abrir **Plugins**, elegir **Add**, **Add marketplace**, escribir `chvya/trading-skills-ifvg` y añadir *trading-ifvg*.

**En Claude Code**:

```
/plugin marketplace add chvya/trading-skills-ifvg
/plugin install trading-ifvg@trading-skills-ifvg
```

Para dibujar en el gráfico, cada persona conecta su propia cuenta de **OpenMarket** en Claude y deja abierta la pestaña con su sesión iniciada. Sin eso, Claude trabaja con velas en CSV o con capturas.

## Usar

Escribir la petición con palabras normales, o `/` y el nombre de la skill.

| Momento | Qué pedir | Skill |
|---|---|---|
| Antes de la sesión | "Analiza EUR/USD para Londres" | `analizar-mercado` |
| | "Márcalo en el gráfico" | `marcar-grafico` |
| Durante | "¿Está bien esta venta en 1,0686 con stop en 1,0692?" | `validar-entrada` |
| | "¿Cuántos lotes con 50 000 y 9 pips de stop?" | `tamano-posicion` |
| Al terminar | "Cierra el día: gané 1,5R" | `cerrar-dia` |
| Para estudiar | "¿Qué es un order block?", "¿por dónde empiezo el análisis?" | La del tema |

## Qué hay adentro

**Análisis de mayor a menor**

| Skill | Enseña |
|---|---|
| `analisis-macro` | Qué mirar y qué marcar en 1W, 1D, 4H, 1H, 15M y 5M, en ese orden |
| `sesgo-diario` | Decidir si hoy se buscan compras, ventas o nada |

**Lectura del precio**

| Skill | Enseña |
|---|---|
| `estructura-mercado` | Tendencia, BOS, ChoCH y MSS, siempre con cierre de vela |
| `liquidez` | Dónde están los stops y cómo distinguir un barrido de una ruptura |
| `fair-value-gap` | Reconocer un FVG y saber si sigue vigente |
| `inverse-fvg` | El FVG que se invierte: la señal de entrada |
| `order-block` | Elegir y validar un order block o un breaker |
| `premium-descuento` | Saber si el precio está caro o barato en su rango |
| `cisd` | Cambio en la entrega del precio |
| `smt-divergencias` | Comparar EUR/USD con GBP/USD, o NQ con ES |

**Tiempo**

| Skill | Enseña |
|---|---|
| `sesiones-horarios` | Ventanas y killzones en UTC-5 y en hora de Nueva York |
| `teoria-quarterly` | Cuartos del día, True Open y NYMO |
| `noticias-alto-impacto` | Cuándo no operar por CPI, PPI, NFP o FOMC. Incluye calendario hasta 2027 |

**Modelos y entrada**

| Skill | Enseña |
|---|---|
| `modelo-entrada` | La secuencia completa, paso a paso |
| `setup-a-mas` | Calificar una oportunidad con siete confluencias |
| `amd-power-of-three` | Acumulación, manipulación y distribución |
| `mmxm` | Modelo de creador de mercado |
| `turtle-soup` | Vender sobre máximos viejos y comprar bajo mínimos viejos |

**Riesgo y persona**

| Skill | Enseña |
|---|---|
| `gestion-riesgo` | Límites por operación y por día |
| `stop-y-objetivo` | Dónde va cada uno y cuándo mover el stop |
| `tamano-posicion` | Lotes o contratos según el riesgo. Incluye calculadora |
| `plan-trading` | Plan escrito y lista diaria |
| `cuentas-fondeo` | Cómo funcionan y probabilidad de aprobar |
| `psicotrading` | Emociones, FOMO, rachas y hábitos |

**Comandos**: `analizar-mercado`, `marcar-grafico`, `validar-entrada`, `cerrar-dia`.

**Base**: `convenciones` (horas, velas, glosario y criterios), `fundamentos-mercado`, `velas-y-patrones`.

En cada skill, lo que no lleva etiqueta viene del material de estudio, con su referencia al final. **Interpretación** señala una precisión añadida aquí.

## Antes de usarlo con dinero

Medido con reglas fijas de 2016 a 2026, con todas las condiciones, objetivo de 1:1 a 1:2 y después de costos:

| Mercado | Operaciones | Acierto | Necesario para no perder | Resultado por operación |
|---|---|---|---|---|
| EUR/USD, entradas en 5M | 188 | 43,1 % | 44,4 % | −0,03R |
| GBP/USD, entradas en 5M | 189 | 37,0 % | 42,8 % | −0,14R |
| Nasdaq, entradas de 1M a 5M | 189 | 45,5 % | 39,7 % | +0,15R |
| S&P 500, entradas de 1M a 5M | 201 | 36,8 % | 39,5 % | −0,07R |

En forex el resultado queda en cero o por debajo. En el Nasdaq salió positivo, pero el margen de error todavía incluye el cero.

**¿Y el 60 a 80 % de acierto que declara el material?** Aparece cuando el objetivo está muy cerca. Al apuntar al máximo o mínimo más próximo, EUR/USD acertó entre 60 y 66 %, pero cada ganancia fue de la mitad o un tercio de lo arriesgado, y hacía falta acertar entre 66 y 71 %. La explicación completa está en [`que-esperar.md`](plugins/trading-ifvg/skills/convenciones/references/que-esperar.md).

Conviene practicar en demo y llevar un registro propio antes de arriesgar dinero. No es asesoría financiera, no envía órdenes y no promete resultados.

## Estructura

```
.claude-plugin/marketplace.json
plugins/trading-ifvg/           lo que se instala
  skills/<tema>/SKILL.md        instrucciones
  skills/<tema>/references/     documentos de apoyo
  skills/<tema>/scripts/        programas
backtest/                       la medición: programas y operaciones. No se instala
tests/                          pruebas automáticas
```

Para comprobar todo:

```bash
pip install -r backtest/requirements.txt
python3 -m unittest discover -s tests
```

## Origen

Resume un curso de trading ajeno, estudiado de principio a fin. Está redactado de nuevo y no incluye textos, imágenes ni videos del original. No tiene relación con su autor ni cuenta con su respaldo. Qué se incluyó y qué no, en [`trazabilidad.md`](plugins/trading-ifvg/skills/convenciones/references/trazabilidad.md); qué se decidió donde el material se contradice, en [`criterios-de-interpretacion.md`](plugins/trading-ifvg/skills/convenciones/references/criterios-de-interpretacion.md).
