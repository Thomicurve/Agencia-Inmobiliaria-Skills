# Plan · VTA | Roldán - Sarmiento 169 | FORM | 2026-11

**Tipo:** Venta · **Estado:** borrador · **Creado:** 2026-11-24

## Objetivo de negocio
Conseguir compradores reales de corto plazo para la casa de Bv. Sarmiento 169 (Roldán, USD 190.000): **6 contactos calificados y al menos 3 visitas en 21 días**. De paso, descubrir **cuál de los 3 ángulos de video** trae compradores más baratos, para usarlo en las próximas propiedades.

## Configuración en Meta
- **Objetivo:** Clientes potenciales → **Formulario instantáneo** → Maximizar el número de clientes potenciales
- **Presupuesto:** 7 USD/día × 21 días = **147 USD** (+ IVA y percepciones de la tarjeta). Presupuesto en el conjunto, no en la campaña.
- **Fechas (tentativas):** inicio 2026-11-25 · fin 2026-12-15. Se recalculan desde el día real en que se publica.

## Público (1 solo conjunto)
- **Zona:** Roldán + Funes + Rosario (por nombre de localidad). En ventas se puede abrir más que en captación. Rosario pesa por dos lados: gente que se muda a Roldán y **dueños de departamentos para la permuta**.
- **Edad:** 30–60 (casa familiar)
- **Intereses:** Inmuebles, ZonaProp, Argenprop, Inversión inmobiliaria, **Crédito hipotecario** (la casa es apta crédito)
- **Público Advantage+:** no, en la primera tanda (se usan las «opciones de público originales» para respetar edad e intereses). Si el costo por calificado sale alto, se prueba con Advantage+ en una segunda tanda.

## Anuncios: los 3 ángulos
Mismo público y mismo formulario; solo cambia el video. Así la comparación es justa.

| Nombre | Ángulo | Cómo arranca (primeros segundos) | Creativo |
|---|---|---|---|
| A1 recorrido-reel | Recorrido con voz en off | Precio: «Por 190 mil dólares te llevás esta casa con pileta en Roldán» | `reels/2026-11-20 · recorrido/FINAL- … recorrido.mp4` (69 s) |
| A2 hablado-reel | Planos hablando a cámara + paneos con voz en off | Pregunta: «¿Buscás tranquilidad y espacio?» | `reels/2026-11-21 · planos hablado/FINAL - … planos hablado.mp4` (73 s) |
| A3 planos-reel | Planos con voz en off | Planos de la casa con voz en off | `reels/2026-11-21 · planos voz en off/FINAL - … planos voz en off.mp4` (61 s) |

Cada anuncio lleva 2 variantes de texto (Meta las va rotando), título y botón «Más información». Todos firman con *Aguilera Bienes Raíces · Corredor Santiago Aguilera · Mat. C.O.C.I.R 2597*. Textos completos en `anuncios/copys.md`.

En los 3: **«Anuncios de varios anunciantes» DESACTIVADO** y mejoras visuales de Advantage+ apagadas (la casa tiene que verse como es).

## Formulario
- **Tipo:** Mayor intención.
- **Pregunta 1 (tu idea):** «¿Te interesó esta casa? Elegí ROLDÁN y te paso toda la info» → ROLDÁN · Busco algo parecido. Une el cierre de los reels («Comentá ROLDÁN») con el formulario: quien vio el video ya sabe qué palabra elegir. Meta pide al menos 2 opciones; «Busco algo parecido» también sirve: es un comprador para otra propiedad.
- **Pregunta 2:** ¿Cuándo pensás comprar? → Ya · 1–3 meses · 3–6 meses · Solo estoy mirando
- **Pregunta 3:** ¿Cómo pensás pagar? → Contado · Crédito hipotecario · Permuta por depto en Rosario · Necesito vender otra propiedad
- **Contacto:** nombre + teléfono. **Pantalla final:** «Te escribo por WhatsApp en menos de 1 hora hábil».

## Atención de contactos
- **Responde:** Thomas · **Tiempo máximo:** 1 hora hábil, por WhatsApp.
- Revisar los contactos en Meta Business Suite → **Centro de clientes potenciales** (o activar el aviso en el celular). Mínimo 3 veces por día: mañana, mediodía y tarde.
- **Comentarios con ROLDÁN** en los anuncios: responder por privado el mismo día y anotar en `leads.csv` con canal `comentario`.
- **Calificado** = compra en 3 meses o menos + forma de pago viable (contado, crédito o permuta por depto en Rosario). Se anota en `leads.csv` y no se borra.
- Si hay **reserva**, se pausa la campaña ese mismo día.

## KPIs objetivo (referencia inicial: todavía no hay campañas propias para comparar)
| Métrica | Objetivo | Fuente |
|---|---|---|
| Costo por contacto (lead) | ≤ 3 USD (rango normal 1–5) | analisis.md |
| CTR de enlace | ≥ 1 % | analisis.md |
| CPM | ≤ 4 USD | analisis.md |
| Frecuencia (7 días) | ≤ 3 | analisis.md |
| % calificados | ≥ 15 % | analisis.md |
| Costo por calificado | ≤ 20 USD | calculado |
| Calificados en 21 días | 6 | calculado (147 USD / 3 USD ≈ 49 contactos × 15 %) |

## Calendario de revisión (tentativo)
- **Día 3 (2026-11-27):** ver que los 3 anuncios estén entregando y lleguen contactos. No tocar nada.
- **Día 7 (2026-12-01):** primera evaluación con `analizar.py`. Si un ángulo no gastó casi nada, es porque Meta ya eligió otro; recién ahí se decide.
- **Día 14 (2026-12-08):** evaluación del ganador por **costo por calificado** (no por costo por contacto).
- **Día 21 (2026-12-15):** cierre, fila en `historico.csv` y aprendizajes.

## Antes de cargar (pendientes)
1. **URL de la política de privacidad**: sin ella Meta no publica el formulario. Si la agencia no tiene web, se puede hacer una página simple (te ayudo a redactarla).
2. Página de Facebook conectada al Instagram y a la cuenta publicitaria, con un medio de pago cargado.
3. WhatsApp de la agencia (opcional: para el botón de la pantalla final).
4. Hay **dos archivos FINAL** en la carpeta del recorrido del 2026-11-20 (15:52 y 17:04). Tomé el más nuevo (`FINAL- Sarmiento 169 Roldan recorrido.mp4`); confirmá que sea ese.

## Sugerencias a validar
- **Duración:** los 3 reels duran 61–73 s y la guía recomienda 15–45 s para anuncios. Para la primera prueba van como están (así se comparan los ángulos tal cual). Si en el día 7 se ve que la gente abandona el video temprano, se hace un corte de ~30 s del ganador.
- **Edad 30–60** y **sumar Crédito hipotecario** a los intereses: criterio propio, no regla de la agencia.
- **Pregunta ROLDÁN** como primera del formulario: idea nueva; si los contactos bajan mucho respecto de lo esperado, se saca y quedan solo las 2 de filtro.
