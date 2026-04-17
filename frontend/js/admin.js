/**
 * js/admin.js
 * Lógica del panel administrativo.
 */

import { api, CONFIG } from './modules/api.js';

// ═══════════════════════════════════════════════
// AUTH
// ═══════════════════════════════════════════════
const TOKEN_KEY = 'access_token';
const USER_KEY  = 'admin_user';

function getToken()  { return localStorage.getItem(TOKEN_KEY); }
function setToken(t) { localStorage.setItem(TOKEN_KEY, t); }
function clearAuth() { localStorage.removeItem(TOKEN_KEY); localStorage.removeItem(USER_KEY); }

function getUser() {
  try { return JSON.parse(localStorage.getItem(USER_KEY)); } catch { return null; }
}
function setUser(u) { localStorage.setItem(USER_KEY, JSON.stringify(u)); }

// ═══════════════════════════════════════════════
// AUTO-LOGOUT por inactividad (req 104)
// ═══════════════════════════════════════════════
const INACTIVITY_MS = 2 * 60 * 60 * 1000;   // 2 horas
let inactivityTimer;

function resetInactivityTimer() {
  clearTimeout(inactivityTimer);
  inactivityTimer = setTimeout(() => {
    alert('Sesión expirada por inactividad');
    doLogout();
  }, INACTIVITY_MS);
}

['click', 'keydown', 'mousemove', 'scroll', 'touchstart'].forEach(ev =>
  document.addEventListener(ev, resetInactivityTimer, { passive: true })
);

