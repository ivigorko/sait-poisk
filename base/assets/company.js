'use strict';

(function () {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const picker = document.querySelector('.pick');
  if (picker) {
    const buttons = Array.from(picker.querySelectorAll('button'));
    const rows = document.querySelectorAll('#compare tr');
    function choose(selected, animate) {
      const column = buttons.indexOf(selected) + 1;
      for (const row of rows) {
        for (const cell of row.cells) {
          cell.toggleAttribute('data-selected', cell.cellIndex === column);
        }
      }
      for (const button of buttons) {
        const panel = document.getElementById(button.getAttribute('aria-controls'));
        const active = selected === button;
        button.setAttribute('aria-pressed', String(active));
        panel.hidden = !active;
        if (active && animate && !reduced.matches && panel.animate) {
          panel.animate([{ opacity: .35, transform: 'translateY(12px)' },
            { opacity: 1, transform: 'none' }], { duration: 360, easing: 'ease-out' });
        }
      }
    }
    function fromHash() {
      const match = buttons.find(function (b) { return b.getAttribute('aria-controls') === location.hash.slice(1); });
      if (match) choose(match, false);
    }
    for (const button of buttons) {
      button.addEventListener('click', function () {
        if (button.getAttribute('aria-pressed') === 'true') return;
        choose(button, true);
        if (location.protocol !== 'file:') history.replaceState(null, '', '#' + button.getAttribute('aria-controls'));
      });
    }
    choose(buttons[0], false);
    fromHash();
    window.addEventListener('hashchange', fromHash);
    picker.hidden = false;
  }

  const contact = document.querySelector('#contact');
  if (contact) {
    const cta = document.querySelector('.header-cta');
    cta.addEventListener('click', function (e) {
      e.preventDefault();
      const target = document.querySelector('#request.received') ? document.getElementById('receipt-title') : contact;
      target.focus({preventScroll: true});
      target.scrollIntoView({block: 'center', behavior: reduced.matches ? 'instant' : 'smooth'});
    });
  }
  if (reduced.matches || !window.IntersectionObserver || !Element.prototype.animate) return;
  const observer = new IntersectionObserver(function (entries) {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      observer.unobserve(entry.target);
      entry.target.animate([{opacity: .3, transform: 'translateY(18px)'}, {opacity: 1, transform: 'none'}],
        {duration: 550, easing: 'cubic-bezier(.22,.74,.28,1)'});
    }
  });
  document.querySelectorAll('.sequence > div, .proof, .next-step, #compare table').forEach(function (item) {
    observer.observe(item);
  });
}());
