/**
 * js/app.js
 * Orquesta todos los módulos.
 */

import { initNavbar }        from './modules/navbar.js';
import { initCarousel }      from './modules/carousel.js';
import { initBodyExplorer }  from './modules/bodyExplorer.js';
import { createGallery }     from './modules/gallery.js';
import { createQuote }       from './modules/quote.js';
import { createCalendar }    from './modules/calendar.js';

// Inicialización
document.addEventListener('DOMContentLoaded', () => {

  initNavbar();
  initCarousel();

  // Galería
  const gallery = createGallery({
    onWantSame: (item) => {
      // req 30, 40 — prellenar cotizador
      quote.fill({
        style: item.style,
        size:  item.size,
        body_zone: item.body_zone,
      });
    },
  });

  // Explorador corporal
  initBodyExplorer({
    onZoneClick: (zone) => {
      // req 16-18, 21 — filtra galería y prellena cotizador
      gallery.filterByZone(zone);
      quote.fill({ body_zone: zone });
    },
  });

  // Cotizador
  const quote = createQuote({
    onReady: ({ formData, references, preview }) => {
      // req 76 — abrir calendario con puntos calculados
      calendar.open(
        { ...formData, reference_images: references },
        preview?.energy_points || 40,
      );
    },
  });

  // Calendario
  const calendar = createCalendar({
    onConfirm: (res) => {
      // req 89-90 — modal con ticket + limpiar
      document.getElementById('ticketNumber').textContent = res.ticket_number || '—';
      document.getElementById('confirmModal').removeAttribute('hidden');
      document.getElementById('quoteForm').reset();
      calendar.close();
    },
  });

  // Modal close
  document.getElementById('modalCloseBtn')?.addEventListener('click', () => {
    document.getElementById('confirmModal').setAttribute('hidden', '');
    document.getElementById('inicio')?.scrollIntoView({ behavior: 'smooth' });
  });
  document.querySelector('#confirmModal .modal__backdrop')?.addEventListener('click', () => {
    document.getElementById('confirmModal').setAttribute('hidden', '');
  });

  // Cargar galería al inicio
  gallery.load(true);

  console.log('%c🖤 Tattoo Studio — Wireframe v1.0', 'background:#000;color:#fff;padding:6px 12px;font-family:monospace');
  console.log('%cFrontend listo — API esperada en /api/v1', 'color:#555;font-family:monospace');
});