// ═══════════════════════════════════════════════
// LOGIN
// ═══════════════════════════════════════════════
async function doLogin(email, password) {
  // FastAPI OAuth2 usa form-urlencoded
  const body = new URLSearchParams();
  body.set('username', email);
  body.set('password', password);
  const res = await fetch(`${CONFIG.apiBase}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Credenciales inválidas');
  }
  const data = await res.json();
  setToken(data.access_token);
  setUser(data.user);
  return data.user;
}

function doLogout() {
  clearAuth();
  location.reload();
}

document.getElementById('loginForm')?.addEventListener('submit', async (e) => {
  e.preventDefault();
  const errEl = document.getElementById('loginError');
  errEl.textContent = '';
  const formData = new FormData(e.target);
  try {
    await doLogin(formData.get('email'), formData.get('password'));
    showPanel();
  } catch (err) {
    errEl.textContent = err.message;
  }
});

document.getElementById('forgotBtn')?.addEventListener('click', async () => {
  const email = document.querySelector('[name="email"]').value;
  if (!email) { alert('Escribe tu email primero'); return; }
  try {
    await api.post('/auth/password/request', { email });
    alert('Si el email existe, recibirás instrucciones.');
  } catch (err) {
    alert(err.message);
  }
});

document.getElementById('logoutBtn')?.addEventListener('click', doLogout);

// ═══════════════════════════════════════════════
// SIDEBAR NAV
// ═══════════════════════════════════════════════
function switchView(name) {
  document.querySelectorAll('.admin-view').forEach(v => v.hidden = true);
  document.querySelectorAll('.sidebar__link').forEach(l => l.classList.remove('active'));
  document.getElementById(`view-${name}`)?.removeAttribute('hidden');
  document.querySelector(`.sidebar__link[data-view="${name}"]`)?.classList.add('active');
  loadView(name);
}

document.querySelectorAll('.sidebar__link').forEach(btn => {
  btn.addEventListener('click', () => switchView(btn.dataset.view));
});

// ═══════════════════════════════════════════════
// VIEW LOADERS
// ═══════════════════════════════════════════════
async function loadView(name) {
  try {
    if (name === 'dashboard')     await loadDashboard();
    if (name === 'appointments')  await loadAppointments();
    if (name === 'calendar')      await loadAdminCalendar();
    if (name === 'gallery')       await loadAdminGallery();
    if (name === 'users')         await loadUsers();
    if (name === 'settings')      await loadSettings();
  } catch (err) {
    console.warn('Error cargando vista:', err.message);
  }
}

// ── Dashboard (req 99-101) ─────────────────────
async function loadDashboard() {
  try {
    const data = await api.get('/dashboard/summary', { auth: true });
    document.getElementById('kpiPending').textContent  = data.pending_count;
    document.getElementById('kpiToday').textContent    = data.today_appointments.length;
    document.getElementById('kpiRevenue').textContent  =
      `$${data.month_revenue_projected.toLocaleString('es-MX')}`;

    const list = document.getElementById('todayList');
    list.innerHTML = '';
    if (!data.today_appointments.length) {
      list.innerHTML = '<span class="wf-tag">Sin citas hoy</span>';
    } else {
      data.today_appointments.forEach(a => {
        const row = document.createElement('div');
        row.className = 'wireframe-block';
        row.style.padding = '8px 12px';
        row.setAttribute('data-label', `Cita ${a.ticket}`);
        row.innerHTML = `<span class="wf-tag">${a.ticket} · ${a.name} · ${a.style} · ${a.zone} · ${a.slot || 'día'}</span>`;
        list.appendChild(row);
      });
    }
  } catch (err) {
    console.warn('dashboard sin datos (wireframe):', err.message);
    document.getElementById('kpiPending').textContent = '0';
    document.getElementById('kpiToday').textContent   = '0';
    document.getElementById('kpiRevenue').textContent = '$0';
  }
}

// ── Appointments (req 106-118, 124, 125) ─────────
async function loadAppointments() {
  const tableEl = document.getElementById('appointmentsTable');
  const statusFilter = document.getElementById('statusFilter');
  const searchInput  = document.getElementById('searchInput');

  async function refresh() {
    const params = new URLSearchParams();
    if (statusFilter.value) params.set('status', statusFilter.value);
    if (searchInput.value)  params.set('search', searchInput.value);

    try {
      const data = await api.get('/appointments?' + params.toString(), { auth: true });
      renderTable(data);
    } catch (err) {
      tableEl.innerHTML = `<span class="wf-tag">Error: ${err.message}</span>`;
    }
  }

  function renderTable(items) {
    if (!items.length) {
      tableEl.innerHTML = '<span class="wf-tag">No hay citas con esos filtros</span>';
      return;
    }
    tableEl.innerHTML = '';
    items.forEach(a => {
      const row = document.createElement('div');
      row.className = 'wireframe-block';
      row.style.padding = '10px 14px';
      row.style.cursor  = 'pointer';
      row.setAttribute('data-label', `Cita ${a.ticket_number}`);
      row.innerHTML = `
        <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;">
          <span class="wf-tag">${a.ticket_number}</span>
          <span class="wf-tag">${a.client_name}</span>
          <span class="wf-tag">${a.style} · ${a.size} · ${a.body_zone}</span>
          <span class="wf-tag">${a.preferred_date || 'sin fecha'}</span>
          <span class="wf-tag">${a.status}</span>
          <span class="wf-tag">$${a.price_min}-${a.price_max}</span>
        </div>
      `;
      row.addEventListener('click', () => openAppointmentDetail(a.id));
      tableEl.appendChild(row);
    });
  }

  statusFilter?.addEventListener('change', refresh);
  searchInput?.addEventListener('input', debounce(refresh, 300));

  // req 125 — exportar Excel
  document.getElementById('exportBtn')?.addEventListener('click', async () => {
    try {
      const res = await fetch(`${CONFIG.apiBase}/appointments/export/xlsx`, {
        headers: { 'Authorization': `Bearer ${getToken()}` },
      });
      const blob = await res.blob();
      const url  = URL.createObjectURL(blob);
      const a    = document.createElement('a');
      a.href = url; a.download = 'citas.xlsx';
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      alert('Error al exportar: ' + err.message);
    }
  });

  await refresh();
}

function debounce(fn, ms = 300) {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
}

// ── Detalle de cita con acciones (req 108-118) ───
async function openAppointmentDetail(id) {
  const action = prompt(
    'Acciones:\n' +
    '1 = Aprobar\n' +
    '2 = Rechazar\n' +
    '3 = Reagendar\n' +
    '4 = Marcar anticipo pagado\n' +
    '5 = Marcar terminado\n' +
    '6 = Cancelar\n' +
    '7 = Abrir WhatsApp del cliente\n' +
    'Elige número:'
  );

  if (!action) return;

  try {
    const appt = await api.get(`/appointments/${id}`, { auth: true });

    switch (action) {
      case '1': {  // Aprobar
        const newPrice = prompt('Precio final (vacío = usar estimado):', appt.final_price || '');
        await api.patch(`/appointments/${id}`, {
          status: 'approved',
          final_price: newPrice ? parseFloat(newPrice) : null,
        }, { auth: true });
        alert('✅ Cita aprobada');
        break;
      }
      case '2': {  // Rechazar
        const reason = prompt('Motivo del rechazo:');
        if (!reason) return;
        await api.patch(`/appointments/${id}`, {
          status: 'rejected',
          reject_reason: reason,
        }, { auth: true });
        alert('Cita rechazada');
        break;
      }
      case '3': {  // Reagendar
        const newDate = prompt('Nueva fecha (YYYY-MM-DD):');
        const newSlot = prompt('Turno (morning/afternoon):');
        const msg = prompt('Mensaje al cliente:');
        if (!newDate) return;
        await api.post(`/appointments/${id}/reschedule`, {
          new_date: newDate,
          new_slot: newSlot || null,
          message:  msg,
        }, { auth: true });
        alert('Cita reagendada');
        break;
      }
      case '4': {  // Anticipo
        await api.patch(`/appointments/${id}`, {
          status: 'confirmed',
          deposit_paid: true,
        }, { auth: true });
        alert('Anticipo registrado');
        break;
      }
      case '5': {  // Terminado
        await api.patch(`/appointments/${id}`, { status: 'completed' }, { auth: true });
        alert('Marcado como terminado');
        break;
      }
      case '6': {  // Cancelar
        if (!confirm('¿Cancelar esta cita?')) return;
        await api.patch(`/appointments/${id}`, { status: 'cancelled' }, { auth: true });
        alert('Cita cancelada');
        break;
      }
      case '7': {  // WhatsApp (req 115)
        const phone = appt.client_phone.replace(/\D/g, '');
        window.open(`https://wa.me/${phone}?text=Hola%20${appt.client_name},%20sobre%20tu%20tatuaje...`, '_blank');
        return;
      }
      default: return;
    }

    loadAppointments();
  } catch (err) {
    alert('Error: ' + err.message);
  }
}

