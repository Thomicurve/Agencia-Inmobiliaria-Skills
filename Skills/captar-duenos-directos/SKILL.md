---
name: captar-duenos-directos
description: Busca en los portales inmobiliarios (Zonaprop, MercadoLibre y Argenprop) avisos de VENTA publicados por dueño directo en Rosario, Funes, Roldán y alrededores, filtra los que parecen inmobiliarias, descarta los que ya están en el CRM, arma un mensaje de captación personalizado para cada uno y los carga en el CRM de Notion ("CRM Captaciones") como "Por contactar". Úsala cuando el usuario pida buscar dueños directos, propietarios que venden solos, "dueño vende", avisos sin inmobiliaria, captar propiedades desde portales, hacer scraping de Zonaprop / Argenprop / MercadoLibre, o llenar el CRM de captaciones (por ejemplo "buscame casas de dueño en Funes hasta 150 mil dólares" o "traeme todos los dueños directos de Rosario").
---

# Captar dueños directos (leer primero)

Esta skill junta avisos de **venta por dueño directo** de los portales y los deja en el **CRM Captaciones** de Notion, cada uno con su mensaje listo para mandar. `{SKILL}` es la carpeta de esta skill; `{AG}` es la raíz de la agencia (`{SKILL}/../..`). Hablá en español rioplatense, claro y sin jerga: quien te usa puede no ser técnico. Ejecutá vos los comandos.

**La skill no manda mensajes.** Solo busca y carga. El que escribe al dueño es la persona, desde su WhatsApp.

## Dónde queda cada cosa

| Qué | Dónde |
|---|---|
| CRM | Notion → base **CRM Captaciones**, fuente `collection://42445b3b-e1f0-81b7-bec0-000b0de332e9`. Columnas: Propietario (título), Teléfono, Propiedad, Link publicación, Mensaje a enviar, Notas, Estado (Por contactar / Contactado / Visita agendada / Captada / Descartada), Fecha de contacto. Si no la encontrás, buscala con `notion-search` "CRM Captaciones" y volvé a leer el esquema con `notion-fetch`. |
| Script | `{SKILL}/scripts/buscar.py` (Zonaprop + MercadoLibre, y arma todo) |
| Argenprop | `{SKILL}/scripts/argenprop.js` (se corre en el navegador integrado) |
| Mensaje base | `{SKILL}/templates/mensaje.txt` (compartido por toda la agencia) |
| Búsquedas | `{AG}/Dueños directos/` — **solo local, nunca al repo** (tiene teléfonos). Adentro: `ajustes.json` (firma de quien manda), `historial.csv` (todo lo ya cargado) y una carpeta por búsqueda. |
| Python | el de `{AG}/config.local.json` → `"python"`. Si falta, sugerí correr `instalar.ps1`. Solo usa la biblioteca estándar. |
| Detalle de portales | `{SKILL}/references/portales.md` (URLs, qué dato trae cada uno, límites) |

## Paso a paso

### 1. Entender el pedido (sin preguntar de más)
Sacá del pedido: **tipo** (`casa`, `departamento`, `ph`, `terreno`, `local`, `oficina`, `cochera`, `quinta`, `galpon`, `campo` o `todos`), **localidades**, **precio** (USD), **dormitorios mínimos**, **antigüedad del aviso** y **portales**.
- Sin localidad → `principales` (Rosario, Funes, Roldán). "Alrededores", "toda la zona", "Gran Rosario" → `alrededores` (suma Baigorria, Pérez, Ibarlucea, VGG, Capitán Bermúdez, Pueblo Esther, Alvear, Soldini, Zavalla, Puerto San Martín, Fray Luis Beltrán).
- Sin tipo → `todos`. Sin portales → los tres.
- Solo preguntá (con AskUserQuestion) si algo es ambiguo de verdad.

### 2. Revisar `ajustes.json`
`{AG}/Dueños directos/ajustes.json` (se crea solo en la primera búsqueda desde `{SKILL}/templates/ajustes.json`). Si `firma` está vacía, preguntá cómo se llama quien va a mandar los mensajes. Si `link_ejemplo` está vacío, ofrecé poner el link de un reel de propiedad (si no hay, el mensaje sale con `[link a un video de ejemplo]` para completar a mano). No preguntes de nuevo lo que ya está.

### 3. Bajar lo que ya está en el CRM (para no repetir)
Con `notion-query-data-sources` en modo SQL:
```sql
SELECT "Link publicación", "Teléfono" FROM "collection://42445b3b-e1f0-81b7-bec0-000b0de332e9"
```
Guardá cada link y cada teléfono, uno por línea, en `{AG}/Dueños directos/ya_en_crm.txt` (pisalo cada vez). Si el plan de Notion no deja usar SQL, usá modo `view` con la vista de la base y paginá con `next_cursor`. Además, el script siempre descarta lo que esté en `historial.csv`.

