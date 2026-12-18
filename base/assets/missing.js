"use strict";

(function () {
  const scene = document.querySelector(".scene");
  const button = document.querySelector(".replay");
  const query = scene.querySelector(".query span");
  const text = query.textContent;
  const rows = [...scene.querySelectorAll(".results > div")];
  const lens = scene.querySelector(".lens");
  const enlarged = scene.querySelector(".results").cloneNode(true);
  const codes = [scene.querySelector(".gap b"), enlarged.querySelector(".gap b")];
  scene.querySelector(".glass").append(enlarged);
  const bubble = scene.querySelector(".absent");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const path = [
    [0, 76, 8],
    [1550, 76, 8],
    [2100, 54, 25],
    [2630, 27, 26],
    [3290, 43, 42],
    [3650, 35, 43],
    [4520, 66.7, 59.55],
  ];
  let frame = 0;
  let start = 0;
  function ramp(t, from, duration) {
    const n = Math.min(1, Math.max(0, (t - from) / duration));
    return n * n * (3 - 2 * n);
  }
  function reveal(el, n, distance) {
    el.style.opacity = n;
    el.style.transform = "translateY(" + (1 - n) * distance + "cqw)";
  }
  function paint(t) {
    const count = Math.floor(Math.max(0, t - 180) / 75);
    if (query.textContent.length !== Math.min(text.length, count)) {
      query.textContent = text.slice(0, count);
    }
    scene.classList.toggle("writing", t < 1400);
    rows.forEach(function (row, i) {
      const n = ramp(t, 1250 + i * 225, 390);
      reveal(row, n, 3.5);
      reveal(enlarged.children[i], n, 3.5);
    });
    let x = path[0][1], y = path[0][2];
    for (let i = 1; i < path.length; i++) {
      const prev = path[i - 1], stop = path[i];
      const n = ramp(t, prev[0], stop[0] - prev[0]);
      x += (stop[1] - prev[1]) * n;
      y += (stop[2] - prev[2]) * n;
    }
    lens.style.opacity = ramp(t, 1570, 320);
    for (const code of codes) reveal(code, ramp(t, 4090, 390), 1.8);
    lens.style.transform = "translate(-50%, -50%) translate(" +
      (x - 66.7) + "cqw," + (y - 59.55) + "cqw)";
    // Линза и дубликат выдачи движутся в одной системе координат.
    enlarged.style.transform = "scale(1.54) translate(" + (4.6-x) + "cqw," + (18-y) + "cqw)";
    reveal(bubble, ramp(t, 4350, 440), 5);
  }
  function finish() {
    cancelAnimationFrame(frame);
    frame = 0;
    paint(4800);
    button.hidden = reduced.matches;
    button.querySelector("span").textContent = "Повторить поиск";
  }
  function tick(now) {
    const t = now - start;
    if (t >= 4800) { finish(); return; }
    paint(t);
    frame = requestAnimationFrame(tick);
  }
  function play() {
    if (reduced.matches || frame) { finish(); return; }
    button.hidden = false;
    button.querySelector("span").textContent = "Пропустить анимацию";
    start = performance.now();
    tick(start);
  }
  reduced.addEventListener("change", finish);
  button.onclick = play;
  play();
})();
