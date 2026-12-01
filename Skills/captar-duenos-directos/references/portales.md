# Portales: cómo se leen

Revisado el 27/11/2026. Si un portal cambia, este es el lugar para anotar cómo quedó.

## Zonaprop (script)
- URL: `https://www.zonaprop.com.ar/<tipo>-venta-<localidad>-dueno-directo.html`, página N: `...-dueno-directo-pagina-N.html` (si te pasás, redirige a la 1).
- Tipos: `inmuebles` (todos), `casas`, `departamentos`, `ph`, `terrenos`, `locales-comerciales`, `oficinas-comerciales`, `cocheras`, `quintas-vacacionales`, `bodegas-galpones`, `campos`.
- Los datos vienen en un JSON dentro de la página: `window.__PRELOADED_STATE__` → `listStore.listPostings` (30 por página) y `listStore.paging` (total, páginas).
- Por aviso: `whatsApp` (a veces vacío), `publisher.name` y `publisher.mainPhone`, `flagsFeatures` con `duenoDirecto`, `postingLocation` (calle, barrio, ciudad), `mainFeatures` (m², dormitorios, baños, cocheras), `priceOperationTypes`, `descriptionNormalized`, `modified_date`.
- Volumen aprox. (dueño directo, todos los tipos): Rosario 250, Funes 36, Roldán 23, Ibarlucea 16, Pueblo Esther 14, Alvear 13, el resto menos de 10.

## MercadoLibre (script)
- URL: `https://inmuebles.mercadolibre.com.ar/[<tipo>/]venta/santa-fe/<localidad>/dueno-directo/`, página N: `..._Desde_<48·(N-1)+1>_NoIndex_True`.
- Tipos: `casas`, `departamentos`, `ph`, `terrenos-lotes`, `locales`, `oficinas`, `cocheras`, `quintas`, `campos`.
- Los avisos están como objetos `"polycard":{...}` en la página (cada uno aparece repetido; el script los deduplica). Se filtran los que no son inmuebles (`category_path` empieza con `MLA1459`).
- **No muestra teléfono ni nombre** sin iniciar sesión: quedan en el CRM sin teléfono, para consultar desde el aviso.
- La API pública (`api.mercadolibre.com/sites/MLA/search`) devuelve 403 sin credenciales.
- Volumen aprox.: Rosario ~50, Roldán 1, Funes 0.

## Argenprop (navegador)
- Las descargas automáticas reciben un "202" vacío (control anti-bots). **No intentar esquivarlo**: se lee desde el navegador integrado con `scripts/argenprop.js`.
- URL: `https://www.argenprop.com/<tipo>/venta/<localidad>/dueno-directo`, página N: `?pagina-N`.
- Tipos: `inmuebles`, `casas`, `departamentos`, `ph`, `terrenos`, `locales`, `oficinas`, `cocheras`, `quintas`.
- Cada aviso es `.listing__item a.card` con atributos (`idaviso`, `idanunciante`, `esavisosugerido`). Los que tienen `esavisosugerido="True"` son sugeridos (no son dueño directo): se descartan.
- El nombre del que publica viene abreviado ("Publica: daniel n"). El teléfono completo solo aparece dejando un email en el aviso: no lo hacemos.
- Volumen aprox.: Rosario 8 (incluye barrios de Funes).

## Detección de "falsos dueños"
Una ficha va a "dudosos" si:
- la descripción menciona matrícula, C.O.C.I.R., CMCPSF, corredor inmobiliario, honorarios, desarrolladora, fideicomiso, preventa, en pozo, constructora, "construye", "nuestras referencias";
- es un fondo de comercio / negocio;
- el mismo teléfono o publicador tiene 4 o más avisos en la búsqueda (`--max-por-contacto`);
- el portal no lo marca como dueño directo, o el título habla de alquiler.
