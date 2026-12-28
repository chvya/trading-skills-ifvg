# Trading IFVG

Enseña a Claude un método de day trading ICT/SMC: análisis de mayor a menor (1D, 4H, 1H, 15M), barrido de liquidez en una zona de temporalidad alta y entrada en 5M con un FVG que se invierte. Horas en UTC-5.

## Uso

- "¿Por dónde empiezo el análisis?": `analisis-macro`
- "Analiza EUR/USD para Londres": `analizar-mercado`
- "Márcalo en el gráfico": `marcar-grafico` (requiere el conector OpenMarket)
- "¿Está bien esta entrada?": `validar-entrada`
- "¿Cuántos lotes?": `tamano-posicion`
- "Cierra el día": `cerrar-dia`

Las demás skills explican un concepto cada una. `convenciones` reúne las horas, el glosario y los criterios.

## Datos

Los programas se ejecutan en el entorno de Claude con los archivos que la persona entrega. No envían información a ningún servicio. La bitácora se guarda donde la persona indique. `marcar-grafico` dibuja en la cuenta de OpenMarket conectada.

Requiere Python 3.9 o superior, sin paquetes adicionales.

## Aviso

Material educativo, no es asesoría financiera. Lo que se puede esperar del método, medido, está en `skills/convenciones/references/que-esperar.md`.
