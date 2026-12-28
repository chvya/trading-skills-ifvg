---
name: noticias-alto-impacto
description: >
  Decide si se puede operar según las noticias de carpeta roja (CPI, PPI, FOMC, NFP) y marca data high y data low. Usar con "¿hay noticias hoy?",
  "¿puedo operar antes del CPI?", "¿qué hago con el NFP?" y al preparar cada sesión.
---

# Noticias de alto impacto

El método no predice noticias. Decide **cuándo no estar dentro** y aprovecha los niveles que dejan.

## Regla

**No operar antes** de una noticia de carpeta roja: CPI, PPI, FOMC, NFP. Después de la publicación se puede operar si se cumple el modelo completo.

Lo prohíben los dos planes de 2024 (el de marzo no nombra el NFP). El plan de 2026 no lo menciona, y el resumen dice que en la hora y media del Nasdaq las noticias no influyen. **Interpretación**: aquí se conserva la prohibición, porque es la lectura prudente.

## Revisión previa

1. Abrir el calendario (el material usa Forex Factory) y filtrar por **USD**. **Interpretación**: para EUR/USD añadir **EUR**.
2. Anotar las de impacto alto con su hora en UTC-5. Una de las 8:30 de Nueva York sale a las 8:30 de noviembre a marzo y a las **7:30** el resto del año.
3. Clasificar el día. Las horas de esta tabla son de Nueva York:

| Situación | Decisión |
|---|---|
| Sin carpeta roja ese día, o ya publicada | Normal |
| Publicación a las 8:30 y ventana desde las 9:30 | Esperar la publicación. Marcar data high y low. Luego operar con normalidad |
| Publicación dentro de la ventana | No entrar antes |
| Publicación más tarde ese día: CPI a las 8:30 si se opera Londres, FOMC a las 14:00 si se opera la mañana | No operar |

**Interpretación**: el material no aclara cuántas horas antes empieza la prohibición. Aquí se aplica la lectura más estricta: no se opera mientras quede una pendiente en el mismo día de Nueva York. Es la regla que usa el detector.

## Calendario incluido

`assets/noticias-usa.csv` trae fecha y hora de CPI, PPI, NFP y FOMC de 2010 a diciembre de 2027. El detector de `analizar-mercado` lo consulta solo.

- No incluye noticias de Europa ni otras de carpeta roja, como ventas minoristas o ISM. Revisar siempre un calendario en línea.
- Las fechas de 2027 son las que publicaban la BLS y la Reserva Federal el 28 de diciembre de 2026. Pueden cambiar.

## Data high y data low

Las dos mechas de la vela de 1M en que salió la noticia: la superior es el **data high** y la inferior el **data low**.

- Son liquidez evidente para el resto del día.
- Secuencia buscada: el precio toma uno de los dos **contra** el sesgo, forma un IFVG y va hacia el otro, que sigue intacto.
- Ejemplo del material: sesgo bajista, toma del data high, IFVG, segunda entrada con MSS y OB respetado, objetivo en el data low y stop sobre el último swing.

## Al responder

- Indicar la fuente y la hora de consulta del calendario. Los horarios cambian.
- Si no se pudo consultar, decirlo. No suponer que no hay noticias.
- La lista incluida sirve para decir que **hay** una noticia. Para decir que no hay ninguna, falta mirar el calendario completo.
- No interpretar si el dato será bueno o malo para el precio.

Fuente: L1.4, L1.6, L8.3, L9.2, L9.8; R7.
