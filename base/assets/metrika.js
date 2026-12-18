'use strict';

(function () {
  if (location.hostname !== 'saitipoisk.ru' || document.documentElement.hasAttribute('data-preview')) return;

  const counter = 115167060;
  window.ym = window.ym || function () {
    (window.ym.a = window.ym.a || []).push(arguments);
  };
  window.ym.l = Date.now();
  const tag = document.createElement('script');
  tag.async = true;
  // Загружаем сразу. При слабом соединении первыми нужны стили, шрифты и первый экран.
  tag.fetchPriority = 'low';
  tag.src = 'https://mc.yandex.ru/metrika/tag.js?id=' + counter;
  document.head.appendChild(tag);
  window.ym(counter, 'init', {
    ssr: true, clickmap: true, trackLinks: true, accurateTrackBounce: true,
    webvisor: false, referrer: document.referrer, url: location.href
  });

  function goal(name) {
    window.ym(counter, 'reachGoal', name);
  }

  document.addEventListener('click', function (event) {
    const link = event.target.closest('a[href]');
    if (link && link.origin === location.origin && (link.hash === '#request' || link.hash === '#contact')) {
      goal('lead_click');
    }
  }, true);

  const form = document.querySelector('form.brief');
  if (form) {
    const contact = form.querySelector('input[name="contact"]');
    contact.addEventListener('input', function start() {
      if (!contact.value.trim()) return;
      contact.removeEventListener('input', start);
      goal('lead_start');
    });
    form.addEventListener('lead_success', function () {
      goal('lead_success');
    });
  }

  const price = document.querySelector('#terms .quote, .ledger');
  if (price && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(function (entries) {
      if (entries.some(function (entry) { return entry.intersectionRatio >= 0.5; })) {
        observer.disconnect();
        goal('terms_view');
      }
    }, { threshold: 0.5 });
    observer.observe(price);
  }
}());
