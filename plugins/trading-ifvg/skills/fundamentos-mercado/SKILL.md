---
name: fundamentos-mercado
description: >
  Bases antes de abrir un gráfico: forex, futuros y cripto, tipos de trader, análisis técnico y fundamental, plataformas y dinero institucional. Usar
  con preguntas de principiante: "¿qué mercado me conviene?", "¿qué es smart money?", "¿por dónde empiezo?".
---

# Fundamentos del mercado

## Trading e inversión

- **Invertir**: comprar y mantener a largo plazo por el valor del activo.
- **Hacer trading**: aprovechar movimientos de corto plazo, comprando para vender más caro o vendiendo para recomprar más barato.
- El método de este plugin es **day trading**: abre y cierra en el mismo día. Las operaciones suelen durar minutos y no quedan abiertas de noche.

## Mercados

| Mercado | Horario | A favor | En contra |
|---|---|---|---|
| Forex | 24 horas, 5 días | El más líquido; se opera al alza y a la baja; muchos pares | Volátil; hay diferencia entre el precio pedido y el ejecutado; las cuentas de fondeo suelen exigir dos fases |
| Futuros | Casi 24 horas, 5 días | Contratos estandarizados en bolsa regulada; se ejecuta en el precio elegido, según el material; pruebas de fondeo más baratas | Apalancamiento; el contrato vence cada trimestre |
| Cripto | 24 horas, 7 días | Mucha volatilidad | Regulación desigual. El material mira ahí lo técnico y lo fundamental |

**Pares de forex**

- Mayores: EUR/USD, GBP/USD, USD/JPY, NZD/USD, USD/CAD, USD/CHF, AUD/USD.
- Menores o cruces: EUR/GBP, EUR/JPY, GBP/JPY, GBP/AUD, CHF/JPY, EUR/AUD, AUD/JPY, entre otros.
- Exóticos: USD/ZAR, USD/MXN, USD/TRY, USD/NOK, EUR/ZAR, USD/SEK, EUR/NOK. Más volátiles y con más riesgo.

**Futuros**: los índices más usados son NQ (Nasdaq 100) y ES (S&P 500), con sus versiones micro MNQ y MES. Buscar siempre el contrato vigente. El valor de cada punto está en `tamano-posicion`.

## Tipos de trader

| Tipo | Cuánto dura | Rasgo |
|---|---|---|
| Scalper | Segundos o minutos | De 4 a 10 operaciones al día; exige velocidad |
| Day trader | Minutos u horas | Una o dos operaciones al día; cierra en el día |
| Swing trader | Días o semanas | Analiza 4H y superiores |
| Position trader | Semanas a años | Usa análisis macroeconómico |
| Copy trader | Según a quién copie | Replica las decisiones de otro |

El método combina day trading con entradas en velas bajas, propias del scalping.

## Análisis técnico y fundamental

- **Técnico**: velas, estructura, puntos de interés, máximos y mínimos. Es la base del método.
- **Fundamental**: tasas, inflación, empleo, balances, geopolítica.
- En las ventanas de 90 minutos solo se decide con el técnico. El calendario se revisa para saber cuándo no operar (`noticias-alto-impacto`). En bitcoin el material mira ambos.

## Quién mueve el precio

- En el centro está el mercado interbancario (grandes bancos). Alrededor están fondos, bancos medianos, empresas, especuladores y, al final, el broker minorista.
- El dinero institucional necesita contrapartida para llenar órdenes grandes. La busca donde se acumulan stops y órdenes pendientes (`liquidez`).
- El minorista no mueve el mercado. La idea del método es leer esas huellas y seguirlas.

## Enfoque de trabajo

1. Un activo, una estrategia, un horario.
2. Repetir el mismo proceso vale más que sumar estrategias. Con varias a la vez, una da compra y otra da venta.
3. Medir el avance por resultados registrados, no por libros o videos vistos.
4. Practicar varias semanas en simulado y con días pasados antes de pagar una prueba de fondeo. En la clase de preguntas es el consejo que más se destaca.

El material pasó de EUR/USD y oro al Nasdaq, y ahora suma bitcoin. Considera el Nasdaq más simple que el oro. Aclara que su lectura es de Smart Money Concepts, no de *order flow* con libro de órdenes o footprint.

## Plataformas que cita el material

- TradingView: análisis, reproducción de velas pasadas y simulador.
- MetaTrader 4 y 5: habituales en cuentas de fondeo de forex.
- FX Replay: repetir días pasados vela por vela.

Para trabajar con Claude, `marcar-grafico` usa OpenMarket.

## Relación con otras skills

`sesiones-horarios` para elegir la ventana, `cuentas-fondeo` para operar con capital de una empresa, `plan-trading` para fijar reglas.

Fuente: L1.1 a L1.5, L1.7, L1.8, L5.5; R4, R5, R7, R10; V2 18:09 a 24:49, 42:33 a 43:29, 54:56 a 56:21.
