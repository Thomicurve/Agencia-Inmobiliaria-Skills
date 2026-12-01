// Extractor de Argenprop para correr en el navegador (javascript_tool) sobre una página
// de resultados del tipo https://www.argenprop.com/<tipo>/venta/<localidad>/dueno-directo
// Devuelve {total, siguiente, avisos:[...]} con SOLO los avisos de dueño directo
// (descarta los "sugeridos" que Argenprop mezcla al final, que suelen ser de inmobiliarias).
// Guardá la lista `avisos` (de todas las páginas) en un .json y pasalo a buscar.py con --sumar.
(() => {
  const txt = (el) => (el ? el.innerText.replace(/\s+/g, ' ').trim() : '');
  const loc = (document.querySelector('h1') || {}).innerText || '';
  const localidad = (loc.match(/en venta en ([^,]+)/i) || [])[1] || '';
  const avisos = [...document.querySelectorAll('.listing__item a.card')]
    .filter((a) => a.getAttribute('esavisosugerido') !== 'True')
    .map((a) => ({
      link: a.href.split('?')[0],
      id: a.getAttribute('idaviso'),
      anunciante_id: a.getAttribute('idanunciante'),
      localidad: localidad.trim(),
      direccion: txt(a.querySelector('.card__address')).replace(/\s*\.\.\s*otros\.\.\s*/g, ' ').replace(/\s+,/g, ','),
      precio: txt(a.querySelector('.card__price')),
      caracteristicas: [...a.querySelectorAll('.card__main-features li, .card__common-data span')].map(txt).join(' | '),
      titulo: txt(a.querySelector('.card__title')),
      descripcion: txt(a.querySelector('.card__info')),
      publicador: txt(a.querySelector('.card__agent, .card__publisher')),
    }));
  const sig = [...document.querySelectorAll('a')].find((x) => /pagina-\d+/.test(x.href) && /siguiente|›|»/i.test(x.innerText + x.getAttribute('aria-label')));
  return { total: loc.trim(), siguiente: sig ? sig.href : null, avisos };
})();
