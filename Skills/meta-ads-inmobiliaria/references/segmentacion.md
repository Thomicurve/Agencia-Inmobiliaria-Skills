# Segmentación: zonas, edad e intereses

## Ubicación geográfica — la decisión más importante en captación
Regla de la agencia: **definir específicamente dónde queremos captar. Barrios, no localidades enteras; no «todo Rosario».**

Cómo cargarlo en Meta:
1. **Barrio por nombre**: escribí el barrio en el buscador de ubicaciones. Algunos barrios de Rosario aparecen; muchos no.
2. **Pin + radio** (lo más común): «Soltar pin» en el centro del barrio y radio mínimo de **1 km** (el mínimo que permite Meta sin categoría especial). Para barrios grandes, 2–3 km; para barrios cerrados o country, 1 km sobre el acceso.
3. **Varios pins** para cubrir un barrio irregular, en lugar de un radio grande que se coma barrios que no queremos.
4. **Excluir** zonas que caen dentro del radio y no interesan (opción «Excluir» en el buscador).

Meta hoy muestra a «personas que viven o estuvieron recientemente» en la zona; no se puede elegir solo residentes. Por eso los radios chicos y bien ubicados importan.

**Tamaño del público**: con 3–10 USD/día, un público de 10.000–150.000 personas está bien. Si Meta marca el público como «muy específico» o la campaña no gasta, ampliá el radio de a 1 km antes de agregar intereses.

## `zonas.md`
Cada zona que se trabaje queda registrada en `{ADS}/zonas.md` (plantilla en `{SKILL}/templates/zonas.md`): nombre, localidad, cómo se carga (barrio o pin), coordenadas, radio, prioridad, ticket típico y notas. Así la próxima campaña en la misma zona se carga igual y los resultados son comparables.

Para sacar coordenadas: Google Maps → clic derecho en el centro del barrio → copiar las coordenadas.

## Edad
- Captación: **30–65+** (los propietarios que venden son mayormente de esa franja).
- Ventas: ajustá al producto (ver `ventas.md`).
- No segmentes por género.

## Intereses
Intereses a probar (notas de la agencia): **inmuebles, ZonaProp, Argenprop, inversión inmobiliaria**, etc. Otros candidatos (sugerencia, a validar): bienes raíces, compra de vivienda, crédito hipotecario, mudanza, arquitectura/decoración del hogar.

### Público de ventas «comprador» (por capas)
Público investigado por la agencia para **campañas de VENTAS** (no para captación). Se carga en **Segmentación detallada** usando **«Acotar público»** (en Meta: «Y también deben coincidir con»). Cada capa es un **O** por dentro y un **Y** entre capas: la persona tiene que cumplir al menos una opción de **cada** capa.

**Capa 1 · Intereses** (al menos uno):
Casa (bienes raíces) · Apartamento (bienes raíces) · Buscador de propiedades (bienes raíces) · Vivienda (hogar y jardín) · Inversiones inmobiliarias (inversión) · Bienes raíces (sector) · Inversor (inversión) · Propiedades inmobiliarias (bienes raíces) · Primera vivienda (bienes raíces).

**Y también · Capa 2 · Comportamientos y sector** (al menos uno; en Meta van juntos en la misma capa):
- Comportamientos: Viajeros frecuentes · Acceso a Facebook (celular): dispositivos Apple (iOS) · Viajeros internacionales frecuentes · Compradores que interactuaron.
- Sector: Servicios administrativos · Servicios técnicos y de TI · Servicios jurídicos · Gestión · Arquitectura e ingeniería · Servicios de asistencia médica y sanitaria · Funcionarios del gobierno (global) · Cargos e intereses de personas responsables de la toma de decisiones empresariales · Responsables de la toma de decisiones · Responsables de la toma de decisiones de TI · Ingresos de la empresa: de $1 millón a $50 millones · Ingresos de la empresa: menos de $1 millón · Ingresos de la empresa: más de $10 millones.

**Y también · Capa 3 · Padres**: Padres (todos).

La idea: gente con interés inmobiliario **y** señales de poder adquisitivo (viaja, usa iPhone, profesional o decisor) **y** con familia.

Cómo usarlo:
- Con **opciones de público originales**, como todo en la agencia (con Advantage+ las capas pasarían a ser sugerencias y se perdería el filtro).
- **Capa 3 (Padres)**: dejala para casas familiares o deptos de 2+ dormitorios. Para monoambientes o producto inversor, sacala (el inversor no tiene por qué ser padre).
- Es un público **muy acotado**: revisá el tamaño estimado antes de publicar. Si queda por debajo de ~10.000 personas o no gasta en 2–3 días, sacá primero la capa 3, después ampliá localidades.
- Si Meta no encuentra alguna opción con ese nombre exacto (cambian seguido), buscá la más parecida y anotá el cambio en `aprendizajes.md`.
- En la ficha y en `campana.json` se identifica como `publico-comprador` (ver `ventas.md`). En `campana.json`, la capa 1 va en `conjuntos[].intereses` y las capas 2 y 3 en `conjuntos[].acotar`, como una lista por capa (`[["Viajeros frecuentes", …], ["Padres (todos)"]]`). En captación, `acotar` queda vacío. Lo ideal es compararlo contra el conjunto con intereses simples: dos conjuntos, mismos anuncios, y ver cuál da **leads calificados** más baratos (no solo leads).

### Sin Advantage: público siempre manual
Regla de la agencia: **nada de Advantage, todo a mano** para tener control. Meta trae el **Público Advantage+** activado por defecto, y con él edad e intereses pasan a ser solo **sugerencias**: Meta puede mostrar el anuncio fuera de ellos. Por eso:
- Siempre **«Usar opciones de público originales»** (Meta a veces pide confirmar el cambio: confirmalo).
- Dentro de la segmentación detallada, si aparece la casilla de **ampliar la segmentación** («Segmentación detallada Advantage» o «Llegar a más personas…»), **desmarcala**. En algunos objetivos Meta la deja fija: en ese caso no se puede evitar, anotalo en `plan.md`.
- Tampoco usar **públicos similares Advantage** ni ampliación de públicos similares.
- Si la campaña no gasta, la solución es a mano: ampliar el radio de a 1 km, sacar una capa de intereses o probar solo zona + edad. **No** activar Advantage+.
- En `campana.json → conjuntos[].publico_advantage` queda siempre `false` (el análisis lo lee).

## Públicos personalizados (cuando haya datos)
- **Interactuaron** con la cuenta de IG/página en 90–365 días → buen público de remarketing para ventas.
- **Abrieron el formulario y no lo enviaron** → remarketing de ventas.
- **Excluir** a quienes ya enviaron formulario de esa propiedad.
Usalos solo cuando la cuenta tenga volumen; con cuentas chicas el público queda demasiado pequeño.
