/**
 * js/modules/carousel.js  — req 1
 */
export function initCarousel() {
  const container = document.getElementById('heroCarousel');
  if (!container) return;

  const track  = container.querySelector('.carousel__track');
  const slides = container.querySelectorAll('.carousel__slide');
  const prev   = container.querySelector('.carousel__btn--prev');
  const next   = container.querySelector('.carousel__btn--next');
  const dotsEl = container.querySelector('#carouselDots');

  let current = 0;
  let auto;

  // Construir dots
  slides.forEach((_, i) => {
    const dot = document.createElement('span');
    dot.className = 'carousel__dot' + (i === 0 ? ' active' : '');
    dot.addEventListener('click', () => go(i));
    dotsEl?.appendChild(dot);
  });

  function go(i) {
    current = (i + slides.length) % slides.length;
    if (track) track.style.transform = `translateX(-${current * 100}%)`;
    dotsEl?.querySelectorAll('.carousel__dot').forEach((d, idx) =>
      d.classList.toggle('active', idx === current));
  }

  prev?.addEventListener('click', () => go(current - 1));
  next?.addEventListener('click', () => go(current + 1));

  // Auto-play
  function start() { auto = setInterval(() => go(current + 1), 5000); }
  function stop()  { clearInterval(auto); }
  container.addEventListener('mouseenter', stop);
  container.addEventListener('mouseleave', start);
  start();
}
