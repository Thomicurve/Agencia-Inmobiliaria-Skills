# 09 · Portadas en Canva (plantillas del equipo)

Sirven para hacer las portadas de una propiedad **en Canva, sin Claude**. Hay tres:

| Plantilla | Para qué | Tamaño | Archivo (en `Reels con Claude/Formatos/portada-canva/`) |
|---|---|---|---|
| **Reel** | portada del reel (vertical) | 1080 × 1920 | `Portada reel - plantilla Canva.pptx` |
| **Fotos** | primera foto del carrusel de Instagram / TikTok (horizontal) | 1440 × 1080 | `Portada fotos - plantilla Canva.pptx` |
| **Vertical** | portada vertical con el **precio grande** (carrusel vertical, historias, TikTok) | 1080 × 1920 | `Portada vertical - plantilla Canva.pptx` |

![Reel](../Reels%20con%20Claude/Formatos/portada-canva/Portada%20reel%20-%20plantilla%20Canva%20-%20vista%20previa.png)
![Fotos](../Reels%20con%20Claude/Formatos/portada-canva/Portada%20fotos%20-%20plantilla%20Canva%20-%20vista%20previa.png)
![Vertical](../Reels%20con%20Claude/Formatos/portada-canva/Portada%20vertical%20-%20plantilla%20Canva%20-%20vista%20previa.png)

---

## A · Preparar las plantillas (lo hace una sola persona, una vez por plantilla)

1. En Canva: **Crear un diseño → Importar archivo** y elegí el `.pptx` (o arrastralo a la página de inicio de Canva).
2. Abrí el diseño y compará con su vista previa (el `.png` que está al lado). Revisá:
   - **Tipografías.** Poppins y Cormorant ya están en Canva. **Gilroy** (precio y números) seguramente no:
     - Con Canva Pro / Teams: **Kit de marca → Fuentes → Subir** `Reels con Claude/Marca/tipografias/Gilroy-ExtraBold.otf` y `Gilroy-Light.otf`, y elegila en el precio y los números.
     - Sin Pro: **Montserrat** (ExtraBold para los números, Light para "USD").
   - **Título** (opcional): el original es un poco más grueso. Si querés igualarlo, elegí Cormorant **Medium** o **SemiBold** cursiva.
   - **Sombra del título** (opcional): seleccionalo → **Efectos → Sombra**, suave.
3. Renombrá el diseño: **Portada reel - plantilla** / **Portada fotos - plantilla**.
4. **Compartir → Enlace de plantilla** (si no aparece: Compartir → "Más" → Plantilla). Copiá el enlace y pasáselo al equipo.
   - Cada persona que lo abre recibe **su propia copia**: no puede romper la original.
   - Con Canva Teams también se puede marcar como **Plantilla de marca** y aparece sola en el Kit de marca.

## B · Hacer una portada (cualquiera del equipo)

1. Abrí el **enlace de plantilla** → **Usar plantilla**.
2. **Foto:** subila y **arrastrala encima del recuadro "Arrastrá acá…"**: se reemplaza sola y queda detrás de todo. Para encuadrarla: doble clic en la foto y movela.
   - Reel: un cuadro del video (captura del momento que mejor se vea).
   - Fotos: la foto del frente. Que la casa quede a la **izquierda**; la derecha se oscurece para los datos.
   - Vertical: la foto del frente (horizontal sirve). La parte de arriba se funde en azul detrás del precio y la de abajo queda tapada por la tarjeta: que la casa quede **en el medio**.
3. **Textos:** doble clic sobre cada uno y escribí. **Los datos sacalos de la ficha de la propiedad, no de memoria.**
   - Encabezado: `CASA EN VENTA` (y en el reel, la segunda línea: `DOS PLANTAS · 4 AÑOS`).
   - Título: 2 o 3 palabras que venden la casa (`Pileta y quincho`, `A estrenar`, `Vista al lago`). La palabrita del medio (y, con, de) va en gris claro. En la de fotos el título va en **dos renglones**, cada uno es un texto aparte.
   - Dirección · localidad, precio, dormitorios, m² cubiertos y m² de lote.
   - Fotos: las etiquetas con tilde (`Apto crédito`, `Permuta x depto en Rosario`). Si una no corresponde, borrá sus tres piezas (fondo, tilde y texto).
   - Vertical: arriba la píldora `CASA EN VENTA · LOCALIDAD`; en la tarjeta m² cubiertos, m² de lote y años; abajo de eso los rasgos (`Pileta · Quincho con parrilla`) y las etiquetas con tilde (`Apto crédito`, `Acepta permuta` + el detalle en cursiva). Si una etiqueta no corresponde, borrá su tilde y sus textos y centrá la otra.
4. **Descargar → PNG** (calidad máxima). Sale en el tamaño justo para subir.

### Si algo no entra
- Título largo: achicá la letra o usá menos palabras.
- Etiqueta más larga: estirá el fondo de la etiqueta hacia los costados y volvé a centrarla.
- Encabezado más largo (ej. `DEPTO EN ALQUILER`, en la de fotos): corré las dos rayitas para que no lo toquen.
- Píldora de la vertical: si el texto cambia de largo, estirá la píldora blanca hacia los costados y volvé a centrarla.
- Rasgos largos (vertical): achicá la letra hasta que entren en un renglón dentro de la tarjeta.
- No muevas el logo, la tarjeta ni las tarjetitas: así todas las portadas quedan iguales en el perfil.

---

## Para Claude / regenerar las plantillas

Las arma `Reels con Claude/Formatos/portada-canva/armar_portada_canva.py` (necesita `python-pptx`, ya está en los requisitos). Desde `Reels con Claude/`:

- Plantillas genéricas (las tres): `python Formatos/portada-canva/armar_portada_canva.py`
- Una sola: `--formato reel`, `--formato fotos` o `--formato vertical`.
- Ejemplo con datos reales: `--formato vertical --propiedad "Propiedades/<Localidad> - <Dirección>" --foto <foto.jpg> [--encuadre 0] [--titulo "..."] [--rasgos "..."]`. Toma los datos de `propiedad.json` y guarda `Portada Canva - vertical.pptx` (o `- fotos`, `- reel`) en la carpeta de la propiedad (no se sube al repo). `--encuadre` elige qué parte de la foto se ve de costado (0 izquierda, 0.5 centro, 1 derecha).
- Si cambia el diseño de una portada, se cambia en ese script y se vuelve a importar en Canva.
