/**
 * js/modules/quote.js  — req 46-75
 */
import { api } from './api.js';

// Debounce
function debounce(fn, ms = 300) {
  let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

export function createQuote({ onReady } = {}) {
  const form = document.getElementById('quoteForm');
  if (!form) return;

  // Inputs
  const inputs = {
    client_name:   form.elements.client_name,
    client_email:  form.elements.client_email,
    client_phone:  form.elements.client_phone,
    style:         form.elements.style,
    size:          form.elements.size,
    body_zone:     form.elements.body_zone,
    is_color:      form.elements.is_color,
    design_source: form.querySelectorAll('input[name="design_source"]'),
    description:   form.elements.description,
  };

  // Resumen
  const sumStyle = document.getElementById('sumStyle');
  const sumSize  = document.getElementById('sumSize');
  const sumZone  = document.getElementById('sumZone');
  const sumColor = document.getElementById('sumColor');
  const priceRange = document.getElementById('priceRange');
  const priceDisclaimer = document.getElementById('priceDisclaimer');
  const multiSessionNotice = document.getElementById('multiSessionNotice');

  // Contador chars (req 56)
  const charCount = document.getElementById('charCount');
  inputs.description?.addEventListener('input', () => {
    if (charCount) charCount.textContent = String(inputs.description.value.length);
  });

  // Referencias (req 57-61)
  const uploadArea   = document.getElementById('uploadArea');
  const fileInput    = document.getElementById('referenceFiles');
  const previewsEl   = document.getElementById('uploadPreviews');
  const selectBtn    = document.getElementById('selectFilesBtn');
  const uploadedFiles = [];  // { url, name, dataUrl }

  selectBtn?.addEventListener('click', () => fileInput.click());
  uploadArea?.addEventListener('click', e => {
    if (e.target === uploadArea) fileInput.click();
  });

  ['dragenter','dragover'].forEach(ev => uploadArea?.addEventListener(ev, e => {
    e.preventDefault(); uploadArea.classList.add('dragover');
  }));
  ['dragleave','drop'].forEach(ev => uploadArea?.addEventListener(ev, e => {
    e.preventDefault(); uploadArea.classList.remove('dragover');
  }));
  uploadArea?.addEventListener('drop', e => handleFiles(e.dataTransfer.files));
  fileInput?.addEventListener('change', e => handleFiles(e.target.files));

  const MAX_FILES = 3;
  const MAX_SIZE  = 5 * 1024 * 1024;
  const ALLOWED_MIME = ['image/jpeg','image/png'];

  function handleFiles(fileList) {
    const files = Array.from(fileList);
    for (const file of files) {
      if (uploadedFiles.length >= MAX_FILES) {    // req 57
        alert(`Máximo ${MAX_FILES} imágenes`); break;
      }
      if (!ALLOWED_MIME.includes(file.type)) {    // req 58
        alert(`${file.name}: solo JPG o PNG`); continue;
      }
      if (file.size > MAX_SIZE) {                 // req 59
        alert(`${file.name}: máximo 5MB`); continue;
      }
      addFile(file);
    }
  }

  async function addFile(file) {
    const reader = new FileReader();
    reader.onload = () => {
      const entry = { file, dataUrl: reader.result, uploadedUrl: null };
      uploadedFiles.push(entry);
      renderPreviews();
      // Intento de upload al backend
      const fd = new FormData();
      fd.append('file', file);
      api.upload('/uploads/reference', fd)
        .then(res => { entry.uploadedUrl = res.url; })
        .catch(err => console.warn('upload falló (wireframe):', err.message));
    };
    reader.readAsDataURL(file);
  }

  function renderPreviews() {
    previewsEl.innerHTML = '';
    uploadedFiles.forEach((entry, i) => {
      const wrap = document.createElement('div');
      wrap.className = 'upload-preview';
      wrap.innerHTML = `
        <img src="${entry.dataUrl}" alt="Referencia ${i + 1}" />
        <button type="button" class="upload-preview__remove" aria-label="Quitar" data-i="${i}">✕</button>
      `;
      previewsEl.appendChild(wrap);
    });
    previewsEl.querySelectorAll('.upload-preview__remove').forEach(btn => {
      btn.addEventListener('click', () => {
        const i = Number(btn.dataset.i);
        uploadedFiles.splice(i, 1);     // req 60
        renderPreviews();
      });
    });
  }

  // Validaciones (req 50, 51, 62, 64)
  function showError(fieldName, msg) {
    const el = form.querySelector(`[name="${fieldName}"]`);
    const errEl = form.querySelector(`[data-for="${fieldName}"]`);
    if (msg) {
      el?.classList.add('invalid');
      if (errEl) errEl.textContent = msg;
    } else {
      el?.classList.remove('invalid');
      if (errEl) errEl.textContent = '';
    }
  }
  function validateEmail(v) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v); }
  function validatePhone(v) { return /^\d{10,15}$/.test(v.replace(/\D/g, '')); }

  function readForm() {
    const designRadio = form.querySelector('input[name="design_source"]:checked');
    return {
      client_name:   inputs.client_name.value.trim(),
      client_email:  inputs.client_email.value.trim().toLowerCase(),
      client_phone:  inputs.client_phone.value.replace(/\D/g, ''),
      style:         inputs.style.value,
      size:          inputs.size.value,
      body_zone:     inputs.body_zone.value,
      is_color:      inputs.is_color.checked,
      design_source: designRadio?.value || 'artist',
      description:   inputs.description.value || null,
    };
  }

  function validate(d) {
    let ok = true;
    ['client_name','client_email','client_phone','style','size','body_zone']
      .forEach(f => showError(f, ''));

    if (!d.client_name || d.client_name.length < 2) { showError('client_name', 'Escribe tu nombre'); ok = false; }
    if (!validateEmail(d.client_email))             { showError('client_email', 'Email inválido');  ok = false; }
    if (!validatePhone(d.client_phone))             { showError('client_phone', 'Solo números (10 dígitos)'); ok = false; }
    if (!d.style)     { showError('style', 'Elige un estilo'); ok = false; }
    if (!d.size)      { showError('size', 'Elige un tamaño'); ok = false; }
    if (!d.body_zone) { showError('body_zone', 'Elige una zona'); ok = false; }
    return ok;
  }

  // Precio en vivo (req 71)
  let currentPreview = null;
  const previewPrice = debounce(async () => {
    const d = readForm();
    sumStyle.textContent = d.style || '—';
    sumSize.textContent  = d.size  || '—';
    sumZone.textContent  = d.body_zone || '—';
    sumColor.textContent = d.is_color ? 'A color' : 'B&N';

    if (!d.style || !d.size || !d.body_zone) {
      priceRange.textContent = 'Completa estilo, tamaño y zona';
      priceDisclaimer.textContent = 'Precio aproximado';
      multiSessionNotice.hidden = true;
      currentPreview = null;
      return;
    }

    try {
      const res = await api.post('/appointments/quote-preview', {
        style: d.style, size: d.size, body_zone: d.body_zone,
        is_color: d.is_color, design_source: d.design_source,
      });
      priceRange.textContent      = res.formatted;
      priceDisclaimer.textContent = res.disclaimer;
      multiSessionNotice.hidden   = !res.multi_session;
      currentPreview = res;
    } catch (err) {
      // Fallback wireframe: estimación local simple
      const base = ({ 'pequeño': 800, 'mediano': 1800, 'grande': 4000, 'extra': 8000 })[d.size] || 1000;
      priceRange.textContent = `Estimado ~$${base.toLocaleString('es-MX')} MXN`;
      priceDisclaimer.textContent = 'Sin backend conectado — precio genérico';
      multiSessionNotice.hidden = d.size !== 'extra';
      currentPreview = { energy_points: 40 };
    }
  }, 300);

  // Cualquier cambio en el form → actualiza
  form.addEventListener('input', previewPrice);
  form.addEventListener('change', previewPrice);

  // Botón "ver precio y agendar" (req 65)
  const showPriceBtn = document.getElementById('showPriceBtn');
  showPriceBtn?.addEventListener('click', () => {
    const d = readForm();
    if (!validate(d)) return;
    onReady?.({
      formData: d,
      references: uploadedFiles.map(f => f.uploadedUrl).filter(Boolean),
      preview: currentPreview,
    });
  });

  return {
    fill(partial) {
      // req 21, 40 — prellenar desde SVG o "quiero uno como este"
      if (partial.style)     inputs.style.value     = partial.style;
      if (partial.size)      inputs.size.value      = partial.size;
      if (partial.body_zone) inputs.body_zone.value = partial.body_zone;
      previewPrice();
      document.getElementById('cotizacion')?.scrollIntoView({ behavior: 'smooth' });
    },
    getData: readForm,
    getReferences: () => uploadedFiles.map(f => f.uploadedUrl).filter(Boolean),
  };
}
