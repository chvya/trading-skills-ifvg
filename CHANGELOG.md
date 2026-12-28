# Cambios

## 1.1.0 (28 de diciembre de 2026)

- Skill nueva `analisis-macro`: qué mirar en 1W, 1D, 4H, 1H, 15M y 5M, en ese orden.
- El sesgo exige 1D y 4H del mismo lado, y que la vela de ayer no haya cerrado en contra. La zona tiene que ser de 1D, 4H o 1H.
- Entrada en 5M por defecto.
- Horas en UTC-5, con su equivalente en Nueva York.
- Dibujos con un panel por temporalidad. Cada línea sale de la vela exacta de la mecha y los huecos de fin de semana ya no cuentan como FVG.
- El detector muestra cada condición por separado y calcula la SMT si recibe el otro mercado.
- El backtest salió del plugin y pasó a la carpeta `backtest`, con una medición nueva de 2016 a 2026.
- La medición compara el objetivo del plan con el máximo o mínimo más cercano, y prueba siete variantes que el material menciona. El acierto necesario ya incluye los costos.
- `stop-y-objetivo` recoge el consejo de evitar una operación cuando la liquidez más cercana paga menos de 1:1.

## 1.0.0 (28 de diciembre de 2026)

- Primera versión: 31 skills, detector, calculadora, bitácora y calendario de noticias.
