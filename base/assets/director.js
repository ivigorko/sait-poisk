'use strict';

(function () {
  const gsap = window.gsap;
  const ScrollTrigger = window.ScrollTrigger;
  if (!gsap || !ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);
  ScrollTrigger.config({ ignoreMobileResize: true });
  const doc = document.documentElement;
  const one = function (selector) { return document.querySelector(selector); };
  const all = function (selector) { return Array.from(document.querySelectorAll(selector)); };
  const journey = one('.journey');
  const opening = one('.opening');
  const screen = one('.screen');
  const frame = one('.film');
  const query = one('.visual .search-sample');
  const flight = one('.flight');
  const formats = one('.formats');
  const narrow = window.matchMedia('(max-width:760px)');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const minHeight = window.matchMedia('(min-height:450px)');
  const active = function () { return !reduce.matches && minHeight.matches; };
  const ease = 'power3.out';
  const move = 'power2.inOut';
  let context;
  let init;
  let refreshJob;
  let currentWidth;
  let currentHeight;
  let resetAnchor = false;
  let tail;
  let tailFrame = 0;

  // Запуск по кнопке. Колесо, перетаскивание и клавиатура сразу возвращают управление.
  const picker = one('.price-options');
  if (picker) {
    const buttons = all('.price-options button');
    function showPlan(button) {
      for (const option of buttons) {
        option.setAttribute('aria-pressed',String(option === button));
        document.getElementById(option.getAttribute('aria-controls')).hidden = option !== button;
      }
    }
    showPlan(buttons[0]);
    picker.hidden = false;
    for (const button of buttons) {
      button.addEventListener('click',function () {
        showPlan(button);
        resize(true);
      });
    }
  }
  const play = one('.play-story');
  const actions = one('.actions');
  const cue = one('.cue');
  function placePlay() {
    const inline = narrow.matches && active();
    if (inline && play.parentElement !== actions) {
      actions.append(play);
    } else if (!inline && play.parentElement !== cue) {
      cue.prepend(play);
    }
  }
  placePlay();
  const stop = one('.pause-story');
  const controls = one('.controls');
  let demo;
  let scrollFilm;
  function cancelDemo() {
    if (demo) demo.kill();
    demo = null;
    doc.classList.remove('playing', 'paused');
    stop.hidden = true;
  }
  function playStory() {
    prepareStage();
    if (!active() || !scrollFilm) return;
    cancelDemo();
    doc.classList.add('playing');
    stop.hidden = false;
    stop.querySelector('span').textContent = 'Пауза';
    const proxy = {value:window.scrollY};
    const start = scrollFilm.start;
    const run = scrollFilm.end - start;
    const targets = [[.228,2.25,.25],[.52,2.3,.96],[.858,2.35,1.3],[1,1.45,.75]];
    demo = gsap.timeline({
      onUpdate:function() {
        window.scrollTo({top:proxy.value,behavior:'instant'});
        ScrollTrigger.update();
      },
      onComplete:function() {
        cancelDemo();
        formats.focus({preventScroll:true});
      }
    });
    if (start>5) demo.to(proxy,{value:start,duration:.65,ease:'power1.inOut'});
    for (const [part,duration,delay] of targets) {
      demo.to(proxy,{value:start+run*part,duration:duration,delay:delay,ease:'sine.inOut'});
    }
    demo.to(proxy,{value:start+run+formats.offsetHeight+12,duration:.85,ease:'power1.inOut'});
    stop.focus({preventScroll:true});
  }
  stop.addEventListener('click',function(){
    if (!demo) return;
    const paused=!demo.paused();
    demo.paused(paused);
    doc.classList.toggle('paused',paused);
    stop.querySelector('span').textContent=paused?'Продолжить':'Пауза';
  });
  play.addEventListener('click',playStory);
  window.addEventListener('wheel',cancelDemo,{passive:true});
  window.addEventListener('touchstart',function(event){
    if (!controls.contains(event.target)) cancelDemo();
  },{passive:true});
  window.addEventListener('pointerdown',function(event){
    if (!controls.contains(event.target)) cancelDemo();
  },{passive:true});
  window.addEventListener('keydown',function(event){
    if (demo && event.key === 'Escape' && journey.hasAttribute('tabindex')) {
      const restore = controls.contains(document.activeElement);
      cancelDemo();
      if (restore) (opening.inert ? journey : play).focus({preventScroll:true});
      return;
    }
    if (demo && (event.key==='Escape'||event.key==='Tab'||event.key==='PageUp'||event.key==='PageDown'||event.key==='Home'||event.key==='End'||event.key.startsWith('Arrow'))) cancelDemo();
  });
  document.addEventListener('visibilitychange',function(){
    if (document.hidden && demo && !demo.paused()) stop.click();
  });

  function position(el, origin) {
    const r = el.getBoundingClientRect();
    return { x: r.left + r.width / 2 - origin.left, y: r.top + r.height / 2 - origin.top, w: r.width, h: r.height };
  }
  function px(n) { return Math.round(n * 10) / 10 + 'px'; }
  function circle(x, y, radius) {
    return 'circle(' + px(radius) + ' at ' + px(x) + ' ' + px(y) + ')';
  }
  function journeyState(progress) {
    const rolling = progress > .001;
    const past = progress > .115;
    journey.classList.toggle('rolling', rolling);
    journey.classList.toggle('navigable', past);
    if (opening.inert !== past) opening.inert = past;
  }
  function stage() {
    const area = frame.getBoundingClientRect();
    const w = area.width;
    const h = area.height;
    const over = Math.max(0, screen.offsetHeight - h);
    screen.style.setProperty('--pin', px(-over));
    const areaNow = frame.getBoundingClientRect();
    const art = position(one('.portrait'), areaNow);
    const start = position(query, areaNow);
    const target = position(one('.address'), areaNow);
    const action = position(one('.demo-action'), areaNow);
    const mock = position(one('.browser-demo'), areaNow);
    const check = position(one('.verified'), areaNow);
    const discX = art.x + .014 * art.w;
    const discY = art.y + .0275 * art.h;
    const size = Math.hypot(w, h);
    const small = narrow.matches;
    const qWidth = flight.offsetWidth;
    const qHeight = flight.offsetHeight;
    const big = Math.min(w * (small ? .87 : .54) / qWidth, h * .117 / qHeight, 2.45);
    const topSize = Math.min(mock.w * (small ? .89 : .58) / qWidth, mock.h * .092 / qHeight, 1.08);
    const home = function (x,y,scale) { return {x:x-qWidth/2, y:y-qHeight/2, scale:scale}; };
    const animation = gsap.timeline({paused:true, defaults:{ease:move}});
    const content = all('.opening .pathline, .hero .eyebrow, h1 > span, h1 > em, .hero .intro, .price, .actions, .cue');
    gsap.set(flight, home(start.x,start.y, start.w/qWidth));
    gsap.set('.press-ring', {x:action.x-22, y:action.y-22});
    gsap.set('.ink-iris', {clipPath:circle(action.x,action.y,0)});
    gsap.set('.iris', {clipPath:circle(discX,discY,art.w*.446)});
    gsap.set('.orbit i', {rotation:function(i){return i*82+15;}});
    gsap.set('.chapters i', {scaleX:.015});
    gsap.set('.browser-demo', {xPercent:-50, yPercent:-50, x:0, y:0});
    gsap.set('.orbit, .waves', {xPercent:-50, yPercent:-50, x:0, y:0});

    // Оранжевый фон портрета становится фоном запроса. Текст запроса остаётся тем же.
    animation.to(content, {yPercent:-30, xPercent:small ? -5 : -9, opacity:0, stagger:.45, duration:8, ease:'power1.inOut'},0)
      .fromTo('.portrait picture img, .portrait .object', {clipPath:'circle(56% at 51.4% 52.75%)'}, {clipPath:'circle(45% at 51.4% 52.75%)',duration:4,ease:move},0)
      .to('.portrait picture img, .portrait .object',{opacity:0,scale:.94,duration:6,ease:'power1.inOut'},3.2)
      .to('.iris', {clipPath:circle(w/2,h/2,.56*size), duration:16, ease:move},0)
      .fromTo('.orbit i', {opacity:0,scale:.54}, {opacity:1,scale:1,stagger:1.25,duration:14,ease:ease},8)
      .to('.orbit i', {rotation:'+=120', duration:63, stagger:1.25, ease:'none'},9)
      .to(flight, {...home(w/2,h*.665,big),duration:21},0)
      .fromTo('.ask-title span, .ask-title em',{yPercent:160,rotation:3,opacity:0},{yPercent:0,rotation:0,opacity:1,duration:9,stagger:1.4,ease:ease},12)
      .fromTo('.chapters',{opacity:0,y:18},{opacity:1,y:0,duration:7},11)
      .to('.chapters i',{scaleX:1,duration:78,ease:'none'},10);

    // Адресная строка встаёт на место, затем под ней собираются элементы страницы.
    animation.to('.ask-title span, .ask-title em',{yPercent:-155,opacity:0,stagger:1,duration:8,ease:'power2.in'},28)
      .to(flight,{...home(target.x,target.y,topSize),boxShadow:'0px 0px 0px rgba(0,0,0,0)',duration:16},29)
      .fromTo('.browser-demo',{clipPath:'inset(0% 40% 88% 40% round 44px)',y:h*.43,rotation:-4,opacity:0},
        {clipPath:'inset(-12% -14% -24% -14% round 20px)',y:0,rotation:0,opacity:1,duration:15},30)
      .fromTo('.demo-photo',{clipPath:'inset(0% 0% 0% 100%)'},{clipPath:'inset(0% 0% 0% 0%)',duration:10,ease:ease},40)
      .fromTo('.demo-photo img',{scale:1.19},{scale:1,duration:21,ease:'power2.out'},40)
      .fromTo('.demo-logo,.demo-title,.demo-nav,.demo-action',{y:32,opacity:0},{y:0,opacity:1,duration:7,stagger:1.45,ease:ease},41)
      .fromTo('.press-ring',{opacity:0,scale:1.9},{scale:.92,opacity:.9,duration:4},57)
      .to('.demo-action',{scale:.945,duration:1.6},60)
      .to('.demo-action',{scale:1,duration:1.6},61.6)
      .to('.press-ring',{scale:2.2,opacity:0,duration:4},61);

    // Нажатие на макете раскрывает следующую сцену. В ней нет реального отправителя.
    animation.to('.ink-iris',{clipPath:circle(w/2,h/2,.58*size),duration:13},62)
      .to(flight,{...home(check.x,check.y,.65),opacity:0,duration:6.5},61)
      .to('.chapters',{color:'#fafaf8',duration:3},64)
      .fromTo('.waves i',{opacity:0,scale:.58},{opacity:.75,scale:1,duration:12,stagger:1.4,ease:ease},69)
      .fromTo('.lead-slip',{rotation:-9,y:h*.17,scale:.88,opacity:0},{rotation:-3,y:0,scale:1,opacity:1,duration:12,ease:ease},70)
      .fromTo('.verified .icon',{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0 0% 0 0)',duration:4},78)
      .fromTo('.response-title, .receipt-copy p',{y:46,opacity:0},{y:0,opacity:1,stagger:2,duration:8,ease:ease},72)
      .to('.waves i',{scale:1.21,stagger:1.5,duration:16,opacity:.12,ease:'none'},84)
      .to('.chapters',{y:22,opacity:0,duration:7},92)
      .to('.lead-slip',{rotation:0,duration:12},88)
      .to('.receipt',{yPercent:6,duration:8},92);

    // Начало совпадает с нижней границей высокого первого экрана на телефоне.
    scrollFilm = ScrollTrigger.create({
      trigger:journey, start:function(){return 'top+=' + over + ' top';},
      end:function(){return '+=' + (journey.offsetHeight-screen.offsetHeight);},
      animation:animation, scrub:.22, invalidateOnRefresh:false,
      onUpdate:function(self){journeyState(self.progress);},
      onRefresh:function(self){journeyState(self.progress);}
    });
  }

  function scrollPiece(el, start, end) {
    return gsap.timeline({scrollTrigger:{trigger:el, start:start, end:end, scrub:.28}, defaults:{ease:'none'}});
  }
  function chapters() {
    const small = narrow.matches;
    const strips = all('.formats a');
    scrollPiece('.formats','top bottom','top 68%')
      .fromTo(strips, {yPercent:40,opacity:.87}, {yPercent:0,opacity:1,duration:1,stagger:.15})
      .fromTo('.formats .icon',{rotation:-35,scale:.8},{rotation:0,scale:1,duration:.85,stagger:.15},0);
    for (const heading of all('.chapter h2:not(#receipt-title)')) {
      const timeline = scrollPiece(heading,'top 99%','top 74%');
      timeline.fromTo(heading,{clipPath:'inset(0% 0% 100% 0%)',y:42},
        {clipPath:'inset(-5% -5% -10% -5%)',y:0,duration:1,ease:'power1.out'});
    }
    for (const row of all('.rows details, .other')) {
      scrollPiece(row,'top 96%','top 71%')
        .fromTo(row,{x:small ? -16 : -44,opacity:.94},{x:0,opacity:1,duration:1,ease:'power1.out'})
        .fromTo(row.querySelector('.toggle,.icon'),{rotation:-90},{rotation:0,duration:1},0);
    }
    const examples = one('#examples');
    scrollPiece(examples,'top 90%','top 20%')
      .fromTo('.scene',{clipPath:'circle(12% at 50% 50%)'},{clipPath:'circle(75% at 50% 50%)',duration:1,ease:move},0)
      .fromTo('.query',{y:54,scale:.9,opacity:.1},{y:0,scale:1,opacity:1,duration:.55},.45)
      .fromTo('.outcome',{y:40,opacity:0},{y:0,opacity:1,duration:.45},.69);
    scrollPiece(examples,'top bottom','bottom top')
      .fromTo('.scene img',{scale:1.18,yPercent:-4},{scale:1.12,yPercent:4,duration:1});
    scrollPiece('.quote','top 99%','top 48%')
      .fromTo('.quote',{clipPath:'inset(0% 18% 0% 18% round 70px)',scale:.965},
        {clipPath:'inset(0% 0% 0% 0% round 14px)',scale:1,duration:.73,ease:'power2.out'},0)
      .fromTo('.fee strong,.quote-copy h3,.quote-copy p',{y:40,opacity:.89},{opacity:1,y:0,duration:.6,stagger:.08},.13)
      .fromTo('.quote',{'--quote-reveal':.01},{'--quote-reveal':1,duration:1},0);
    const end = scrollPiece('#request','top bottom','clamp(top 38%)');
    end.fromTo('#request',{clipPath:'ellipse(25% 35% at 50% 100%)'},
      {clipPath:'ellipse(117% 148% at 50% 100%)',duration:.7,ease:'power2.out'},0)
      .fromTo('.end-orbit i',{rotation:-108,scale:.72},{rotation:38,scale:1,duration:1,stagger:.05},0)
      .fromTo('.brief',{y:60,opacity:.91},{y:0,opacity:1,duration:.68,ease:'power1.out'},.2);
  }

  function drawTrail() {
    const svg = one('.trail');
    const line = svg.querySelector('path');
    const point = svg.querySelector('circle');
    const first = one('.formats');
    const last = one('#request');
    const left = one('.hero').getBoundingClientRect().left;
    const cap = Math.max(7,left*.52);
    const origin = first.offsetTop + first.offsetHeight;
    const height = last.offsetTop-origin;
    if (height <= 0) return;
    const peaks = all('#included,#examples,#terms,.accept,#faq').map(function (el) {
      return el.offsetTop - origin;
    });
    peaks.push(height);
    const fragments = ['M '+cap+' 0'];
    for(let i=1;i<peaks.length;i++){
      const lo = peaks[i-1];
      const hi = peaks[i];
      const mid = (lo+hi)/2;
      const amplitude = cap*.62;
      fragments.push('C',cap+amplitude,lo+(mid-lo)*.36,cap+amplitude,mid-(mid-lo)*.32,cap,mid);
      fragments.push('C',cap-amplitude,mid+(hi-mid)*.33,cap-amplitude,hi-(hi-mid)*.3,cap,hi);
    }
    svg.style.top=px(origin);
    svg.style.height=px(height);
    line.setAttribute('d',fragments.join(' '));
    const length=line.getTotalLength();
    line.style.strokeDasharray=String(length);
    line.style.strokeWidth=narrow.matches?'1.45':'2.3';
    point.setAttribute('r',narrow.matches?'3.5':'5');
    const driver={distance:0};
    function travel() {
      const pos=line.getPointAtLength(driver.distance);
      line.style.strokeDashoffset=String(length-driver.distance);
      point.setAttribute('cx',pos.x);
      point.setAttribute('cy',pos.y);
    }
    travel();
    gsap.to(driver,{distance:length,ease:'none',onUpdate:travel,scrollTrigger:{
      trigger:first,start:'bottom 84%',endTrigger:last,end:'clamp(top 42%)',scrub:.16
    }});
  }

  // Геометрию сцены измеряем после вступления, когда портрет уже не масштабируется.
  function prepareStage() {
    if (context || !active() || !doc.classList.contains('directing')) return;
    if (init && init.progress() < 1) init.progress(1);
    context=gsap.context(stage);
    scrollFilm.refresh();
  }
  function prepareChapters() {
    if (tailFrame) cancelAnimationFrame(tailFrame);
    tailFrame=0;
    if (tail || !active()) return;
    prepareStage();
    tail=gsap.context(function(){chapters();drawTrail();});
    ScrollTrigger.refresh();
  }
  function ensureChapters() {
    if (!tail && active() && !tailFrame) tailFrame=requestAnimationFrame(prepareChapters);
  }
  function beforeAnchor() {
    cancelDemo();
    // Пересчёт позиций должен закончиться до начала прокрутки по ссылке.
    prepareChapters();
  }
  function reflow() {
    if (tailFrame) cancelAnimationFrame(tailFrame);
    tailFrame=0;
    if (tail) { tail.revert(); tail=null; }
    cancelDemo();
    if (context) context.revert();
    context=null;
    scrollFilm=null;
    if (init && init.progress() < 1) init.progress(1);
    journeyState(0);
    placePlay();
    doc.classList.toggle('directing',active());
    screen.style.removeProperty('--pin');
    currentWidth = window.innerWidth;
    currentHeight = window.innerHeight;
    if (!active()) return;
    if (window.scrollY>1 || location.hash || resetAnchor) prepareStage();
    else screen.style.setProperty('--pin', px(Math.min(0, frame.offsetHeight-screen.offsetHeight)));
    if (!resetAnchor && location.hash && location.hash !== '#offer') {
      const destination=document.getElementById(location.hash.slice(1));
      if (destination) destination.scrollIntoView({behavior:'instant'});
    }
    resetAnchor=true;
    if(window.scrollY>80 || location.hash) ensureChapters();
  }
  function resize(force) {
    if (!force && currentWidth===window.innerWidth &&
      (currentHeight===window.innerHeight || (narrow.matches && Math.abs(currentHeight-window.innerHeight)<145))) return;
    clearTimeout(refreshJob);
    refreshJob=window.setTimeout(reflow,150);
  }
  function openingMotion() {
    if (!active() || window.scrollY>5 || location.hash) return;
    init=gsap.timeline({defaults:{ease:ease}});
    init.fromTo('.portrait',{clipPath:'circle(14% at 51% 52%)',scale:.94},
      {clipPath:'circle(75% at 51% 52%)',scale:1,duration:1.1,clearProps:'clipPath,scale'},0)
      .fromTo('h1 > span, h1 > em',{clipPath:'inset(0% -5% 98% -6%)',y:24},
        {clipPath:'inset(-8% -5% -19% -6%)',y:0,stagger:.12,duration:.78,clearProps:'clipPath,y'},.06)
      .fromTo(query,{y:32,rotation:-4,opacity:.2},{y:0,rotation:0,opacity:1,duration:.7,clearProps:'transform,opacity'},.36);
  }
  function start() {
    reflow();
    openingMotion();
    if (init) init.eventCallback('onComplete', function () {
      if (window.requestIdleCallback) window.requestIdleCallback(prepareStage, {timeout:500});
      else requestAnimationFrame(prepareStage);
    });
    window.addEventListener('scroll',function () {
      if (window.scrollY>1) prepareStage();
      if (window.scrollY>80) ensureChapters();
    },{passive:true});
    window.addEventListener('resize',function(){ resize(false); },{passive:true});
    reduce.addEventListener('change',function(){if(init)init.progress(1); reflow();});
    minHeight.addEventListener('change',function(){resize(true);});
    for (const element of all('main details')) element.addEventListener('toggle',function(){resize(true);});
    for (const link of all('a[href^="#"]')) link.addEventListener('click',beforeAnchor);
    for (const choice of all('.choices button')) {
      choice.addEventListener('click',function(){
        if (!active()) return;
        gsap.fromTo('.example:not([hidden]) .scene img',{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0 0% 0 0)',duration:.55,ease:ease,clearProps:'clipPath'});
        gsap.fromTo('.example:not([hidden]) .story',{y:12,opacity:.6},{y:0,opacity:1,duration:.34,ease:ease,clearProps:'transform,opacity'});
        resize(true);
      });
    }
  }
  document.fonts.ready.then(function(){
    requestAnimationFrame(function(){requestAnimationFrame(start);});
  });
}());
