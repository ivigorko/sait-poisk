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

  function foldSignature(link) {
    if (!link || reduced.matches || !window.IntersectionObserver || link.matches(":focus")) return;
    const name = link.querySelector(".signature");
    if (!name) return;
    const panels = document.createElement("span");
    panels.className = "panels";
    panels.setAttribute("aria-hidden", "true");
    let order = 0;
    for (const letter of name.textContent) {
      if (letter === " ") {
        panels.append(" ");
        continue;
      }
      const joint = document.createElement("span");
      joint.dataset.letter = letter;
      joint.style.setProperty("--step", order++);
      panels.append(joint);
    }

    function finish() {
      observer.disconnect();
      delete link.dataset.fold;
      panels.remove();
      reduced.removeEventListener("change", finish);
      link.removeEventListener("focus", finish);
      link.removeEventListener("animationend", onEnd);
    }
    function onEnd(event) {
      if (event.animationName === "signature-lock") finish();
    }
    const observer = new IntersectionObserver(function (entries) {
      if (link.dataset.fold !== "waiting" || !entries.some(function (entry) {
        return entry.intersectionRatio >= 0.75;
      })) return;
      observer.disconnect();
      link.append(panels);
      link.dataset.fold = "running";
    }, { threshold: 0.75 });
    link.addEventListener("animationend", onEnd);
    link.addEventListener("focus", finish);
    reduced.addEventListener("change", finish);
    link.dataset.fold = "waiting";
    observer.observe(link);
  }
  foldSignature(one(".byline a[rel=author]"));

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
    const listing = one("[data-catalog]");
    const results = one("#matches");
    const message = one("#matches p");
    const pages = one("#matches nav");
    const pageSize = Number(listing.dataset.size);
    let resultPage = 1;
    let records, loading;
    function teaser(item) {
      const link = one("#more .teaser").cloneNode(true);
      link.href = "/blog/" + item.slug + "/";
      link.dataset.topic = item.topic;
      link.dataset.words = item.words;
      const img = link.querySelector("img");
      if (item.srcset) img.srcset = item.srcset;
      else img.removeAttribute("srcset");
      img.src = item.cover;
      img.alt = item.alt;
      link.querySelector(".theme").textContent = item.topic;
      link.querySelector(".duration").lastChild.textContent = item.minutes + " мин";
      link.querySelector("h3").textContent = item.title;
      link.querySelector("p").textContent = item.description;
      return link;
    }
    function turn(label, number) {
      const btn = document.createElement("button");
      btn.textContent = label;
      if (number === resultPage) btn.setAttribute("aria-current", "page");
      btn.onclick = function () {
        resultPage = number;
        sync();
        message.focus({preventScroll:true});
        message.scrollIntoView({block:"start"});
      };
      pages.append(btn);
    }
    function archive(terms, filtering) {
      const tiles = one("#matches .tiles");
      results.hidden = !filtering;
      one(".nothing").hidden = true;
      tiles.replaceChildren();
      pages.replaceChildren();
      pages.hidden = true;
      one("#count").textContent = "";
      for (const el of listing.querySelectorAll(":scope > .spot, :scope > .pager, #more")) {
        el.hidden = filtering;
      }
      if (!filtering) return;
      if (!records) {
        message.textContent = "Ищем по всему блогу…";
        if (!loading) {
          loading = fetch(listing.dataset.catalog)
            .then(function (response) {
              if (!response.ok) throw new Error();
              return response.json();
            })
            .then(function (data) { records = data; update(); })
            .catch(function () {
              loading = null;
              message.textContent = "Не удалось загрузить список. Обновите страницу или выберите «Все статьи».";
            });
        }
        return;
      }
      const matched = records.filter(function (item) {
        return (!active || item.topic === filters[active].textContent) &&
          terms.every(function (t) { return simplify(item.words).includes(t); });
      });
      const total = Math.ceil(matched.length / pageSize);
      resultPage = Math.min(resultPage, total || 1);
      const start = (resultPage - 1) * pageSize;
      const selection = matched.slice(start, start + pageSize);
      one(".nothing").hidden = matched.length !== 0;
      message.textContent = matched.length ? "Показаны " + (start + 1) + "–" +
        (start + selection.length) + " из " + matched.length : "";
      tiles.replaceChildren(...selection.map(teaser));
      if (total < 2) return;
      pages.hidden = false;
      if (resultPage > 1) turn("Назад", resultPage - 1);
      for (let i=1; i<=total; i++) {
        if (total <= 5 || i === 1 || i === total || Math.abs(i-resultPage) <= 1) turn(i,i);
        else if (i === resultPage - 2 || i === resultPage + 2) pages.append("…");
      }
      if (resultPage < total) turn("Далее", resultPage + 1);
    }
    function simplify(text) {
      return text.toLowerCase().replace(/ё/g, "е").replace(/сео/g, "seo");
    }
    function update() {
      let total = 0;
      const terms = simplify(input.value.trim()).split(/\s+/);
      for (const [index, b] of filters.entries())
        b.setAttribute("aria-pressed", String(index === active));
      if (listing.dataset.catalog) {
        archive(terms, !!active || !!input.value.trim());
        return;
      }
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
      u.searchParams.delete("p");
      if (resultPage > 1) u.searchParams.set("p", resultPage);
      u.hash = active ? "topic-" + active : "";
      if (input.value.trim()) u.searchParams.set("q", input.value);
      try {
        history.replaceState(null, "", u.href);
      } catch {
        /* Локальный просмотр без истории. */
      }
      update();
    }
    function resetPage() {
      resultPage = 1;
      sync();
    }
    function showSearch(visible) {
      search.hidden = !visible;
      open.setAttribute("aria-expanded", String(visible));
      if (visible) input.focus();
      else {
        input.value = "";
        resetPage();
        open.focus();
      }
    }
    const params = new URLSearchParams(location.search);
    const savedPage = Number(params.get("p"));
    if (Number.isSafeInteger(savedPage) && savedPage > 0) resultPage = savedPage;
    const n = Number(location.hash.match(/^#topic-(\d+)$/)?.[1] || params.get("topic"));
    if (Number.isInteger(n) && n >= 0 && n < filters.length) active = n;
    input.value = params.get("q") || "";
    if (input.value) showSearch(true);
    for (const [i, el] of filters.entries()) {
      el.onclick = function () {
        active = i;
        resetPage();
      };
    }
    open.onclick = function () {
      showSearch(search.hidden);
    };
    input.oninput = resetPage;
    input.onkeydown = function (e) {
      if (e.key === "Escape") {
        e.preventDefault();
        showSearch(false);
      }
    };
    one(".nothing button").onclick = function () {
      active = 0;
      input.value = "";
      resetPage();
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