// ── Admin calendar (req 119-121) ─────────────────
async function loadAdminCalendar() {
  const grid = document.getElementById('adminCalendarGrid');
  const now = new Date();
  try {
    const data = await api.get(
      `/calendar/admin?month=${now.getMonth() + 1}&year=${now.getFullYear()}`,
      { auth: true }
    );
    grid.innerHTML = '';
    grid.style.display = 'grid';
    grid.style.gridTemplateColumns = 'repeat(7, 1fr)';
    grid.style.gap = '4px';
    grid.style.padding = '16px';

    data.days.forEach(d => {
      const cell = document.createElement('div');
      cell.className = 'wireframe-block';
      cell.style.padding = '8px';
      cell.style.minHeight = '80px';
      cell.style.fontSize = '11px';
      cell.setAttribute('data-label', d.date);
      cell.innerHTML = `
        <div><strong>${d.date.split('-')[2]}</strong></div>
        <div>${d.points_used}/${d.points_total}</div>
        <div>libre: ${d.points_free}</div>
        ${d.is_blocked ? '<div>🚫 bloqueado</div>' : ''}
        ${d.is_rest_day ? '<div>💤 descanso</div>' : ''}
      `;
      grid.appendChild(cell);
    });
  } catch (err) {
    grid.innerHTML = `<span class="wf-tag">Calendario admin — ${err.message}</span>`;
  }

  // Bloquear día (req 121)
  document.getElementById('blockDayBtn').onclick = async () => {
    const date = prompt('Fecha a bloquear (YYYY-MM-DD):');
    if (!date) return;
    const reason = prompt('Motivo:') || '';
    try {
      await api.post('/calendar/blocks', { blocked_date: date, reason }, { auth: true });
      alert('Día bloqueado');
      loadAdminCalendar();
    } catch (err) { alert(err.message); }
  };

  // Cita manual (req 122-123)
  document.getElementById('manualBookBtn').onclick = async () => {
    const name  = prompt('Nombre cliente:');
    const email = prompt('Email:');
    const phone = prompt('Teléfono:');
    const style = prompt('Estilo (blackwork/realismo/geometrico/tradicional/acuarela/fineline):');
    const size  = prompt('Tamaño (pequeño/mediano/grande/extra):');
    const zone  = prompt('Zona (brazo/espalda/...):');
    const date  = prompt('Fecha (YYYY-MM-DD):');
    if (!name || !email || !style || !size || !zone || !date) return;
    try {
      await api.post('/appointments/manual', {
        client_name: name, client_email: email, client_phone: phone,
        style, size, body_zone: zone, preferred_date: date,
        is_color: false, design_source: 'artist', reference_images: [],
      }, { auth: true });
      alert('Cita manual creada');
      loadAdminCalendar();
    } catch (err) { alert(err.message); }
  };
}

