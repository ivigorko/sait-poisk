'use strict';

(function () {
  const notice = document.getElementById('privacy-choice');
  if (!notice) return;
  const servicePage = Boolean(document.querySelector('meta[name=robots][content*="noindex"]'));
  const live = location.hostname === 'saitipoisk.ru' &&
    !document.documentElement.hasAttribute('data-preview') && !servicePage;
  const key = 'sait-poisk:analytics';
  const version = notice.dataset.version;
  const lifetime = 180 * 86400000;
  const counter = 115167060;
  let active = false;
  let timer;
  let opener;
  let memory;
  let temporary = false;
  let undecided = true;
  const visibleControls = new Set();

  function read() {
    if (temporary) return memory;
    try { return JSON.parse(localStorage.getItem(key)); } catch { return memory; }
  }

  function clearAnalytics() {
    let pairs = [];
    try { pairs = document.cookie.split(';'); } catch { /* Файлы cookie запрещены. */ }
    for (const pair of pairs) {
      const name = pair.split('=')[0].trim();
      if (!/^_ym_[a-z0-9_]+$/i.test(name)) continue;
      document.cookie = name + '=; Max-Age=0; Path=/';
      document.cookie = name + '=; Max-Age=0; Path=/; Domain=' + location.hostname;
    }
    try {
      for (const name of Object.keys(localStorage)) {
        if (name.startsWith('_ym')) localStorage.removeItem(name);
      }
    } catch { /* Хранилище недоступно. */ }
  }

  function apply(record) {
    clearTimeout(timer);
    const time = Date.now();
    const valid = record?.version === version && Number.isFinite(record.at) &&
      record.at <= time && time < record.at + lifetime && ['yes','no'].includes(record.choice);
    const allowed = valid && record.choice === 'yes';
    undecided = !valid;
    notice.hidden = Boolean(valid || servicePage || visibleControls.size);
    const status = document.querySelector('[data-analytics-status]');
    if (status) {
      status.textContent = allowed ? 'Вы разрешили аналитику.' :
        valid ? 'Вы отказались от аналитики.' : 'Аналитика отключена до вашего разрешения.';
    }
    if (valid) {
      timer = setTimeout(() => apply(read()), Math.min(record.at + lifetime - time, 2147483647));
    }
    if (!allowed) {
      if (active) {
        active = false;
        window.ym(counter, 'destruct');
        clearAnalytics();
        location.reload();
      } else {
        clearAnalytics();
      }
    } else if (live && !active) {
      active = true;
      startCounter();
    }
  }

  for (const button of document.querySelectorAll('[data-privacy-settings]')) {
    button.hidden = false;
    button.addEventListener('click', () => {
      opener = button;
      notice.hidden = false;
      notice.querySelector('button').focus({preventScroll: true});
    });
  }
  for (const button of notice.querySelectorAll('[data-choice]')) {
    button.addEventListener('click', () => {
      memory = {choice: button.dataset.choice, version, at: Date.now()};
      try { localStorage.setItem(key, JSON.stringify(memory)); }
      catch { temporary = true; }
      apply(memory);
      opener?.focus({preventScroll: true});
      opener = null;
    });
  }
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) apply(read());
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) apply(read());
  });
  apply(read());
  // Не перекрываем заявку. Когда выбор не сделан, аналитика остаётся выключенной.
  if (!servicePage && 'IntersectionObserver' in window) {
    const visibility = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) visibleControls.add(entry.target);
        else visibleControls.delete(entry.target);
      }
      if (undecided && !opener && !notice.contains(document.activeElement)) {
        notice.hidden = visibleControls.size > 0;
      }
    });
    document.querySelectorAll('form.brief, .legal-links').forEach(el => visibility.observe(el));
  }

  function startCounter() {
    window.ym = window.ym || function () {
      (window.ym.a = window.ym.a || []).push(arguments);
    };
    window.ym.l = Date.now();
    const tag = document.createElement('script');
    tag.async = true;
    // Загружаем только после отдельного разрешения на аналитику.
    tag.fetchPriority = 'low';
    tag.src = 'https://mc.yandex.ru/metrika/tag.js?id=' + counter;
    document.head.appendChild(tag);
    window.ym(counter, 'init', {
      ssr: true, clickmap: true, trackLinks: true, accurateTrackBounce: true,
      webvisor: false, referrer: document.referrer, url: location.href
    });

    function goal(name) {
      if (active) window.ym(counter, 'reachGoal', name);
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
  }
}());
