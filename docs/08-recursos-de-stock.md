# 08 · Recursos de stock (videos, fotos e íconos)

Cuando en un reel decís algo que se puede **mostrar** —«cerramos el trato», «te entrego las llaves», «firmamos la escritura»— Claude puede buscar un video o una foto que lo ilustre y meterlo en el reel unos segundos, o bajar íconos para las tarjetas.

## De dónde salen
| Fuente | Qué tiene | ¿Hay que citar al autor? | ¿Necesita clave? |
|---|---|---|---|
| **Pexels** | videos y fotos | No, uso comercial libre | Sí, gratis |
| **Pixabay** | videos, fotos e ilustraciones | No, uso comercial libre | Sí, gratis |
| **Iconify** | íconos (solo familias de licencia libre) | No | No |

Igual, Claude anota de dónde salió cada archivo en `creditos.json`, por las dudas.

## Sacar las claves (una sola vez por compu, 2 minutos)
1. **Pexels**: entrá a pexels.com/api, creá una cuenta gratis y tocá «Your API Key». Copiá la clave.
2. **Pixabay**: entrá a pixabay.com/api/docs con una cuenta gratis; la clave aparece en la sección «Parameters» (en verde).
3. Pegale las dos claves a Claude: *«Guardá estas claves de Pexels y Pixabay: …»*. Las guarda en `config.local.json`, que **no se sube** a GitHub.

Sin claves, los íconos funcionan igual.

## Cómo pedirlo
- Mientras hacés un reel: en el **plan de gráficos** Claude marca qué momentos llevan un video de stock. Aprobás o pedís cambios.
- Directo: *«En la parte de "cerramos el trato" poné un video de un apretón de manos.»*
- Para tener a mano: *«Buscame 3 videos de entrega de llaves y guardalos en el Banco.»*

Claude te muestra una hoja con miniaturas numeradas y vos elegís (o elige él si hiciste revisión rápida).

## Reglas
- **Propiedades: nunca** casas, ambientes ni barrios de stock (el comprador piensa que es la propiedad). Íconos sí.
- **Captación**: hasta 3 por reel, de 1,5 a 3 segundos.
- **Marca personal**: hasta 2 por reel; lo que vende sos vos.
- Nunca en los 2 primeros segundos ni encima del CTA.
- Se busca en inglés (anda mucho mejor): Claude traduce solo.

## Dónde quedan
- Los del reel: `<carpeta del reel>/recursos/<tema>/`.
- Los que se reusan: `Reels con Claude/Banco/<tema>/`. Claude mira ahí primero antes de buscar de nuevo.
- Los videos y fotos **no se suben** a GitHub (pesan). Los íconos que guardes en `Estilos/<Tipo>/recursos/iconos/` sí.
