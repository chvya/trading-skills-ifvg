---
name: marcar-grafico
description: >
  Comando para dibujar en OpenMarket con un panel por temporalidad: BOS, ChoCH, liquidez, FVG, order blocks y operaciones, cada línea desde la punta de
  la mecha. También lee velas. Usar con "márcalo en el gráfico", "dibuja el análisis" o "lee mi gráfico".
---

# Marcar en OpenMarket

Requiere el conector OpenMarket con permiso para leer y controlar gráficos. Si no está, entregar los niveles en una tabla para marcarlos a mano.

**La regla que evita el desorden**: cada temporalidad en su panel, y cada marca solo en el panel donde se formó. Un FVG de 4H se dibuja en 4H, nunca encima de 5M.

## 1. Preparar el espacio

1. `chart_status`: ver si la persona tiene la pestaña abierta con su cuenta (`humanPresent`) y qué paneles hay.
2. `chart_list`: buscar un espacio ya hecho para esto. No dibujar en los que la persona usa para otra cosa.
3. Si no hay, crear uno con `chart_create`: con el nombre que ella diga, o `scratch: true` si no lo dio. El temporal caduca a las 48 horas sin uso; `chart_keep` lo conserva.
4. `chart_layout` con `mode: "4"` y `chart_interval` en cada panel:

| `chartIndex` | Temporalidad | Qué lleva |
|---|---|---|
| 0 | 1D | Últimos dos quiebres, BSL y SSL más cercanas, un FVG |
| 1 | 4H | Últimos dos quiebres, nivel protegido, 50 % del rango, una o dos zonas |
| 2 | 15M | PDH, PDL, extremos de sesión, liquidez cercana, NYMO, apertura de la ventana |
| 3 | 5M | Solo la entrada: nivel tomado, IFVG y posición |

5. Mercado: `FX_OTC` y `EUR/USD` para forex. Para otros, `symbol_resolve`.
6. `chart_sync` con `crosshair`, para que el cursor marque la misma hora en los cuatro paneles.
7. Pedir a la persona que ponga la hora del gráfico en **UTC-5**: se cambia en la barra de abajo, donde dice UTC.

## 2. Leer las velas del propio gráfico

Los dibujos se calculan con **las velas que muestra OpenMarket**. Otra fuente tiene mechas distintas y las líneas quedan corridas.

Para forex y futuros, `chart_read` solo funciona con la **pestaña abierta y la sesión iniciada**. En modo invitado no se ven los cambios.

Por cada panel, y además en 1H:

1. `chart_view` con un rango de unas 300 velas, en milisegundos UTC. Esperar unos segundos.
2. `chart_read` con `bars: 300` y `_save_result_to_file: true`.
3. Para 5M, repetir hacia atrás hasta juntar tres días. Si devuelve dos o tres velas, todavía estaba cargando: repetir.

El plan gratuito guarda unas 10 000 velas por temporalidad: en 5M son cerca de 50 días. Más atrás solo hay 15M, 1H, 4H o 1D.

## 3. Generar los dibujos

```bash
python3 ${CLAUDE_SKILL_DIR}/../analizar-mercado/scripts/detectar.py 5m.json 1h.json 4h.json 1d.json --otro gbpusd_5m.json \
  --instrumento EURUSD --ventana londres --dibujos
```

- Usar **los mismos** `--hasta` y `--ventana` que en el análisis.
- Si los paneles tienen otro orden, indicarlo: `--paneles 1D,1H,15M,5M`.
- `--todas` dibuja también las entradas que no cumplen el método. Sirve para estudiar por qué no valían.

Cada línea de la salida son los parámetros completos de una llamada a `chart_drawing_add`: `chartIndex`, `tool`, `anchors`, `style` y, a veces, `text`. Enviarlos **uno por uno, sin cambiar horas ni precios**. Ya caen en la vela exacta de cada panel.

## 4. Aspecto

| Elemento | Herramienta | Aspecto |
|---|---|---|
| BOS y ChoCH | `TrendLine` de la mecha rota a la vela que cierra al otro lado | Verde alcista, rojo bajista |
| BSL, SSL, EQH, EQL, PDH, PDL, sesiones | `TrendLine` de la mecha a la vela que lo toma, o hasta la última si sigue intacto | Naranja |
| FVG y order block | `Rectangle` desde la primera vela, con línea media y su nombre | Azul translúcido |
| Nivel protegido, 50 % y NYMO | `TrendLine` fina | Gris |
| IFVG | `Rectangle` de la primera vela del FVG a la que lo invierte | Violeta |
| Operación | `LongPosition` o `ShortPosition` con `entry`, `stop`, `target` | Solo muestra el RR |
| Apertura de la ventana | `VerticalLine` | Gris de puntos |

Líneas de 1 px y texto de 11. Los niveles que coinciden se unen en uno, por ejemplo "PDL + Mín. Asia".

## 5. Comprobar antes de avisar

1. `chart_screenshot` y mirar panel por panel. Admite 3 imágenes cada 30 segundos y no funciona con CME.
2. Cada línea de nivel empieza en la **punta** de una mecha. Si no, corregir con `chart_drawing_update`.
3. Cada FVG se ve en su panel como un vacío entre la primera y la tercera vela. Si no se ve, quitarlo.
4. Si un panel pasa de unas diez marcas, borrar las más lejanas al precio.
5. `chart_drawing_remove` solo con dibujos propios. `chart_drawing_list` dice de quién es cada uno.
6. Informar qué se marcó, en qué panel, y dar el enlace del espacio.

## Marcar varias operaciones

Todas van en el panel de 15M, con el número en el texto del nivel: "12 · BSL". En 5M, solo las que entren en la historia disponible. 1D y 4H llevan la estructura del período, una sola vez.