// ── Admin gallery (req 126-131) ──────────────────
async function loadAdminGallery() {
  const grid = document.getElementById('adminGalleryGrid');
  try {
    const data = await api.get('/gallery?limit=50');
    grid.innerHTML = '';
    data.items.forEach(item => {
      const cell = document.createElement('div');
      cell.className = 'wireframe-block';
      cell.style.padding = '8px'; cell.style.minHeight = '200px';
      cell.setAttribute('data-label', `img ${item.id}`);
      cell.innerHTML = `
        <div class="wf-tag">${item.style} · ${item.size}</div>
        <div class="wf-tag">${item.body_zone}</div>
        <div class="wf-tag">${item.is_featured ? '⭐ destacada' : ''}</div>
        <button data-id="${item.id}" class="btn btn--secondary wireframe-btn feat-btn" data-label="Marcar destacada">
          <span class="wf-tag">${item.is_featured ? 'Quitar ⭐' : 'Destacar'}</span>
        </button>
        <button data-id="${item.id}" class="btn btn--ghost wireframe-btn del-btn" data-label="Eliminar">
          <span class="wf-tag">🗑 eliminar</span>
        </button>
      `;
      grid.appendChild(cell);
    });

    grid.querySelectorAll('.feat-btn').forEach(b => b.addEventListener('click', async () => {
      const id = b.dataset.id;
      const item = data.items.find(i => i.id === +id);
      await api.put(`/gallery/${id}`, { is_featured: !item.is_featured }, { auth: true });
      loadAdminGallery();
    }));
    grid.querySelectorAll('.del-btn').forEach(b => b.addEventListener('click', async () => {
      if (!confirm('¿Eliminar imagen?')) return;
      await api.delete(`/gallery/${b.dataset.id}`, { auth: true });
      loadAdminGallery();
    }));
  } catch (err) {
    grid.innerHTML = `<span class="wf-tag">${err.message}</span>`;
  }

  // Upload (req 126-128)
  document.getElementById('uploadGalleryBtn').onclick = () => {
    const input = document.createElement('input');
    input.type = 'file'; input.accept = 'image/*'; input.multiple = true;
    input.onchange = async () => {
      const style = prompt('Estilo:') || 'blackwork';
      const size  = prompt('Tamaño:') || 'mediano';
      const zone  = prompt('Zona:')   || 'brazo';
      const fd = new FormData();
      fd.append('style', style); fd.append('size', size); fd.append('body_zone', zone);
      fd.append('is_featured', 'false');
      for (const f of input.files) fd.append('files', f);
      try {
        await api.upload('/gallery/upload', fd, { auth: true });
        alert('Subidas correctamente');
        loadAdminGallery();
      } catch (err) { alert(err.message); }
    };
    input.click();
  };
}

