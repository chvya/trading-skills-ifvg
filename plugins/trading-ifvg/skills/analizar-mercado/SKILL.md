---
name: analizar-mercado
description: >
  Comando que lee las velas y entrega el análisis de 1W, 1D, 4H, 1H, 15M y 5M, con sesgo, zonas, niveles, escenarios y entradas. Usar con "analiza
  EUR/USD", "prepara la sesión", "¿qué espero en Londres?" o ante un archivo de velas.
---

# Analizar mercado

Aplica `analisis-macro` a un mercado y una sesión concretos. Leer antes `convenciones` si no se leyó en esta conversación.

## 1. Conseguir velas

En este orden:

1. **OpenMarket**, si está conectado: leer las velas del gráfico abierto (`marcar-grafico` explica cómo).
2. **CSV** exportado por la persona.
3. **Capturas**, solo para lectura visual. Declarar que los precios son aproximados.

No analizar con precios de memoria. Indicar la hora de la última vela.

Hacen falta **1D, 4H, 1H y 5M**. Unas 250 velas por temporalidad alta, para que la tendencia no dependa de dónde empiezan los datos, y al menos tres días de 5M. Para la SMT, las velas de 5M del otro mercado.

## 2. Ejecutar el detector

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/detectar.py 5m.json 1h.json 4h.json 1d.json --otro gbpusd_5m.json \
  --instrumento EURUSD --ventana londres --spread 0.3 --texto
```

| Opción | Uso |
|---|---|
| Archivos | Los JSON de `chart_read` tal cual, o CSV con fecha, apertura, máximo, mínimo y cierre. Con velas de 1M o 5M construye las demás, pero conviene sumar 1H, 4H y 1D porque traen más historia |
| `--otro` | Velas de 1M o 5M del mercado de comparación. Sin ellas la SMT queda "sin dato" |
| `--ventana` | `londres`, `ny` (7:00 a 10:00), `ny930`, `asia` o una hora como `08:30-10:00` |
| `--hasta` | Corta los datos en ese momento. Sirve para practicar con un día pasado sin ver el futuro |
| `--reloj` | Hora en la que se escribe y se lee. Por defecto UTC-5. Otras: `ny`, `argentina`, `UTC` |
| `--zona` | Zona horaria **de los CSV**. Confirmarla: un error de una hora cambia sesiones y vela de 1D. Los JSON no la necesitan |
| `--entrada` | `5` por defecto. También `15` o `1,2,3,5` |
| `--spread` | En pips (forex) o puntos (futuros) |
| `--texto` | Informe legible. Sin esta opción entrega JSON |

El informe sigue el orden del método: sesgo, cada temporalidad de 1W a 15M, zonas sin usar, niveles, liquidez, noticias y las entradas de la ventana. Cada entrada muestra qué condición cumple y cuál no.

- `+` a favor, `-` en contra, `?` sin dato.
- La hora de un quiebre o de una señal es la de **cierre** de la vela. La de un máximo o mínimo es la de la vela que lo marcó.
- Leer los avisos del final: dicen si falta historia o si un archivo quedó desactualizado.

El detector aplica las definiciones de este plugin. No reemplaza la revisión: comprobar que lo que marca se ve en el gráfico, cada zona en su propia temporalidad.

## 3. Completar

Lo que el detector no hace:

- Elegir **qué** liquidez es la que conviene ver barrida y en qué zona. Pensarlo con `analisis-macro`.
- Mirar el DXY (`smt-divergencias`) y el calendario completo de noticias (`noticias-alto-impacto`).
- Leer el contexto: si el precio viene en rango, si ya hizo el recorrido del día, si es un día lento (`sesiones-horarios`).

## 4. Entregar

```
EUR/USD, 27 oct 2025, 1:00 (UTC-5). Última vela 0:55, cierre 1,16260

Sesgo: COMPRAS
  1D    alcista. El viernes cerró sobre el máximo previo
  4H    alcista, BOS del 24 oct. Se anula con un cierre bajo 1,15853
  15M   alcista: a favor
  1W y 1H también alcistas

Dónde esperar
  FVG de 1H de 1,16156 a 1,16206, en descuento del rango de 1D

Niveles
  Arriba  1,16322 máximo de 15M | 1,16475 máximo de Asia | 1,16490 PDH
  Abajo   1,16207 tres mínimos juntos | 1,16181 mínimo de 15M | 1,16008 PDL
  NYMO    1,16276: el precio está debajo, a favor de comprar

Escenario principal: entre la 1:00 y las 4:00 toma 1,16207 o 1,16181 dentro del FVG de 1H y forma un IFVG de 5M. Objetivo: 1,16322 o 1,16475
Escenario alterno:   si 4H cierra bajo 1,15853, se pierde el sesgo y no se compra
No operar si: no barre un mínimo antes de las 4:00, o 15M gira a la baja
Noticias: sin CPI, PPI, NFP ni FOMC hoy. Falta revisar el calendario completo
```

## Reglas

1. Primero 1D y 4H. Si no coinciden, el resultado es "no operar" y se dice qué tendría que cambiar.
2. Máximo dos escenarios, cada uno con su invalidación.
3. Citar temporalidad y hora de cada nivel.
4. No convertir el análisis en una orden. La entrada se revisa con `validar-entrada`.
5. Si se pide marcarlo en el gráfico, continuar con `marcar-grafico`.

Fuente: L3.8, L9.3, L9.14; R12, R15, R22.
