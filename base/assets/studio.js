'use strict';

(function () {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const mobile = window.matchMedia('(max-width: 1024px)');
  const menu = document.getElementById('menu');
  const menuButton = document.querySelector('.menu-button');
  const services = menu.querySelector('.service-menu');
  const choices = document.querySelector('.choices');
  const buttons = Array.from(choices?.querySelectorAll('button') || []);
  const panels = Array.from(document.querySelectorAll('[data-example]'));
  const initial = panels.find(function (panel) { return !panel.hidden; });
  const form = document.querySelector('.brief');
  const field = form?.querySelector('[name="contact"]');
  const consent = form?.querySelector('[name="consent"]');
  const submit = form?.querySelector('[type="submit"]');
  const feedback = form?.querySelector('output');
  const demo = !['http:', 'https:'].includes(location.protocol) ||
    ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname) ||
    document.documentElement.hasAttribute('data-preview');
  const headline = document.querySelector('.search-sample span');

  function setMenu(open) {
    if (services) services.open = false;
    menuButton.hidden = !mobile.matches;
    menuButton.setAttribute('aria-expanded', String(open));
    menu.hidden = mobile.matches && !open;
    menu.classList.toggle('open', open);
  }
  setMenu(false);

  function movingHighlight(nav) {
    if (!nav) return;
    const formats = nav.parentElement.classList.contains('formats');
    const links = Array.from(nav.querySelectorAll(formats ? 'a' : ':scope > a, .service-toggle'));
    const current = nav.querySelector(formats ? '[aria-current]' : ':scope > [aria-current], .is-current .service-toggle');
    let hovered;
    let focused;
    function place() {
      const item = hovered || focused || (!formats && services?.open && services.firstElementChild) || current;
      if (!item || (mobile.matches && !formats)) {
        nav.classList.remove('lit');
        return;
      }
      nav.style.setProperty('--pos-x', item.offsetLeft + 'px');
      nav.style.setProperty('--pos-y', item.offsetTop + 'px');
      nav.style.setProperty('--item-w', item.offsetWidth + 'px');
      nav.style.setProperty('--item-h', item.offsetHeight + 'px');
      nav.classList.add('lit');
    }
    for (const link of links) {
      link.addEventListener('pointerenter', function (event) {
        if (event.pointerType === 'touch') return;
        hovered = link;
        place();
      });
      link.addEventListener('focus', function () {
        if (link.matches(':focus-visible')) { focused = link; place(); }
      });
      link.addEventListener('blur', function () { focused = null; place(); });
    }
    nav.addEventListener('pointerleave', function () { hovered = null; place(); });
    if (!formats) services?.addEventListener('toggle', place);
    window.addEventListener('resize', place);
    document.fonts.ready.then(place);
    place();
  }
  movingHighlight(menu);
  movingHighlight(document.querySelector('.formats .wrap'));
  mobile.addEventListener('change', function () { setMenu(false); });
  menuButton.addEventListener('click', function () {
    setMenu(menuButton.getAttribute('aria-expanded') !== 'true');
    if (!menu.hidden) menu.querySelector('.service-toggle, a').focus({ preventScroll: true });
  });
  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') return;
    if (services?.open) {
      services.open = false;
      services.firstElementChild.focus();
    } else if (menu.classList.contains('open')) {
      setMenu(false);
      menuButton.focus();
    }
  });
  document.addEventListener('click', function (event) {
    if (services?.contains(event.target) && !event.target.closest('a')) return;
    if (services?.open) services.open = false;
    if (menu.classList.contains('open') && !menuButton.contains(event.target)) setMenu(false);
  });
  document.addEventListener('focusin', function (event) {
    if (services?.open && !services.contains(event.target)) services.open = false;
    if (menu.classList.contains('open') && !menuButton.contains(event.target) &&
        !menu.contains(event.target)) setMenu(false);
  });

  function selectExample(key) {
    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(button.dataset.select === key));
    }
    for (const panel of panels) panel.hidden = panel.dataset.example !== key;
  }
  if (choices) choices.hidden = false;
  for (const button of buttons) {
    button.addEventListener('click', function () { selectExample(button.dataset.select); });
  }
  document.querySelector('.search-sample')?.addEventListener('click', function () {
    selectExample(initial.dataset.example);
  });

  if (!reduced.matches && !location.hash && headline?.animate) {
    const text = headline.textContent;
    const length = text.length;
    const typing = headline.animate(
      [{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0)' }],
      { duration: Math.min(1150, length * 42), delay: 300, easing: 'steps(' + length + ')', fill: 'backwards' }
    );
    reduced.addEventListener('change', function () { if (reduced.matches) typing.cancel(); });
  }
  if (!form || !consent) return;

  function isContact(value) {
    const email = /^[\p{L}\p{N}!#$%&'*+/=?^_{|}~.-]+@(?:[\p{L}\p{N}](?:[\p{L}\p{N}-]*[\p{L}\p{N}])?\.)+[\p{L}][\p{L}\p{N}-]*[\p{L}\p{N}]$/u;
    const telegram = /^@[A-Za-z][A-Za-z0-9_]{2,31}$/u;
    const phone = /^\+?[\d\p{Zs}().\p{Pd}]+$/u;
    const digits = value.replace(/\D/gu, '').length;
    if (telegram.test(value) || (phone.test(value) && digits >= 7 && digits <= 15)) return true;
    if (!email.test(value)) return false;
    const [local] = value.split('@', 1);
    return local.length <= 64 && !local.startsWith('.') && !local.endsWith('.') && !local.includes('..');
  }

  const previewNote = 'Предпросмотр. Контакт останется в браузере.';
  const label = submit.textContent;
  function show(message, state) {
    feedback.textContent = message;
    feedback.dataset.state = state;
    field.setAttribute('aria-invalid', String(state === 'invalid'));
  }
  function invalid() {
    show('Введите телефон, электронную почту или имя в Telegram с символом @.', 'invalid');
  }
  if (demo) {
    show(previewNote, 'demo');
    submit.textContent = 'Проверить форму';
  }
  submit.disabled = false;
  consent.checked = false;
  consent.addEventListener('change', function () {
    consent.removeAttribute('aria-invalid');
    if (feedback.dataset.state === 'consent') show(demo ? previewNote : '', '');
  });
  field.addEventListener('input', function () {
    if (feedback.dataset.state !== 'invalid' || isContact(field.value.trim()) || !field.value) {
      show(demo ? previewNote : '', '');
    }
  });
  field.addEventListener('blur', function () {
    const value = field.value.trim();
    if (value && !isContact(value)) invalid();
  });
  const section = document.getElementById('request');
  const prompt = section.querySelector('.two');
  const receipt = section.querySelector('.lead-confirmation');
  const title = document.getElementById('receipt-title');
  const route = location.pathname.replace(/\/index\.html$/, '/');
  const landingKey = form.dataset.leadKey;
  const formKey = landingKey || 'legacy:' + (form.dataset.offer || '');
  const storageKey = 'sait-poisk:lead:v2:' + route;
  const formScope = storageKey + ':' + formKey;
  const lifetime = 6 * 60 * 60 * 1000;
  let busy = false;
  let remembered = [];

  // Один формат работы и один контакт. Не сохраняем введённый текст в браузере.
  function normalizeContact(value) {
    if (!/^\+?[\d\p{Zs}().\p{Pd}]+$/u.test(value)) return value;
    const digits = value.replace(/\D/g, '');
    if (!value.startsWith('+') && /^[78]\d{10}$/.test(digits)) return '+7' + digits.slice(1);
    return (value.startsWith('+') ? '+' : '') + digits;
  }

  async function fingerprint(value) {
    const data = new TextEncoder().encode(formScope + ':' + value.toLowerCase());
    const bytes = await crypto.subtle.digest('SHA-256', data);
    return Array.from(new Uint8Array(bytes), function (b) { return b.toString(16).padStart(2, '0'); }).join('');
  }

  function recent() {
    try {
      const records = JSON.parse(localStorage.getItem(storageKey) || '[]');
      if (Array.isArray(records)) {
        remembered = records.filter(function (entry) {
          return entry && typeof entry.formKey === 'string' && typeof entry.key === 'string' &&
            Number.isFinite(entry.until) && entry.until > Date.now();
        });
        if (remembered.length !== records.length) localStorage.setItem(storageKey, JSON.stringify(remembered));
      }
    } catch { /* При запрете хранения остаются память вкладки и защита почтового сервиса. */ }
    return remembered.filter(function (entry) { return entry.until > Date.now(); });
  }

  function confirmLead(fresh, until) {
    try {
      sessionStorage.setItem(storageKey, JSON.stringify({formKey, until}));
    } catch { /* Необязательно. */ }
    form.reset();
    prompt.inert = true;
    section.setAttribute('aria-labelledby', 'receipt-title');
    receipt.hidden = false;
    section.classList.toggle('just-sent', fresh);
    section.classList.add('received');
    submit.disabled = true;
    if (busy) title.focus({preventScroll: true});
  }

  receipt.querySelector('button').addEventListener('click', function () {
    try { sessionStorage.removeItem(storageKey); } catch { /* Необязательно. */ }
    section.classList.remove('just-sent', 'received');
    section.setAttribute('aria-labelledby', 'request-title');
    prompt.inert = false;
    receipt.hidden = true;
    submit.disabled = false;
    show('', '');
    field.focus();
  });

  if (!demo) {
    recent();
    try {
      const saved = JSON.parse(sessionStorage.getItem(storageKey));
      if (saved?.formKey === formKey && Number.isFinite(saved.until) && saved.until > Date.now()) {
        confirmLead(false, saved.until);
      } else {
        sessionStorage.removeItem(storageKey);
      }
    } catch { /* Вкладка без хранилища. */ }
  }

  async function deliver(contact, key) {
    const previous = recent().find(function (entry) {
      return entry.formKey === formKey && entry.key === key;
    });
    if (previous) {
      confirmLead(false, previous.until);
      return;
    }
    const controller = new AbortController();
    const timeout = setTimeout(function () { controller.abort(); }, 32000);
    let delivery;
    try {
      const identity = landingKey ? { landingKey } : { offer: form.dataset.offer };
      const response = await fetch(form.action, {
        method: 'POST',
        credentials: 'omit',
        referrerPolicy: 'strict-origin',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({
          ...identity, page: route, contact,
          consent: consent.checked, consentVersion: consent.value
        }),
        redirect: 'error',
        signal: controller.signal
      });
      if (response.status === 400) {
        invalid();
        field.focus();
        return;
      }
      if (response.status === 503) {
        show('Сейчас форма недоступна. Попробуйте позже.', 'error');
        return;
      }
      if (response.status === 409) {
        show('Форма обновилась. Скопируйте контакт и обновите страницу.', 'error');
        return;
      }
      if (response.status !== 200) throw new Error('Нет подтверждения');
      delivery = await response.json();
      if (delivery?.ok !== true) throw new Error('Нет подтверждения');
    } finally {
      clearTimeout(timeout);
    }
    const until = Date.now() + lifetime;
    remembered = recent();
    if (key) {
      remembered.push({formKey, key, until});
      try { localStorage.setItem(storageKey, JSON.stringify(remembered)); } catch { /* Только память. */ }
    }
    confirmLead(delivery.duplicate !== true, until);
    if (delivery.duplicate !== true) {
      form.dispatchEvent(new CustomEvent('lead_success', {bubbles: true}));
    }
  }

  form.addEventListener('submit', async function (event) {
    event.preventDefault();
    if (busy || submit.disabled || !receipt.hidden) return;
    const value = field.value.normalize('NFC').trim();
    if (!isContact(value)) {
      invalid();
      field.focus();
      return;
    }
    if (!consent.checked) {
      show('Для ответа на заявку нужно ваше согласие на обработку данных.', 'consent');
      consent.setAttribute('aria-invalid', 'true');
      consent.focus();
      return;
    }
    if (demo) {
      show('Формат контакта верный. В предпросмотре заявка не отправляется.', 'demo');
      return;
    }
    busy = true;
    consent.disabled = true;
    submit.disabled = true;
    field.readOnly = true;
    form.setAttribute('aria-busy', 'true');
    submit.textContent = 'Отправляем…';
    show('', 'pending');
    try {
      const contact = normalizeContact(value);
      const key = await fingerprint(contact).catch(function () { return null; });
      const send = function () { return deliver(contact, key); };
      if (key && navigator.locks) {
        await navigator.locks.request(formScope + ':' + key, send);
      } else {
        await send();
      }
    } catch {
      show('Не получили подтверждение отправки. Попробуйте ещё раз позже.', 'error');
    } finally {
      busy = false;
      consent.disabled = false;
      submit.disabled = !receipt.hidden;
      field.readOnly = false;
      submit.textContent = label;
      form.removeAttribute('aria-busy');
    }
  });
}());
