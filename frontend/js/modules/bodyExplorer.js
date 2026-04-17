/**
 * js/modules/bodyExplorer.js  — req 11-25
 * SVG interactivo de cuerpo humano (frontal + trasera)
 * Cada zona es clickeable y filtra la galería.
 */

// SVG simplificado pero nítido (viewBox escalable — req 22)
const SVG_FRONT = `
<svg viewBox="0 0 200 400" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid meet">
  <!-- Cabeza -->
  <ellipse class="body-zone-path" data-zone="cabeza" cx="100" cy="30" rx="22" ry="26"/>
  <!-- Cara (subsección) -->
  <ellipse class="body-zone-path" data-zone="cara" cx="100" cy="35" rx="14" ry="16" opacity="0.01"/>
  <!-- Cuello -->
  <rect class="body-zone-path" data-zone="cuello" x="92" y="54" width="16" height="14"/>
  <!-- Hombros -->
  <path class="body-zone-path" data-zone="hombro" d="M 70,70 Q 85,62 100,68 L 100,85 L 72,82 Z"/>
  <path class="body-zone-path" data-zone="hombro" d="M 130,70 Q 115,62 100,68 L 100,85 L 128,82 Z"/>
  <!-- Pecho -->
  <path class="body-zone-path" data-zone="pecho" d="M 72,82 L 128,82 L 128,120 L 72,120 Z"/>
  <!-- Abdomen -->
  <path class="body-zone-path" data-zone="abdomen" d="M 74,120 L 126,120 L 124,160 L 76,160 Z"/>
  <!-- Costillas (overlay lateral derecho) -->
  <path class="body-zone-path" data-zone="costillas" d="M 72,100 L 82,100 L 82,145 L 72,145 Z"/>
  <path class="body-zone-path" data-zone="costillas" d="M 118,100 L 128,100 L 128,145 L 118,145 Z"/>
  <!-- Brazo izquierdo -->
  <path class="body-zone-path" data-zone="brazo" d="M 56,82 L 72,82 L 70,130 L 54,130 Z"/>
  <!-- Brazo derecho -->
  <path class="body-zone-path" data-zone="brazo" d="M 128,82 L 144,82 L 146,130 L 130,130 Z"/>
  <!-- Antebrazo izq -->
  <path class="body-zone-path" data-zone="antebrazo" d="M 54,130 L 70,130 L 66,180 L 50,180 Z"/>
  <!-- Antebrazo der -->
  <path class="body-zone-path" data-zone="antebrazo" d="M 130,130 L 146,130 L 150,180 L 134,180 Z"/>
  <!-- Mano izq -->
  <ellipse class="body-zone-path" data-zone="mano" cx="57" cy="195" rx="10" ry="13"/>
  <!-- Mano der -->
  <ellipse class="body-zone-path" data-zone="mano" cx="143" cy="195" rx="10" ry="13"/>
  <!-- Muslo izq -->
  <path class="body-zone-path" data-zone="muslo" d="M 76,160 L 100,160 L 98,240 L 76,240 Z"/>
  <!-- Muslo der -->
  <path class="body-zone-path" data-zone="muslo" d="M 100,160 L 124,160 L 124,240 L 102,240 Z"/>
  <!-- Pierna (rodilla a tobillo izq) -->
  <path class="body-zone-path" data-zone="pierna" d="M 76,240 L 98,240 L 94,300 L 78,300 Z"/>
  <path class="body-zone-path" data-zone="pierna" d="M 102,240 L 124,240 L 122,300 L 106,300 Z"/>
  <!-- Pantorrilla -->
  <path class="body-zone-path" data-zone="pantorrilla" d="M 78,300 L 94,300 L 90,350 L 80,350 Z"/>
  <path class="body-zone-path" data-zone="pantorrilla" d="M 106,300 L 122,300 L 120,350 L 108,350 Z"/>
  <!-- Pies -->
  <ellipse class="body-zone-path" data-zone="pie" cx="85" cy="365" rx="10" ry="8"/>
  <ellipse class="body-zone-path" data-zone="pie" cx="114" cy="365" rx="10" ry="8"/>
</svg>
`;

