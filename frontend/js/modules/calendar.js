/**
 * js/modules/calendar.js  — req 76-95
 */
import { api } from './api.js';

const DAY_NAMES = ['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'];
const MONTHS = ['Enero','Febrero','Marzo','Abril','Mayo','Junio',
                'Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'];

export function createCalendar({ onConfirm } = {}) {
  const section   = document.getElementById('calendario');
  const gridEl    = document.getElementById('calendarGrid');
  const monthLbl  = document.getElementById('calMonthLabel');
  const prevBtn   = document.getElementById('calPrev');
  const nextBtn   = document.getElementById('calNext');
  const slotPicker = document.getElementById('slotPicker');
  const fulldayNotice = document.getElementById('fulldayNotice');
  const submitBtn = document.getElementById('submitQuoteBtn');

  const today   = new Date();
  let cursor    = new Date(today.getFullYear(), today.getMonth(), 1);
  let tattooPoints = 40;
  let quoteData = null;
  let selected  = { date: null, slot: null };
  let daysData  = [];

  function open(data, points) {
    quoteData    = data;
    tattooPoints = points || 40;
    section.hidden = false;
    section.scrollIntoView({ behavior: 'smooth' });
    render();
  }

  async function render() {
    const month = cursor.getMonth() + 1;
    const year  = cursor.getFullYear();
    monthLbl.textContent = `${MONTHS[month - 1]} ${year}`;

    try {
      const res = await api.get(`/calendar?month=${month}&year=${year}&tattoo_points=${tattooPoints}`);
      daysData = res.days;
    } catch (err) {
      // Fallback wireframe
      daysData = generateFallbackMonth(year, month);
    }
    renderGrid(year, month);
  }

  function generateFallbackMonth(year, month) {
    const lastDay = new Date(year, month, 0).getDate();
    const today0  = new Date(); today0.setHours(0,0,0,0);
    const days = [];
    for (let d = 1; d <= lastDay; d++) {
      const dt = new Date(year, month - 1, d);
      let color = 'green', status = 'available', selectable = true;
      if (dt < today0) { color = 'gray'; status = 'past'; selectable = false; }
      else if (dt.getDay() === 0) { color = 'gray'; status = 'rest'; selectable = false; }
      else if (d % 7 === 0) { color = 'yellow'; status = 'tight'; }
      else if (d % 11 === 0) { color = 'red'; status = 'full'; selectable = false; }
      days.push({
        date: `${year}-${String(month).padStart(2,'0')}-${String(d).padStart(2,'0')}`,
        color, status, selectable,
        slots_available: tattooPoints >= 100 ? [] : ['morning','afternoon'],
      });
    }
    return days;
  }

  function renderGrid(year, month) {
    gridEl.innerHTML = '';
    DAY_NAMES.forEach(n => {
      const h = document.createElement('div');
      h.className = 'calendar__day-header';
      h.textContent = n;
      gridEl.appendChild(h);
    });

    // Primer día — alinear lunes = 0
    const firstDow = new Date(year, month - 1, 1).getDay();
    const offset   = (firstDow + 6) % 7;
    for (let i = 0; i < offset; i++) {
      const e = document.createElement('div');
      e.className = 'calendar__day calendar__day--empty';
      gridEl.appendChild(e);
    }

    daysData.forEach(d => {
      const cell = document.createElement('button');
      cell.type = 'button';
      cell.className = `calendar__day calendar__day--${d.color}`;
      if (d.selectable) cell.classList.add('calendar__day--selectable');
      if (d.status === 'past') cell.classList.add('calendar__day--past');
      cell.textContent = Number(d.date.split('-')[2]);
      cell.disabled = !d.selectable;
      cell.setAttribute('data-label', `${d.date} · ${d.status}`);

      if (d.selectable) {
        cell.addEventListener('click', () => onDayClick(d, cell));
      }
      gridEl.appendChild(cell);
    });
  }

  function onDayClick(day, cell) {
    gridEl.querySelectorAll('.calendar__day--selected')
      .forEach(c => c.classList.remove('calendar__day--selected'));
    cell.classList.add('calendar__day--selected');
    selected.date = day.date;

    // req 86-87 — turnos
    if (day.slots_available.length === 0) {
      selected.slot = 'fullday';
      slotPicker.hidden = false;
      fulldayNotice.hidden = false;
      slotPicker.querySelectorAll('.slot-buttons').forEach(el => el.style.display = 'none');
    } else {
      selected.slot = null;
      slotPicker.hidden = false;
      fulldayNotice.hidden = true;
      slotPicker.querySelectorAll('.slot-buttons').forEach(el => el.style.display = 'flex');
      slotPicker.querySelectorAll('[data-slot]').forEach(btn => {
        btn.disabled = !day.slots_available.includes(btn.dataset.slot);
      });
    }
  }

  // Selección de turno
  slotPicker?.querySelectorAll('[data-slot]').forEach(btn => {
    btn.addEventListener('click', () => {
      slotPicker.querySelectorAll('[data-slot]').forEach(b => b.classList.remove('btn--primary'));
      btn.classList.add('btn--primary');
      selected.slot = btn.dataset.slot;
    });
  });

  prevBtn?.addEventListener('click', () => {
    cursor = new Date(cursor.getFullYear(), cursor.getMonth() - 1, 1);
    render();
  });
  nextBtn?.addEventListener('click', () => {
    cursor = new Date(cursor.getFullYear(), cursor.getMonth() + 1, 1);
    render();
  });

  // Enviar final (req 88)
  submitBtn?.addEventListener('click', async () => {
    if (!selected.date) {
      alert('Elige una fecha del calendario');
      return;
    }
    if (!selected.slot) {
      alert('Elige un turno');
      return;
    }

    submitBtn.disabled = true;
    submitBtn.classList.add('is-loading');

    const payload = {
      ...quoteData,
      preferred_date: selected.date,
      time_slot:      selected.slot === 'fullday' ? null : selected.slot,
      reference_images: [], // El frontend ya subió, el backend las recibe aquí si procede
    };

    try {
      const res = await api.post('/appointments', payload);
      onConfirm?.(res);
    } catch (err) {
      alert('Error al enviar: ' + err.message);
    } finally {
      submitBtn.disabled = false;
      submitBtn.classList.remove('is-loading');
    }
  });

  return { open, close: () => { section.hidden = true; }, setPoints: (p) => { tattooPoints = p; render(); } };
}
