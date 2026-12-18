"use strict";
(function () {
  const one = function (sel) {
    return document.querySelector(sel);
  };
  const all = function (sel) {
    return Array.from(document.querySelectorAll(sel));
  };
  const menu = one(".menu");
  const menuButton = one(".menu-button");
  const services = one(".service-menu");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  function setOpen(open) {
    if (services) services.open = false;
    menuButton.setAttribute("aria-expanded", String(open));
    menu.classList.toggle("open", open);
  }
  window.matchMedia("(max-width: 1024px)").addEventListener("change", function () {
    setOpen(false);
  });
  document.addEventListener("focusin", function (event) {
    if (services?.open && !services.contains(event.target)) services.open = false;
    if (!menu.contains(event.target) && !menuButton.contains(event.target)) setOpen(false);
  });
  menuButton.onclick = function () {
    setOpen(!menu.classList.contains("open"));
    if (menu.classList.contains("open")) menu.querySelector(".service-toggle, a").focus({preventScroll:true});
  };
  document.addEventListener("click", function (e) {
    if (services?.contains(e.target) && !e.target.closest("a")) return;
    if (!menuButton.contains(e.target)) setOpen(false);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    if (services?.open) {
      services.open = false;
      services.firstElementChild.focus();
    } else if (menu.classList.contains("open")) {
      setOpen(false);
      menuButton.focus();
    }
  });
  for (const a of all(".menu > a, .service-toggle")) {
    a.addEventListener("pointerenter", function () {
      menu.style.setProperty("--x", a.offsetLeft - 13 + "px");
      menu.style.setProperty("--w", a.offsetWidth + 26 + "px");
      menu.classList.add("lit");
    });
  }
  menu.onpointerleave = function () {
    menu.classList.remove("lit");
  };
  if (one(".tools")) {
    const filters = all(".filters button");
    const cards = all("[data-topic]");
    const input = one("#query");
    const open = one(".find");
    const search = one(".search");
    let active = 0;
    function simplify(text) {
      return text.toLowerCase().replace(/ё/g, "е").replace(/сео/g, "seo");
    }
    function update() {
      let total = 0;
      const terms = simplify(input.value.trim()).split(/\s+/);
      for (const [index, b] of filters.entries())
        b.setAttribute("aria-pressed", String(index === active));
      for (const a of cards) {
        const match =
          (!active || a.dataset.topic === filters[active].textContent) &&
          terms.every(function (v) {
            return simplify(a.dataset.words).includes(v);
          });
        a.hidden = !match;
        if (match) total++;
      }
      one(".nothing").hidden = total !== 0;
      one("#more").hidden = !one(".tiles a:not([hidden])");
      document.body.classList.toggle(
        "filtered",
        !!active || !!input.value.trim(),
      );
      one("#count").textContent = total + " из " + cards.length;
    }
    function sync() {
      const u = new URL(location.href);
      u.searchParams.delete("q");
      u.searchParams.delete("topic");
      u.hash = active ? "topic-" + active : "";
      if (input.value.trim()) u.searchParams.set("q", input.value);
      try {
        history.replaceState(null, "", u.href);
      } catch {
        /* Локальный просмотр без истории. */
      }
      update();
    }
    function showSearch(visible) {
      search.hidden = !visible;
      open.setAttribute("aria-expanded", String(visible));
      if (visible) input.focus();
      else {
        input.value = "";
        sync();
        open.focus();
      }
    }
    const params = new URLSearchParams(location.search);
    const n = Number(location.hash.match(/^#topic-(\d+)$/)?.[1] || params.get("topic"));
    if (Number.isInteger(n) && n >= 0 && n < filters.length) active = n;
    input.value = params.get("q") || "";
    if (input.value) showSearch(true);
    for (const [i, el] of filters.entries()) {
      el.onclick = function () {
        active = i;
        sync();
      };
    }
    open.onclick = function () {
      showSearch(search.hidden);
    };
    input.oninput = sync;
    input.onkeydown = function (e) {
      if (e.key === "Escape") {
        e.preventDefault();
        showSearch(false);
      }
    };
    one(".nothing button").onclick = function () {
      active = 0;
      input.value = "";
      sync();
      filters[0].focus();
    };
    update();
  } else {
    const progress = one(".progress");
    const sections = all(".copy section");
    const toc = all(".guide nav a");
    let current = -1;
    let tick = false;
    function position() {
      tick = false;
      const end =
        one("article").getBoundingClientRect().bottom + scrollY - innerHeight;
      const percent = Math.max(0, Math.min(1, scrollY / Math.max(1, end)));
      progress.style.transform = "scaleX(" + percent + ")";
      let index = 0;
      sections.forEach(function (el, i) {
        if (el.getBoundingClientRect().top <= innerHeight * 0.28) index = i;
      });
      if (index === current) return;
      current = index;
      toc.forEach(function (a, i) {
        if (i === current) a.setAttribute("aria-current", "location");
        else a.removeAttribute("aria-current");
      });
    }
    function schedule() {
      if (!tick) {
        tick = true;
        requestAnimationFrame(position);
      }
    }
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    position();
    for (const a of toc) {
      a.addEventListener("click", function (e) {
        if (reduced.matches) return;
        e.preventDefault();
        history.pushState(null, "", a.hash);
        one(a.hash).scrollIntoView({ behavior: "smooth" });
      });
    }
    one(".print-link").onclick = function () {
      window.print();
    };
    let closed = [];
    window.addEventListener("beforeprint", function () {
      closed = all("main details:not([open])");
      closed.forEach(function (el) {
        el.open = true;
      });
    });
    window.addEventListener("afterprint", function () {
      closed.forEach(function (el) {
        el.open = false;
      });
    });
    if (one(".check")) {
      const boxes = all(".check input");
      function count() {
        const total = boxes.filter(function (c) {
          return c.checked;
        }).length;
        one("#meter").textContent = total + " из " + boxes.length;
        one(".track i").style.transform =
          "scaleX(" + total / boxes.length + ")";
      }
      one("#reset").onclick = function () {
        boxes.forEach(function (c) {
          c.checked = false;
        });
        count();
      };
      boxes.forEach(function (c) {
        c.onchange = count;
      });
      count();
    }
  }
})();
