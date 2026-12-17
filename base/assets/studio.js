'use strict';

(function () {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const mobile = window.matchMedia('(max-width: 760px)');
  const menu = document.getElementById('menu');
  const menuButton = document.querySelector('.menu-button');
  const choices = document.querySelector('.choices');
  const buttons = Array.from(choices.querySelectorAll('button'));
  const panels = Array.from(document.querySelectorAll('[data-example]'));
  const initial = panels.find(function (panel) { return !panel.hidden; });
  const form = document.querySelector('.brief');
  const field = form.querySelector('input');
  const submit = form.querySelector('[type="submit"]');
  const feedback = form.querySelector('output');
  const demo = !['http:', 'https:'].includes(location.protocol) ||
    ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname) ||
    document.documentElement.hasAttribute('data-preview');
  const headline = document.querySelector('.search-sample span');

  function setMenu(open) {
    menuButton.hidden = !mobile.matches;
    menuButton.setAttribute('aria-expanded', String(open));
    menu.hidden = mobile.matches && !open;
    menu.classList.toggle('open', open);
  }
  setMenu(false);

  function movingHighlight(nav) {
    const links = Array.from(nav.querySelectorAll('a'));
    const formats = nav.parentElement.classList.contains('formats');
    const current = nav.querySelector('[aria-current]');
    let hovered;
    let focused;
    function place() {
      const item = hovered || focused || current;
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
    window.addEventListener('resize', place);
    document.fonts.ready.then(place);
    place();
  }
  movingHighlight(menu);
  movingHighlight(document.querySelector('.formats .wrap'));
  mobile.addEventListener('change', function () { setMenu(false); });
  menuButton.addEventListener('click', function () {
    setMenu(menuButton.getAttribute('aria-expanded') !== 'true');
    if (!menu.hidden) menu.querySelector('a').focus({ preventScroll: true });
  });
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && menu.classList.contains('open')) {
      setMenu(false);
      menuButton.focus();
    }
  });
  document.addEventListener('click', function (event) {
    if (menu.classList.contains('open') && !menuButton.contains(event.target)) setMenu(false);
  });
  document.addEventListener('focusin', function (event) {
    if (menu.classList.contains('open') && !menuButton.contains(event.target) &&
        !menu.contains(event.target)) setMenu(false);
  });

  function selectExample(key) {
    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(button.dataset.select === key));
    }
    for (const panel of panels) panel.hidden = panel.dataset.example !== key;
  }
  choices.hidden = false;
  for (const button of buttons) {
    button.addEventListener('click', function () { selectExample(button.dataset.select); });
  }
  document.querySelector('.search-sample').addEventListener('click', function () {
    selectExample(initial.dataset.example);
  });

  if (!reduced.matches && !location.hash && headline.animate) {
    const text = headline.textContent;
    const length = text.length;
    headline.animate(
      [{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0)' }],
      { duration: Math.min(1150, length * 42), delay: 300, easing: 'steps(' + length + ')', fill: 'backwards' }
    );
  }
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
  field.addEventListener('input', function () {
    if (feedback.dataset.state !== 'invalid' || isContact(field.value.trim()) || !field.value) {
      show(demo ? previewNote : '', '');
    }
  });
  field.addEventListener('blur', function () {
    const value = field.value.trim();
    if (value && !isContact(value)) invalid();
  });
  form.addEventListener('submit', async function (event) {
    event.preventDefault();
    if (submit.disabled) return;
    const contact = field.value.normalize('NFC').trim();
    if (!isContact(contact)) {
      invalid();
      field.focus();
      return;
    }
    if (demo) {
      show('Формат контакта верный. В предпросмотре заявка не отправляется.', 'demo');
      return;
    }
    submit.disabled = true;
    field.readOnly = true;
    form.setAttribute('aria-busy', 'true');
    submit.textContent = 'Отправляем…';
    show('', 'pending');
    const controller = new AbortController();
    const timeout = setTimeout(function () { controller.abort(); }, 32000);
    try {
      const response = await fetch(form.action, {
        method: 'POST',
        credentials: 'omit',
        referrerPolicy: 'strict-origin',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({ offer: form.dataset.offer, page: location.pathname, contact }),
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
      if (!response.ok || (await response.json()).ok !== true) throw new Error('Нет подтверждения');
      form.reset();
      show('Заявка принята. Мы свяжемся с вами по указанному контакту.', 'success');
    } catch {
      show('Не получили подтверждение отправки. Попробуйте ещё раз позже.', 'error');
    } finally {
      clearTimeout(timeout);
      submit.disabled = false;
      field.readOnly = false;
      submit.textContent = label;
      form.removeAttribute('aria-busy');
    }
  });
}());
