# Fase 2 · Ejecutar (cargar la campaña)

Requisito: `campana.json` con `estado: "aprobada"`. Si no, volvé a `planificacion.md`.

## Paso 1 · Requisitos de la cuenta (la primera vez; después, solo si algo falla)
Repasalos con el usuario y marcá en `agencia.json → requisitos_ok` cuando estén:
- [ ] **Cuenta publicitaria** en Meta Business Suite, en USD, con medio de pago cargado (lo carga el usuario). Recordale que la tarjeta suma **IVA y las percepciones vigentes** sobre lo gastado.
- [ ] **Página de Facebook** y **cuenta de Instagram profesional** conectadas a la cuenta publicitaria.
- [ ] **WhatsApp Business** conectado a la página (Configuración de la página → WhatsApp) — necesario para captación por WhatsApp.
- [ ] **URL de política de privacidad** publicada (necesaria para formularios instantáneos). Si no existe, ofrecé redactar una simple (Ley 25.326 de datos personales) para que la publiquen en su web o en un Google Sites.
- [ ] Quién **recibe y responde** chats y leads, y con qué horario.

## Paso 2 · Ficha de carga
Generá `ficha-de-carga.md` copiando `{SKILL}/templates/ficha-de-carga.md` y completando **cada campo con el valor exacto** de `campana.json` y `anuncios/copys.md`, en el orden en que aparece en el Administrador de anuncios (Campaña → Conjunto → Anuncio). Que el usuario pueda cargarla sin pensar: nombres para copiar y pegar, coordenadas, radios, textos completos, ruta de cada archivo.

Los nombres de los botones de Meta cambian seguido: si el usuario no encuentra un campo, pedile una captura y ubicalo en ella.

### Categoría especial de anuncios
Al crear la campaña Meta pregunta por «Categorías especiales de anuncios» (vivienda, empleo, crédito…). La de **vivienda** es obligatoria para anuncios dirigidos a EE. UU. y otros países; **para Argentina hoy en general no se exige**, y declararla limita mucho la segmentación (radio mínimo de ~25 km, sin edad ni intereses), lo que rompería la regla de barrios. Dejala en «ninguna». Si Meta la exige o rechaza anuncios por ese motivo, **pará y avisá al usuario** antes de seguir: cambia toda la estrategia de segmentación.

### Sin Advantage: todo manual
Regla de la agencia: se desactiva **todo** lo «Advantage» que Meta deje desactivar, para tener control:
| Nivel | Opción de Meta | Cómo queda |
|---|---|---|
| Campaña | Configuración de campaña Advantage+ | **Manual** |
| Campaña | Presupuesto de campaña Advantage | **Desactivado**: el presupuesto diario va en cada conjunto |
| Conjunto | Público Advantage+ | **Usar opciones de público originales** |
| Conjunto | Ampliación de la segmentación detallada / públicos similares Advantage | **Desmarcada** |
| Conjunto | Ubicaciones Advantage+ | **Ubicaciones manuales** (ver abajo) |
| Anuncio | Mejoras de contenido Advantage+ (y las de cada formato) | **Todas desactivadas** |
| Anuncio | Creativo/catálogo Advantage+ | No se usa |

Si alguna no se puede apagar en ese objetivo, no la fuerces: anotala en `plan.md` y avisá al usuario.

#### Ubicaciones manuales
Sugerencia, a validar con los resultados: **Facebook e Instagram** → Feed, Historias y Reels (y Explorar de Instagram). Desmarcar Audience Network, Messenger, columna derecha, Marketplace, resultados de búsqueda, videos in-stream y Threads: suelen traer clics de baja calidad. En captación por WhatsApp Meta limita las ubicaciones disponibles: dejá las que ofrezca dentro de esa lista. Anotá lo elegido en `campana.json → conjuntos[].ubicaciones_manuales`.

## Paso 3 · Acompañar la carga (queda como borrador)
**La campaña nunca se publica ni se activa desde la skill: se deja como borrador** para que el usuario la revise a mano.

Dos modos (preguntá cuál prefiere):
- **El usuario carga** con la ficha abierta, y vos respondés dudas. (Recomendado las primeras veces: aprende.) Al terminar, la deja como borrador igual que abajo y la revisa con calma.
- **Te pide que lo hagas en el navegador** (Claude en Chrome o el navegador integrado, con su sesión de Meta abierta): completás los campos según la ficha y la dejás **como borrador**:
  1. Completá campaña, conjunto y anuncios. El Administrador de anuncios va guardando solo los cambios como borrador.
  2. **No aprietes «Publicar»** (ni «Revisar y publicar»). Salí con «Cerrar» y, si Meta pregunta, elegí **guardar como borrador** / conservar los cambios.
  3. Verificá en la lista de campañas que aparezca con la marca **«Borrador»** (o «En borrador») y que no figure como «Activa» ni «En revisión».
  4. Avisale al usuario dónde quedó y pasale el checklist del paso 4 para que lo repase.

Publicar lo aprieta el usuario después de revisar, nunca vos, aunque te lo pida. Nunca cambies medios de pago, límites de gasto ni configuración de la cuenta.

Al terminar la carga: `campana.json → estado: "cargada"` (borrador en Meta, sin publicar).

## Paso 4 · Checklist para revisar el borrador (campo por campo, antes de que el usuario publique)
- [ ] Objetivo correcto: captación = **Interacción + Mensajes**; ventas = **Clientes potenciales + Formulario instantáneo**.
- [ ] Una campaña por propiedad (ventas).
- [ ] Presupuesto diario y fecha de finalización (o recordatorio de pausa) cargados. Total = diario × días coincide con el plan.
- [ ] Ubicación: barrios/pins del plan, **no** la localidad entera ni el país. Revisá que Meta no haya agregado «Argentina» por defecto.
- [ ] Edad e intereses del plan, con **opciones de público originales** (no Público Advantage+) y la ampliación de segmentación desmarcada.
- [ ] **Nada de Advantage**: campaña manual, sin presupuesto de campaña Advantage, ubicaciones manuales (ver tabla de arriba).
- [ ] **«Anuncios de varios anunciantes» DESACTIVADO en cada anuncio** (se revisa uno por uno; duplicar anuncios a veces lo vuelve a activar).
- [ ] **Todas** las mejoras de contenido Advantage+ desactivadas, en cada anuncio.
- [ ] La campaña figura como **Borrador** (no activa, no en revisión).
- [ ] Captación: número de WhatsApp correcto, saludo y preguntas frecuentes cargados.
- [ ] Ventas: formulario «Mayor intención», preguntas de filtro, política de privacidad, pantalla final.
- [ ] Copy con datos de `propiedad.json` y nombre + matrícula del corredor.
- [ ] Vista previa en Reels/Historias: nada importante tapado.
- [ ] Nombres de campaña, conjunto y anuncio según la convención (el análisis depende de ellos).

## Paso 5 · Cuando el usuario avisa que la publicó
- Recién ahí anotá en `campana.json`: `estado: "activa"`, `fechas.inicio`, y los ID de campaña si el usuario los pasa.
- Meta revisa los anuncios (minutos a 24 h). Si rechaza alguno: leé el motivo con el usuario, corregí el copy/creativo según `creativos-y-copys.md` («Qué no poner») y pedí revisión.
- Recordá el calendario: **día 3** solo verificar que entrega y que llegan chats/leads; **no tocar nada** hasta el día 7 (cada cambio fuerte reinicia el aprendizaje de Meta).
- Creá `leads.csv` (de la plantilla) y explicá cómo completarlo: una fila por contacto, se actualiza el estado a medida que avanza.
