# 10 · Dueños directos: de los portales al CRM

Skill: `captar-duenos-directos`. Le pedís a Claude que busque avisos de **venta de dueño directo** y él los deja cargados en Notion → **CRM Captaciones**, cada uno con el mensaje listo para mandar por WhatsApp.

## Pedidos típicos
> *Buscame todos los dueños directos que venden en Rosario, Funes y Roldán y cargalos al CRM.*
> *Buscame casas de dueño en Funes hasta 200 mil dólares, de 3 dormitorios o más.*
> *Traé terrenos de dueño directo en toda la zona publicados en el último mes, solo los que tienen teléfono.*

Sin localidad busca en Rosario, Funes y Roldán. "Toda la zona" / "alrededores" suma Baigorria, Pérez, Ibarlucea, Villa Gobernador Gálvez, Capitán Bermúdez, Pueblo Esther, Alvear, Soldini, Zavalla, Puerto San Martín y Fray Luis Beltrán.

## Qué hace Claude
1. Mira qué hay ya en el CRM, para no repetir a nadie.
2. Lee **Zonaprop** y **MercadoLibre** con un script, y **Argenprop** desde el navegador integrado (Argenprop no deja leerlo de otra forma).
3. Separa los **dudosos**: avisos que mencionan matrícula, corredor, constructora, fondos de comercio, o el mismo teléfono con muchos avisos (suelen ser inmobiliarias que se hacen pasar por dueños).
4. Arma el mensaje para cada uno (saludo con el nombre si se sabe, el tipo de propiedad y la calle, y algo lindo que tenga: pileta, jardín, galería…).
5. Te muestra el resumen y **te pregunta antes de cargar**.
6. Carga en Notion con Estado **Por contactar**.

## Lo que tenés que saber
- **Claude no manda mensajes.** Vos revisás cada uno en Notion y lo mandás desde tu WhatsApp. Después cambiás el Estado y ponés la Fecha de contacto.
- **Teléfonos**: Zonaprop casi siempre lo trae (WhatsApp del aviso). MercadoLibre y Argenprop no lo muestran sin dejar tus datos: esas fichas quedan con la nota "pedirlo desde el aviso".
- **Tu firma** y el **link del video de ejemplo** que va en el mensaje se guardan en `Dueños directos/ajustes.json` (uno por compu). El texto base del mensaje es el mismo para todos: `Skills/captar-duenos-directos/templates/mensaje.txt`. Si lo querés cambiar, pedíselo a Claude.
- La carpeta `Dueños directos/` **no se sube a GitHub** (tiene teléfonos). Lo importante queda en Notion.
- Lo ya cargado queda anotado en `Dueños directos/historial.csv`: en la próxima búsqueda solo aparecen avisos nuevos.
- Si un portal cambia su página y deja de funcionar, Claude te avisa; los detalles técnicos están en `Skills/captar-duenos-directos/references/portales.md`.
