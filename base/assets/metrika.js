'use strict';

(function () {
  const notice = document.getElementById('privacy-choice');
  if (!notice) return;
  const servicePage = Boolean(document.querySelector('meta[name=robots][content*="noindex"]'));
  const live = location.hostname === 'saitipoisk.ru' &&
    !document.documentElement.hasAttribute('data-preview') && !servicePage;
  const key = 'sait-poisk:analytics';
  const lifetime = 180 * 86400000;
  const version = notice.dataset.version;
  const counter = 115167060;
  let active = false;
  let timer;
  let opener;
  let temporary;
  let pending = 0;

  function read() {
    try {
      const record = temporary || JSON.parse(localStorage.getItem(key));
      const now = Date.now();
      if (record?.version === version && Number.isFinite(record.at) &&
          record.at <= now && now < record.at + lifetime &&
          ['yes', 'no'].includes(record.choice)) return record;
    } catch { /* Хранилище недоступно. */ }
    return null;
  }

  // Если внизу нет места, ждём свободного участка страницы.
  function place() {
    pending = 0;
    if (notice.hidden || opener) return;
    const rect = notice.getBoundingClientRect();
    const width = document.documentElement.clientWidth;
    const gap = notice.dataset.side === 'left' ? rect.left : width - rect.right;
    const right = width - rect.width - gap;
    let leftFree = innerWidth > 760;
    let rightFree = true;
    const targets = document.querySelectorAll(
      'main a, main button, main input, main label, main summary, main p, main h1, main h2, ' +
      'main h3, main h4, main form, main table, main li, main strong, main time, main figcaption, ' +
      'main blockquote, main dl, main pre, main [role=button], main textarea, main select, ' +
      '.byline, .rate, .sum, .cue > span, footer'
    );
    for (const target of targets) {
      const box = target.getBoundingClientRect();
      if (!box.width || !box.height || box.top >= rect.bottom || box.bottom <= rect.top ||
          getComputedStyle(target).visibility === 'hidden') continue;
      if (box.right > right && box.left < width - gap) rightFree = false;
      if (box.left < gap + rect.width && box.right > gap) leftFree = false;
      if (!rightFree && !leftFree) break;
    }
    const side = rightFree ? 'right' : leftFree ? 'left' : 'busy';
    if (notice.dataset.side !== side) notice.dataset.side = side;
  }

  function schedule() {
    if (!pending && !opener && !notice.hidden) pending = requestAnimationFrame(place);
  }

  function closeSettings() {
    if (!opener) return;
    notice.hidden = true;
    document.body.append(notice);
    opener.focus({preventScroll: true});
    opener = null;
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
    const valid = Boolean(record);
    const allowed = valid && record.choice === 'yes';
    closeSettings();
    notice.hidden = valid || servicePage;
    place();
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
      const links = button.closest('.legal-links');
      if (links) links.before(notice);
      else button.after(notice);
      notice.hidden = false;
      notice.scrollIntoView({block: 'center', behavior: 'instant'});
      notice.querySelector('button').focus({preventScroll: true});
    });
  }
  notice.addEventListener('keydown', event => {
    if (event.key === 'Escape' && opener) apply(read());
  });
  for (const button of notice.querySelectorAll('[data-choice]')) {
    button.addEventListener('click', () => {
      const record = {choice: button.dataset.choice, version, at: Date.now()};
      try {
        localStorage.setItem(key, JSON.stringify(record));
        temporary = null;
      } catch { temporary = record; }
      apply(record);
    });
  }
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) apply(read());
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) apply(read());
  });
  window.addEventListener('scroll', schedule, {passive: true});
  window.addEventListener('resize', schedule);
  window.addEventListener('load', schedule);
  document.addEventListener('click', schedule);
  document.addEventListener('animationend', schedule);
  document.addEventListener('transitionend', schedule);
  // Вступительная анимация сдвигает ссылки без изменения высоты документа.
  document.fonts.ready.then(() => {
    schedule();
    for (const delay of [400, 800, 1200, 1800]) window.setTimeout(schedule, delay);
  });
  const observer = new ResizeObserver(schedule);
  observer.observe(document.body);
  observer.observe(notice);
  apply(read());

  function isDatedProjectCampaign(value) {
    const parts = /^sip_(?:form|simferopol)_(20\d{2})(\d{2})(\d{2})$/u.exec(value);
    if (!parts) return false;
    const [year, month, day] = parts.slice(1).map(Number);
    const date = new Date(Date.UTC(year, month - 1, day));
    return date.getUTCFullYear() === year && date.getUTCMonth() + 1 === month &&
      date.getUTCDate() === day;
  }

  function campaignURL(canonical) {
    const url = new URL(canonical.pathname, canonical.origin);
    const search = new URLSearchParams(location.search);
    for (const name of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term']) {
      const values = search.getAll(name);
      if (values.length !== 1) continue;
      const [value] = values;
      if (!/^[a-z0-9][a-z0-9_-]{0,63}$/iu.test(value)) continue;
      if (/\d{7}/u.test(value.replace(/[-_]/gu, '')) &&
          !(name === 'utm_campaign' && isDatedProjectCampaign(value))) continue;
      url.searchParams.set(name, value);
    }
    if (location.hash && document.getElementById(location.hash.slice(1))) {
      url.hash = location.hash;
    }
    return url.href;
  }

  function analyticsReferrer() {
    if (!document.referrer) return '';
    const url = new URL(document.referrer);
    return url.origin === location.origin ? url.origin + url.pathname : url.origin;
  }

  function startCounter() {
    const link = document.querySelector('link[rel="canonical"]');
    const page = link ? new URL(link.href) : new URL(location.origin);
    window.ym = window.ym || function () {
      (window.ym.a = window.ym.a || []).push(arguments);
    };
    window.ym.l = Date.now();
    const tag = document.createElement('script');
    tag.async = true;
    // Загружаем только после отдельного разрешения на аналитику.
    tag.fetchPriority = 'low';
    tag.referrerPolicy = 'no-referrer';
    tag.src = 'https://mc.yandex.ru/metrika/tag.js?id=' + counter;
    document.head.appendChild(tag);
    window.ym(counter, 'init', {
      ssr: true, clickmap: true, trackLinks: true, accurateTrackBounce: true,
      webvisor: false, referrer: analyticsReferrer(), url: campaignURL(page)
    });

    function goal(name) {
      if (active && page.origin === location.origin) {
        window.ym(counter, 'reachGoal', name, {page: page.pathname});
      }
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