const SVG_BACK = `
<svg viewBox="0 0 200 400" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid meet">
  <!-- Cabeza (nuca) -->
  <ellipse class="body-zone-path" data-zone="cabeza" cx="100" cy="30" rx="22" ry="26"/>
  <!-- Cuello -->
  <rect class="body-zone-path" data-zone="cuello" x="92" y="54" width="16" height="14"/>
  <!-- Hombros -->
  <path class="body-zone-path" data-zone="hombro" d="M 70,70 Q 85,62 100,68 L 100,85 L 72,82 Z"/>
  <path class="body-zone-path" data-zone="hombro" d="M 130,70 Q 115,62 100,68 L 100,85 L 128,82 Z"/>
  <!-- Espalda superior -->
  <path class="body-zone-path" data-zone="espalda" d="M 72,82 L 128,82 L 128,160 L 72,160 Z"/>
  <!-- Zona lumbar (también parte de espalda) -->
  <path class="body-zone-path" data-zone="espalda" d="M 76,160 L 124,160 L 122,180 L 78,180 Z"/>
  <!-- Brazos (vistos por detrás) -->
  <path class="body-zone-path" data-zone="brazo" d="M 56,82 L 72,82 L 70,130 L 54,130 Z"/>
  <path class="body-zone-path" data-zone="brazo" d="M 128,82 L 144,82 L 146,130 L 130,130 Z"/>
  <path class="body-zone-path" data-zone="antebrazo" d="M 54,130 L 70,130 L 66,180 L 50,180 Z"/>
  <path class="body-zone-path" data-zone="antebrazo" d="M 130,130 L 146,130 L 150,180 L 134,180 Z"/>
  <ellipse class="body-zone-path" data-zone="mano" cx="57" cy="195" rx="10" ry="13"/>
  <ellipse class="body-zone-path" data-zone="mano" cx="143" cy="195" rx="10" ry="13"/>
  <!-- Piernas por detrás (muslo + pantorrilla) -->
  <path class="body-zone-path" data-zone="muslo" d="M 78,180 L 100,180 L 98,240 L 78,240 Z"/>
  <path class="body-zone-path" data-zone="muslo" d="M 100,180 L 122,180 L 122,240 L 102,240 Z"/>
  <path class="body-zone-path" data-zone="pantorrilla" d="M 78,240 L 98,240 L 94,335 L 82,335 Z"/>
  <path class="body-zone-path" data-zone="pantorrilla" d="M 102,240 L 122,240 L 118,335 L 106,335 Z"/>
  <!-- Pies (talón) -->
  <ellipse class="body-zone-path" data-zone="pie" cx="88" cy="360" rx="8" ry="10"/>
  <ellipse class="body-zone-path" data-zone="pie" cx="112" cy="360" rx="8" ry="10"/>
</svg>
`;

export function initBodyExplorer({ onZoneClick, disabledZones = [] } = {}) {
  const container = document.getElementById('bodySvgContainer');
  const toggles   = document.querySelectorAll('.view-toggle');
  if (!container) return;

  let currentView = 'front';

  function render() {
    container.innerHTML = currentView === 'front' ? SVG_FRONT : SVG_BACK;
    const paths = container.querySelectorAll('.body-zone-path');

    paths.forEach(p => {
      const zone = p.dataset.zone;

      // req 23-24 — zonas deshabilitadas
      if (disabledZones.includes(zone)) {
        p.classList.add('disabled');
        return;
      }

      // req 14 — clic → filtra galería + abre cotizador
      p.addEventListener('click', () => {
        paths.forEach(x => x.classList.remove('active'));
        p.classList.add('active');
        onZoneClick?.(zone);
      });

      // Accesibilidad
      p.setAttribute('tabindex', '0');
      p.setAttribute('role', 'button');
      p.setAttribute('aria-label', `Seleccionar zona ${zone}`);
      p.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); p.click(); }
      });
    });
  }

  // req 13 — toggle frente/espalda
  toggles.forEach(t => {
    t.addEventListener('click', () => {
      toggles.forEach(x => x.classList.remove('view-toggle--active'));
      t.classList.add('view-toggle--active');
      currentView = t.dataset.view;
      render();
    });
  });

  render();
}