// ── Users (req 136-137) ────────────────────────
async function loadUsers() {
  const list = document.getElementById('usersList');
  try {
    const users = await api.get('/auth/users', { auth: true });
    list.innerHTML = '';
    users.forEach(u => {
      const row = document.createElement('div');
      row.className = 'wireframe-block';
      row.style.padding = '10px 14px';
      row.setAttribute('data-label', `Usuario ${u.email}`);
      row.innerHTML = `<span class="wf-tag">${u.full_name} · ${u.email} · ${u.role} · ${u.is_active ? 'activo' : 'inactivo'}</span>`;
      list.appendChild(row);
    });
  } catch (err) {
    list.innerHTML = `<span class="wf-tag">${err.message}</span>`;
  }

  document.getElementById('newUserBtn').onclick = async () => {
    const email = prompt('Email:');
    const full_name = prompt('Nombre completo:');
    const password  = prompt('Contraseña (min 8):');
    const role = prompt('Rol (admin/viewer):') || 'viewer';
    if (!email || !full_name || !password) return;
    try {
      await api.post('/auth/users', { email, full_name, password, role }, { auth: true });
      alert('Usuario creado');
      loadUsers();
    } catch (err) { alert(err.message); }
  };
}

// ── Settings (req 74, 134-140) ──────────────────
async function loadSettings() {
  const form = document.getElementById('settingsForm');
  try {
    const cfg = await api.get('/settings');
    form.elements.bio.value            = cfg.bio || '';
    form.elements.instagram_url.value  = cfg.instagram_url || '';
    form.elements.facebook_url.value   = cfg.facebook_url || '';
    form.elements.tiktok_url.value     = cfg.tiktok_url || '';
    form.elements.whatsapp_number.value = cfg.whatsapp_number || '';
    form.elements.daily_energy_points.value = cfg.daily_energy_points || 100;
    form.elements.require_deposit.checked = cfg.require_deposit;
    form.elements.deposit_percent.value = cfg.deposit_percent || 30;
    form.querySelectorAll('[data-size]').forEach(inp => {
      inp.value = cfg.size_prices?.[inp.dataset.size] || '';
    });
  } catch (err) {
    console.warn('settings load:', err.message);
  }

  form.onsubmit = async (e) => {
    e.preventDefault();
    const size_prices = {};
    form.querySelectorAll('[data-size]').forEach(inp => {
      if (inp.value) size_prices[inp.dataset.size] = parseFloat(inp.value);
    });
    const payload = {
      bio:              form.elements.bio.value,
      instagram_url:    form.elements.instagram_url.value,
      facebook_url:     form.elements.facebook_url.value,
      tiktok_url:       form.elements.tiktok_url.value,
      whatsapp_number:  form.elements.whatsapp_number.value,
      daily_energy_points: parseInt(form.elements.daily_energy_points.value) || 100,
      require_deposit:  form.elements.require_deposit.checked,
      deposit_percent:  parseFloat(form.elements.deposit_percent.value) || 30,
    };
    if (Object.keys(size_prices).length) payload.size_prices = size_prices;

    try {
      await api.put('/settings', payload, { auth: true });
      alert('Guardado');
    } catch (err) { alert(err.message); }
  };
}

// ═══════════════════════════════════════════════
// BOOTSTRAP
// ═══════════════════════════════════════════════
function showPanel() {
  document.getElementById('loginScreen').hidden = true;
  document.getElementById('adminLayout').hidden = false;
  const user = getUser();
  if (user) document.getElementById('currentUser').textContent = user.full_name || user.email;
  resetInactivityTimer();
  switchView('dashboard');
}

function bootstrap() {
  if (getToken()) {
    showPanel();
  } else {
    document.getElementById('loginScreen').hidden = false;
    document.getElementById('adminLayout').hidden = true;
  }
}

document.addEventListener('DOMContentLoaded', bootstrap);