### 4. Argenprop desde el navegador (si está entre los portales)
Argenprop frena las descargas automáticas, así que se lee **como lo vería una persona** con el navegador integrado (`mcp__Claude_Browser__*`):
1. Por cada localidad y tipo: `navigate` a `https://www.argenprop.com/<tipo>/venta/<localidad>/dueno-directo` (tipos: `inmuebles`, `casas`, `departamentos`, `ph`, `terrenos`, `locales`, `oficinas`, `cocheras`, `quintas`; localidades: mismos slugs que en el script).
2. `javascript_tool` con el contenido de `{SKILL}/scripts/argenprop.js` (leelo y pasalo entero). Devuelve `{total, siguiente, avisos}`; ya descarta los "sugeridos" de inmobiliarias.
3. Si `siguiente` no es null, navegá ahí y repetí. Si la página tiene más de ~20 avisos y `siguiente` vino vacío, probá `...?pagina-2`.
4. Juntá todos los `avisos` en una lista y guardala en `<carpeta temporal>/argenprop.json`.
- Si aparece un captcha o un "verificá que sos humano": **no lo resuelvas**. Salteá Argenprop y avisá.
- Ojo: la búsqueda de Rosario en Argenprop incluye barrios de Funes (ej. Los Troncos); no pasa nada, el barrio queda en la ficha.

### 5. Correr la búsqueda
```
<python> -I "{SKILL}/scripts/buscar.py" buscar --localidades rosario,funes --tipos casa --precio-max 150000 --excluir "{AG}/Dueños directos/ya_en_crm.txt" --sumar "<...>/argenprop.json" --nombre "casas Funes hasta 150k"
```
Otras opciones: `--precio-min`, `--dorm-min`, `--dias 30` (avisos actualizados en el último mes), `--con-telefono` (solo los que tienen teléfono), `--portales zonaprop,mercadolibre`, `--max-paginas` (10 por defecto; 30 avisos por página en Zonaprop, 48 en MercadoLibre). Tarda ~1,5 s por página (pausa a propósito para no saturar los portales).

Deja en `{AG}/Dueños directos/<fecha hora nombre>/`: `resumen.md` (tabla para revisar), `candidatos.json` (todo), `para_notion.json` (los limpios, listos para cargar) y `dudosos_notion.json` (los que tienen alertas).

### 6. Mostrar y confirmar antes de cargar
Contale al usuario, corto: cuántos avisos se leyeron, cuántos nuevos, cuántos con teléfono, cuántos dudosos y por qué (mismo teléfono en muchos avisos, la descripción menciona matrícula/corredor/constructora, fondo de comercio…). Mostrá 5–10 ejemplos y un mensaje de muestra. Preguntá: **¿cargo los N nuevos? ¿y los dudosos?** Si pidió "cargalos directo", no vuelvas a preguntar.

Antes de cargar, **pasá vos la vista por cada tanda** (título + publicador en `candidatos.json`) y sacá lo que el script no detectó. En la primera carga se colaron, sobre todo en MercadoLibre: constructoras ("a estrenar", "financiamos cuotas", varias unidades del mismo edificio), loteos, negocios (gimnasio, heladería), cosas que no son inmuebles (cunas náuticas), propiedades fuera de la zona y el mismo aviso publicado en dos portales (dejá el que tiene teléfono). Si encontrás un patrón nuevo, sumalo a `SENALES_INMOBILIARIA` / `NO_INMUEBLE` en el script. Los descartados igual se registran en el historial (paso 8) para que no vuelvan a aparecer.

Podés mejorar mensajes puntuales antes de cargar (ej. un gancho mejor leyendo la descripción en `candidatos.json`), pero sin inventar nada que no diga el aviso.

### 7. Cargar en Notion
`notion-create-pages` con `parent: {"type": "data_source_id", "data_source_id": "42445b3b-e1f0-81b7-bec0-000b0de332e9"}` y `pages: [{"properties": <fila>}]`, tomando cada fila tal cual de `para_notion.json` (las claves ya son los nombres de las columnas). De a **25 filas por llamada** (los mensajes son largos). Sin contenido de página. No toques "Fecha de contacto" (se completa al escribirle).
Si una llamada falla, reintentá esa tanda sola; no dupliques las que ya entraron (revisá con una consulta SQL por "Link publicación").

### 8. Registrar
```
<python> -I "{SKILL}/scripts/buscar.py" registrar "<carpeta de la búsqueda>"            # cargó para_notion.json
<python> -I "{SKILL}/scripts/buscar.py" registrar "<carpeta>" --archivos para_notion.json dudosos_notion.json   # recomendado: así tampoco vuelven los dudosos
```
Así no vuelven a aparecer. Cerrá con: cuántos se cargaron, cuántos tienen teléfono, el link a la base de Notion, y recordale que cada mensaje se revisa antes de mandar (y completar el `[link]` si quedó).

## Reglas
- **Solo venta y solo dueño directo**: todas las búsquedas van con el filtro "dueño directo" del portal; el script además marca como dudoso lo que huele a inmobiliaria, desarrolladora o fondo de comercio.
- **No mandes mensajes, no hagas login en los portales, no completes formularios de contacto ni "ver teléfono"**, y no resuelvas captchas. Si un aviso no muestra el teléfono, queda en el CRM con la nota "pedirlo desde el aviso".
- **Datos personales**: los teléfonos solo van a Notion y a `{AG}/Dueños directos/` (está en `.gitignore`). Nunca los pegues en archivos del repo ni en commits.
- No cambies las columnas del CRM sin que el usuario lo pida.
- Si un portal cambia su página y el script deja de encontrar datos (mensaje "no encontré los datos en la página"), avisá y revisá `references/portales.md` para ajustar el script.
- Si cambia el flujo, actualizá `docs/10-duenos-directos.md`.
