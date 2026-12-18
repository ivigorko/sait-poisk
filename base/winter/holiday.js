'use strict';

(function () {
  const styles = document.createElement('link');
  styles.rel = 'stylesheet';
  styles.href = '/winter/holiday.css?v=2';
  styles.onload = decorate;
  document.head.appendChild(styles);

  function add(host, name, art) {
    if (!host) return;
    const item = document.createElement('span');
    item.className = 'ny ' + name;
    item.setAttribute('aria-hidden', 'true');
    item.innerHTML = art;
    host.appendChild(item);
  }

  function svg(box, body) {
    return '<svg focusable="false" viewBox="' + box + '">' + body + '</svg>';
  }

  function decorate() {
    // Только декоративные узлы. Ссылки, форма и геометрия шапки остаются прежними.
    const tree = svg('0 0 32 28', `
      <path d="M7.6 14.5Q12 19 23 16M3.3 23Q12 25 26 19" fill="none" stroke="#fff4c4" stroke-width="1.25"/>
      <circle cx="11" cy="16.5" r="1.85" fill="#ffdd70"/><circle cx="20" cy="16.6" r="1.7" fill="white"/>
      <circle cx="8" cy="23.6" r="1.6" fill="white"/><circle cx="21" cy="21.4" r="1.85" fill="#ffdd70"/>
      <g class="ny-star">
        <path fill="#f09913" d="M15-11l2.2 4.5 5 .7-3.6 3.5.85 5L15 .3l-4.45 2.4.85-5-3.6-3.5 5-.7Z"/>
        <path fill="#ffd960" d="M15-11v7.5L7.8-5.8l5-.7ZM15-3.5l4.45 6.2L15 .3ZM15-3.5l2.2-3 5 .7Z"/>
        <path fill="#dc5b09" d="M15-3.5l-4.45 6.2L15 .3ZM15-3.5l7.2-2.3-3.6 3.5Z"/>
      </g>`);
    document.querySelectorAll('header .brand .mark, footer .brand .mark').forEach(mark => add(mark, 'ny-tree', tree));

    const wire = '<svg focusable="false" viewBox="0 0 160 12" preserveAspectRatio="none"><path d="M0 0 Q40 17 80 1 Q120 17 160 0" fill="none" stroke="#70502c" stroke-width="1.3"/></svg>';
    const lights = [2,6,8,7,3,7,8,6,2].map((y,i) =>
      `<i style="left:${5 + i * 11.25}%;top:${y}px;--delay:${160+i*80}ms"></i>`).join('');
    add(document.querySelector('header .header-cta'), 'ny-lights', wire + lights);

    const branches = Array.from({length:6}, (_, i) =>
      `<path transform="rotate(${i*60})" d="M0 0V-18M-5-13L0-8L5-13M-3-17L0-14L3-17"/>`).join('');
    const flake = `<g stroke="currentColor" stroke-linecap="round" stroke-width="1.65" fill="none">${branches}</g>`;
    document.querySelectorAll('.hero-copy > .eyebrow, .company-hero .eyebrow').forEach(el =>
      add(el, 'ny-flake', svg('-20 -20 40 40', flake)));

    const cap = `<circle cy="-4" r="3" stroke="#b37a2d" fill="none"/>
      <path fill="url(#ny-brass)" d="M-6-2H6V5H-6Z"/>`;
    const glint = '<path fill="currentColor" d="M0-9Q1-1 7 0Q1 1 0 9Q-1 1-7 0Q-1-1 0-9"/>';
    const ornaments = svg('0 0 140 178', `
      <defs>
        <linearGradient id="ny-brass"><stop stop-color="#925011"/><stop offset=".35" stop-color="#ffdf91"/><stop offset=".68" stop-color="#d39639"/><stop offset="1" stop-color="#8c4710"/></linearGradient>
        <radialGradient id="ny-mandarin" cx=".28" cy=".2" r=".83"><stop stop-color="#ffab61"/><stop offset=".38" stop-color="#ff6526"/><stop offset=".76" stop-color="#f33c0c"/><stop offset=".95" stop-color="#bd2803"/><stop offset="1" stop-color="#e74a11"/></radialGradient>
        <radialGradient id="ny-gold" cx=".28" cy=".23" r=".8"><stop stop-color="#fff8d5"/><stop offset=".48" stop-color="#ffd36f"/><stop offset=".92" stop-color="#cc791b"/><stop offset="1" stop-color="#ffc669"/></radialGradient>
      </defs>
      <g class="ny-pendant">
        <path d="M39 0V90" stroke="#b87520"/>
        <g transform="translate(39 96)">${cap}
          <circle cy="36" r="34" fill="url(#ny-mandarin)"/>
          <g transform="translate(1 35) rotate(15) scale(1.22)" color="#fff4d8">${flake}</g>
          <path d="M-28 29Q-25 11-7 8Q-21 13-28 29" fill="#fff" opacity=".8"/>
          <circle cx="-24" cy="43" r="1.4" fill="white"/><circle cx="21" cy="24" r="1.6" fill="#ffdc8c"/>
        </g>
      </g>
      <g class="ny-pendant">
        <path d="M98 0V32" stroke="#b87520"/>
        <g transform="translate(98 38)">${cap}
          <circle cy="26" r="23" fill="url(#ny-gold)"/>
          <path d="M-20 15Q-1 11 22 32M-23 23Q2 22 14 43M-13 7Q8 5 22 21" stroke="#fffae8" stroke-width="3" fill="none"/>
        </g>
      </g>
      <g color="#ff9e22" transform="translate(8 53)">${glint}</g>
      <g color="#ff5524" transform="translate(112 115) scale(.8)">${glint}</g>
      <g color="#ffbc36" transform="translate(92 138) scale(.5)">${glint}</g>`);
    add(document.querySelector('.journey .pathline, .journey .hero, .spot .photo, .post article .opening .photo'), 'ny-baubles', ornaments);

    const stars = svg('0 0 150 86', `
      <path d="M19 0V27M74 0V58M133 0V20" stroke="#c28c42" stroke-width="1"/>
      <g transform="translate(19 36)" color="#ff7635">${glint}</g>
      <g transform="translate(74 64) scale(1.7)" color="#ffdc82">${glint}</g>
      <g transform="translate(133 26) scale(.8)" color="#ffdc82">${glint}</g>
      <g transform="translate(107 46) scale(.55)" color="#fff4dd">${glint}</g>
      <circle cx="42" cy="58" r="1.8" fill="#ffce72"/><circle cx="91" cy="28" r="1.5" fill="#fff4dd"/>`);
    add(document.querySelector('#request > .chapter'), 'ny-constellation', stars);

    const pine = '<path d="M0-44L-9-24H-5L-14-11H-8L-18 0H18L8-11H14L5-24H9Z"/>';
    const village = svg('0 0 250 96', `
      <path d="M0 84Q52 60 125 78T250 74" stroke="#ff6339" fill="none"/>
      <g fill="#e1e6e2"><g transform="translate(31 75) scale(.68)">${pine}</g>
      <g transform="translate(58 72)">${pine}</g><g transform="translate(195 83) scale(.8)">${pine}</g></g>
      <g fill="#ff5529"><g transform="translate(77 74) scale(.55)">${pine}</g>
      <path d="M98 75V52L116 34L135 53V80ZM136 80V52H161V82Z"/></g>
      <path d="M136 80V52H161V82Z" fill="#972f15"/>
      <path d="M115 33H145L165 54H135Z" fill="#eedbbb"/><path d="M95 54L115 33L136 54" fill="none" stroke="#fff" stroke-width="4"/>
      <path d="M140 40V26H147V46" fill="#ff5529"/>
      <path d="M126 78V65H117V77Z" fill="#521e14"/>
      <path class="ny-window" d="M111 51H120V59H111ZM104 64H112V71H104ZM143 60H154V69H143Z" fill="#ffe58e"/>
      <g color="#ffc34e" transform="translate(183 25)">${glint}</g>
      <g color="white" transform="translate(88 18) scale(.6)">${glint}</g>
      <g fill="#fff5df">${Array.from({length:20},(_,i) =>
        `<circle cx="${14+(i*61)%215}" cy="${7+(i*37)%46}" r="${i%3===0?1.5:1}"/>`).join('')}</g>`);
    add(document.querySelector('.site-end .brand'), 'ny-village', village);
  }
}());
