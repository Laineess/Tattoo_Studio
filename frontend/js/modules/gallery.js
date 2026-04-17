/**
 * js/modules/gallery.js  — req 26-45
 */
import { api } from './api.js';

const PAGE_LIMIT = 20;  // req 36

export function createGallery({ onWantSame } = {}) {
  const grid          = document.getElementById('galleryGrid');
  const loader        = document.getElementById('galleryLoader');
  const empty         = document.getElementById('galleryEmpty');
  const loadMoreBtn   = document.getElementById('loadMoreBtn');
  const filterBanner  = document.getElementById('filterBanner');
  const filterBannerTx = document.getElementById('filterBannerText');
  const clearFilterBtn = document.getElementById('clearFilterBtn');

  const filterStyle = document.getElementById('filterStyle');
  const filterSize  = document.getElementById('filterSize');
  const filterZone  = document.getElementById('filterZone');
  const filterSort  = document.getElementById('filterSort');

  // Lightbox (req 28-30, 37, 43-45)
  const lightbox      = document.getElementById('lightbox');
  const lightboxImg   = document.getElementById('lightboxImage');
  const lightboxInfo  = document.getElementById('lightboxInfo');
  const closeBtn      = document.getElementById('lightboxClose');
  const prevBtn       = document.getElementById('lightboxPrev');
  const nextBtn       = document.getElementById('lightboxNext');
  const wantSameBtn   = document.getElementById('wantSameBtn');
  const shareWaBtn    = document.getElementById('shareWaBtn');

  let state = { page: 1, items: [], currentIdx: 0, hasMore: true };

  function currentFilters() {
    return {
      style:     filterStyle?.value || '',
      size:      filterSize?.value  || '',
      body_zone: filterZone?.value  || '',
      sort:      filterSort?.value  || 'recent',
    };
  }

  function buildQS(f, page) {
    const p = new URLSearchParams();
    if (f.style)     p.set('style', f.style);
    if (f.size)      p.set('size', f.size);
    if (f.body_zone) p.set('body_zone', f.body_zone);
    p.set('sort', f.sort);
    p.set('page', page);
    p.set('limit', PAGE_LIMIT);
    return p.toString();
  }

  async function load(reset = false) {
    if (reset) { state = { page: 1, items: [], currentIdx: 0, hasMore: true }; grid.innerHTML = ''; }
    if (!state.hasMore) return;

    loader.hidden = false;
    grid.classList.add('loading');   // req 42

    try {
      const data = await api.get('/gallery?' + buildQS(currentFilters(), state.page));
      state.hasMore = data.has_more;
      state.items = state.items.concat(data.items);
      render(data.items);
      empty.hidden = state.items.length > 0;
      loadMoreBtn.style.display = state.hasMore ? 'inline-flex' : 'none';
    } catch (err) {
      console.warn('gallery load error (sin backend):', err.message);
      // En wireframe sin backend: generar placeholders
      renderPlaceholders();
      loadMoreBtn.style.display = 'none';
    } finally {
      loader.hidden = true;
      grid.classList.remove('loading');
    }
  }

  function render(items) {
    items.forEach((item, i) => {
      const idx = state.items.length - items.length + i;
      const el  = document.createElement('article');
      el.className = 'gallery-item wireframe-block';
      el.dataset.style = item.style;
      el.dataset.zone  = item.body_zone;
      el.setAttribute('data-label', `IMAGEN ${item.style} · ${item.body_zone}`);
      el.setAttribute('role', 'listitem');
      el.setAttribute('tabindex', '0');

      // req 27 — lazy loading; req 41 — alt SEO
      if (item.thumbnail_url || item.image_url) {
        const img = document.createElement('img');
        img.loading = 'lazy';
        img.src     = item.thumbnail_url || item.image_url;
        img.alt     = item.alt_text || `Tatuaje ${item.style} en ${item.body_zone}`;
        el.appendChild(img);
      } else {
        el.innerHTML = `<span class="wf-tag">img ${idx + 1}</span>`;
      }

      const overlay = document.createElement('div');
      overlay.className = 'gallery-item__overlay';
      overlay.textContent = `${item.style} · ${item.size} · ${item.body_zone}`;
      el.appendChild(overlay);

      el.addEventListener('click', () => openLightbox(idx));
      el.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openLightbox(idx); }
      });

      grid.appendChild(el);
    });
  }

  function renderPlaceholders() {
    const styles = ['blackwork','realismo','geometrico','tradicional','acuarela','fineline'];
    const zones  = ['brazo','espalda','pecho','pierna','hombro','antebrazo'];
    const sizes  = ['pequeño','mediano','grande'];
    const items = [];
    for (let i = 0; i < 9; i++) {
      items.push({
        id: i + 1,
        style: styles[i % styles.length],
        body_zone: zones[i % zones.length],
        size:  sizes[i % sizes.length],
        alt_text: `Placeholder ${i + 1}`,
        image_url: null, thumbnail_url: null,
      });
    }
    state.items = items;
    render(items);
    empty.hidden = true;
  }

  /* Lightbox */
  function openLightbox(idx) {
    state.currentIdx = idx;
    lightbox.removeAttribute('hidden');
    document.body.style.overflow = 'hidden';
    updateLightbox();
  }
  function closeLightbox() {
    lightbox.setAttribute('hidden', '');
    document.body.style.overflow = '';
  }
  function navigate(dir) {
    state.currentIdx = (state.currentIdx + dir + state.items.length) % state.items.length;
    updateLightbox();
  }
  function updateLightbox() {
    const item = state.items[state.currentIdx];
    if (!item) return;
    lightboxImg.innerHTML = item.image_url
      ? `<img src="${item.image_url}" alt="${item.alt_text || ''}" />`
      : `<span class="wf-tag">imagen ${state.currentIdx + 1} (placeholder)</span>`;
    lightboxInfo.innerHTML = `<span class="wf-tag">${item.style} · ${item.size} · ${item.body_zone}</span>`;
    wantSameBtn.onclick = () => { onWantSame?.(item); closeLightbox(); };
    shareWaBtn.onclick  = () => shareToWhatsApp(item);
  }
  function shareToWhatsApp(item) {
    const msg = encodeURIComponent(
      `Me gusta este tatuaje (${item.style} / ${item.body_zone}): ${location.origin}${item.image_url || ''}`
    );
    window.open(`https://wa.me/?text=${msg}`, '_blank');
  }

  closeBtn?.addEventListener('click', closeLightbox);
  prevBtn?.addEventListener('click', () => navigate(-1));
  nextBtn?.addEventListener('click', () => navigate(1));
  lightbox?.addEventListener('click', e => { if (e.target === lightbox) closeLightbox(); });

  // req 45 — Escape / flechas
  document.addEventListener('keydown', e => {
    if (lightbox.hasAttribute('hidden')) return;
    if (e.key === 'Escape')    closeLightbox();
    if (e.key === 'ArrowLeft')  navigate(-1);
    if (e.key === 'ArrowRight') navigate(1);
  });

  // req 43 — swipe móvil
  let touchX = 0;
  lightbox.addEventListener('touchstart', e => { touchX = e.touches[0].clientX; }, { passive: true });
  lightbox.addEventListener('touchend', e => {
    const diff = touchX - e.changedTouches[0].clientX;
    if (Math.abs(diff) > 50) navigate(diff > 0 ? 1 : -1);
  }, { passive: true });

  // Filtros y "ver más"
  [filterStyle, filterSize, filterZone, filterSort].forEach(el => {
    el?.addEventListener('change', () => {
      load(true);
      updateBanner();
    });
  });

  loadMoreBtn?.addEventListener('click', () => { state.page++; load(false); });

  // req 19 — quitar filtro
  clearFilterBtn?.addEventListener('click', () => {
    [filterStyle, filterSize, filterZone].forEach(s => { if (s) s.value = ''; });
    updateBanner();
    load(true);
  });

  function updateBanner() {
    const f = currentFilters();
    const parts = [];
    if (f.style)     parts.push(f.style);
    if (f.size)      parts.push(f.size);
    if (f.body_zone) parts.push(`trabajos en ${f.body_zone}`);
    if (parts.length) {
      filterBanner.hidden = false;
      filterBannerTx.textContent = parts.join(' · ');
    } else {
      filterBanner.hidden = true;
    }
  }

  // Interfaz pública
  return {
    load,
    filterByZone(zone) {
      // req 17, 18, 21 — activar filtro de zona desde SVG
      filterZone.value = zone;
      updateBanner();
      load(true);
      document.getElementById('galeria')?.scrollIntoView({ behavior: 'smooth' });
    },
    clear() {
      [filterStyle, filterSize, filterZone].forEach(s => { if (s) s.value = ''; });
      updateBanner();
      load(true);
    },
  };
}
