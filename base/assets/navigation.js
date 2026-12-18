'use strict';

(function () {
  const root = document.documentElement;
  const header = document.querySelector('body > header');
  let last = 0;
  let frame = 0;

  function update() {
    frame = 0;
    const range = Math.max(0, root.scrollHeight - window.innerHeight);
    const y = Math.max(0, Math.min(range, window.scrollY));
    const delta = y - last;
    // Игнорируем мелкие колебания и отскок при достижении края страницы.
    if (y < 12 || Math.abs(delta) >= 10) {
      const reading = y > 40 && delta > 0;
      header.classList.toggle('away', reading && !header.querySelector('.menu.open, details[open]'));
      last = y;
    }
    header.classList.toggle('raised', y > 8);
  }
  function queue() {
    if (!frame) frame = requestAnimationFrame(update);
  }
  function measure() {
    root.style.setProperty('--bar-height', header.offsetHeight + 'px');
    queue();
  }
  measure();
  root.classList.add('floating-nav');
  header.addEventListener('focusin', function () { header.classList.remove('away'); });
  window.addEventListener('scroll', queue, { passive: true });
  window.addEventListener('resize', measure);
  window.addEventListener('pageshow', queue);
  const observer = new ResizeObserver(measure);
  observer.observe(header);
}());
