/* Biomerck Pharma — shared site behaviour (no libraries) */
(function () {
  "use strict";
  var doc = document.documentElement;
  doc.classList.add("js");
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* sticky header shadow */
  var header = document.querySelector(".site-header");
  function onScroll() { if (header) header.classList.toggle("is-scrolled", window.scrollY > 8); }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* mobile menu */
  var body = document.body;
  var openBtn = document.querySelector('.nav-toggle[aria-controls="site-nav"]');
  var nav = document.getElementById("site-nav");
  function setNav(open) {
    body.classList.toggle("nav-open", open);
    if (openBtn) {
      openBtn.setAttribute("aria-expanded", String(open));
      openBtn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    }
    if (open && nav) { var first = nav.querySelector("a, button:not([data-nav-close])"); if (first) first.focus(); }
    if (!open && openBtn && nav && nav.contains(document.activeElement)) openBtn.focus();
  }
  if (openBtn) openBtn.addEventListener("click", function () { setNav(!body.classList.contains("nav-open")); });
  document.querySelectorAll("[data-nav-close]").forEach(function (el) {
    el.addEventListener("click", function () { setNav(false); });
  });
  if (nav) nav.addEventListener("click", function (e) {
    if (e.target.closest("a") && window.matchMedia("(max-width: 1080px)").matches) setNav(false);
  });

  /* dropdowns: click to toggle (accordion on mobile, popover on desktop) */
  var toggles = document.querySelectorAll(".nav__toggle");
  toggles.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") === "true";
      toggles.forEach(function (b) { b.setAttribute("aria-expanded", "false"); });
      btn.setAttribute("aria-expanded", String(!open));
    });
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest(".nav__item") && window.matchMedia("(min-width: 1081px)").matches) {
      toggles.forEach(function (b) { b.setAttribute("aria-expanded", "false"); });
    }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var openToggle = document.querySelector('.nav__toggle[aria-expanded="true"]');
    if (openToggle) { openToggle.setAttribute("aria-expanded", "false"); openToggle.focus(); return; }
    if (body.classList.contains("nav-open")) setNav(false);
  });
  window.addEventListener("resize", function () {
    if (window.matchMedia("(min-width: 1081px)").matches && body.classList.contains("nav-open")) setNav(false);
  });

  /* scroll reveal */
  var items = document.querySelectorAll(".reveal");
  if (reduceMotion || !("IntersectionObserver" in window)) {
    items.forEach(function (el) { el.classList.add("is-in"); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { entry.target.classList.add("is-in"); io.unobserve(entry.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el, i) {
      el.style.transitionDelay = Math.min((i % 6) * 60, 300) + "ms";
      io.observe(el);
    });
  }

  /* tabs (product pages): arrow keys move between tabs */
  document.querySelectorAll("[data-tabs]").forEach(function (wrap) {
    var tabs = [].slice.call(wrap.querySelectorAll('[role="tab"]'));
    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(t); });
      t.addEventListener("keydown", function (e) {
        var n = null;
        if (e.key === "ArrowRight") n = tabs[(i + 1) % tabs.length];
        if (e.key === "ArrowLeft") n = tabs[(i - 1 + tabs.length) % tabs.length];
        if (e.key === "Home") n = tabs[0];
        if (e.key === "End") n = tabs[tabs.length - 1];
        if (n) { e.preventDefault(); select(n, true); }
      });
    });
    var hash = location.hash.replace("#", "");
    var initial = tabs.filter(function (t) { return t.id === "tab-" + hash; })[0] || tabs[0];
    if (initial) select(initial);
  });

  /* product catalogue: search + therapy-area + form filters, synced to ?category= */
  var catalogue = document.getElementById("catalogue");
  if (catalogue) {
    var cards = [].slice.call(catalogue.querySelectorAll(".product-card"));
    var input = document.getElementById("product-search");
    var chips = [].slice.call(document.querySelectorAll(".filter-chip"));
    var segs = [].slice.call(document.querySelectorAll("[data-form-filter]"));
    var countEl = document.getElementById("results-count");
    var empty = document.getElementById("empty-state");
    var state = { cat: "all", form: "all", q: "" };
    var params = new URLSearchParams(location.search);
    if (params.get("category") && chips.some(function (c) { return c.dataset.filter === params.get("category"); })) state.cat = params.get("category");
    if (params.get("q")) { state.q = params.get("q"); input.value = state.q; }

    function apply(updateUrl) {
      var words = state.q.toLowerCase().trim().split(/\s+/).filter(Boolean);
      var shown = 0;
      cards.forEach(function (card) {
        var ok = (state.cat === "all" || card.dataset.category === state.cat) &&
                 (state.form === "all" || card.dataset.form === state.form) &&
                 words.every(function (w) { return card.dataset.search.indexOf(w) !== -1; });
        card.hidden = !ok;
        if (ok) shown++;
      });
      chips.forEach(function (c) { c.setAttribute("aria-pressed", String(c.dataset.filter === state.cat)); });
      segs.forEach(function (s) { s.setAttribute("aria-pressed", String(s.dataset.formFilter === state.form)); });
      var catName = state.cat === "all" ? "" : " in " + chips.filter(function (c) { return c.dataset.filter === state.cat; })[0].firstChild.textContent.trim();
      countEl.textContent = shown === cards.length ? "Showing all " + shown + " products" : "Showing " + shown + " of " + cards.length + " products" + catName;
      empty.hidden = shown !== 0;
      catalogue.hidden = shown === 0;
      if (updateUrl && window.history.replaceState) {
        var p = new URLSearchParams();
        if (state.cat !== "all") p.set("category", state.cat);
        if (state.q) p.set("q", state.q);
        var qs = p.toString();
        history.replaceState(null, "", location.pathname + (qs ? "?" + qs : ""));
      }
    }
    chips.forEach(function (c) { c.addEventListener("click", function () { state.cat = c.dataset.filter; apply(true); }); });
    segs.forEach(function (s) { s.addEventListener("click", function () { state.form = s.dataset.formFilter; apply(true); }); });
    var t;
    input.addEventListener("input", function () { clearTimeout(t); t = setTimeout(function () { state.q = input.value; apply(true); }, 120); });
    document.getElementById("clear-filters").addEventListener("click", function () {
      state = { cat: "all", form: "all", q: "" }; input.value = ""; apply(true); input.focus();
    });
    apply(false);
    var active = chips.filter(function (c) { return c.dataset.filter === state.cat; })[0];
    if (active && state.cat !== "all") active.scrollIntoView({ block: "nearest", inline: "center" });
  }

  /* gallery lightbox */
  var lb = document.getElementById("lightbox");
  if (lb) {
    var items = [].slice.call(document.querySelectorAll(".gallery__item"));
    var lbImg = lb.querySelector("img"), lbTitle = lb.querySelector("figcaption strong"), lbMeta = lb.querySelector("figcaption span");
    var cur = 0, opener = null;
    function show(i) {
      cur = (i + items.length) % items.length;
      var it = items[cur];
      lbImg.src = it.dataset.full; lbImg.alt = it.dataset.title + " (illustration)";
      lbTitle.textContent = it.dataset.title; lbMeta.textContent = it.dataset.meta + " · " + (cur + 1) + " of " + items.length;
    }
    function openLb(i) { opener = items[i]; show(i); lb.hidden = false; body.style.overflow = "hidden"; lb.querySelector(".lb-close").focus(); }
    function closeLb() { lb.hidden = true; body.style.overflow = ""; if (opener) opener.focus(); }
    items.forEach(function (it, i) { it.addEventListener("click", function () { openLb(i); }); });
    lb.addEventListener("click", function (e) {
      var b = e.target.closest("[data-lb]");
      if (b) { var a = b.dataset.lb; if (a === "close") closeLb(); if (a === "prev") show(cur - 1); if (a === "next") show(cur + 1); return; }
      if (e.target === lb) closeLb();
    });
    document.addEventListener("keydown", function (e) {
      if (lb.hidden) return;
      if (e.key === "Escape") closeLb();
      if (e.key === "ArrowRight") show(cur + 1);
      if (e.key === "ArrowLeft") show(cur - 1);
      if (e.key === "Tab") { // keep focus inside the dialog
        var f = [].slice.call(lb.querySelectorAll("button"));
        var idx = f.indexOf(document.activeElement);
        if (e.shiftKey && idx <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && idx === f.length - 1) { e.preventDefault(); f[0].focus(); }
      }
    });
  }

  /* contact form: validation + demo success (no data is sent) */
  var form = document.getElementById("contact-form");
  if (form) {
    var qp = new URLSearchParams(location.search);
    var prodSel = document.getElementById("cf-product"), topicSel = document.getElementById("cf-topic");
    if (qp.get("product") && prodSel.querySelector('option[value="' + qp.get("product").replace(/[^a-z0-9-]/g, "") + '"]')) {
      prodSel.value = qp.get("product"); topicSel.value = "product";
    }
    if (qp.get("topic") && topicSel.querySelector('option[value="' + qp.get("topic").replace(/[^a-z]/g, "") + '"]')) topicSel.value = qp.get("topic");
    var rules = [
      ["cf-name", function (v) { return v.trim().length >= 2 ? "" : "Please enter your name."; }],
      ["cf-email", function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()) ? "" : "Please enter a valid email address, like name@example.com."; }],
      ["cf-topic", function (v) { return v ? "" : "Please choose a topic."; }],
      ["cf-message", function (v) { return v.trim().length >= 10 ? "" : "Please write a short message (at least 10 characters)."; }],
      ["cf-consent", function (v, el) { return el.checked ? "" : "Please tick the box so we can reply to you."; }],
    ];
    function check(id, fn) {
      var el = document.getElementById(id), msg = fn(el.value, el);
      el.setAttribute("aria-invalid", msg ? "true" : "false");
      document.getElementById(id + "-err").textContent = msg;
      return msg;
    }
    rules.forEach(function (r) {
      var el = document.getElementById(r[0]);
      el.addEventListener("blur", function () { if (el.value || el.type === "checkbox") check(r[0], r[1]); });
      el.addEventListener("input", function () { if (el.getAttribute("aria-invalid") === "true") check(r[0], r[1]); });
      el.addEventListener("change", function () { if (el.getAttribute("aria-invalid") === "true") check(r[0], r[1]); });
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var firstBad = null;
      rules.forEach(function (r) { if (check(r[0], r[1]) && !firstBad) firstBad = document.getElementById(r[0]); });
      if (firstBad) { firstBad.focus(); return; }
      form.hidden = true;
      var ok = document.getElementById("form-success");
      ok.hidden = false; ok.focus();
    });
    document.getElementById("form-reset").addEventListener("click", function () {
      form.reset();
      rules.forEach(function (r) { document.getElementById(r[0]).removeAttribute("aria-invalid"); document.getElementById(r[0] + "-err").textContent = ""; });
      document.getElementById("form-success").hidden = true; form.hidden = false;
      document.getElementById("cf-name").focus();
    });
  }

  /* stacked tables: label each cell with its column heading (used on phones) */
  document.querySelectorAll(".data-table--stack").forEach(function (table) {
    var heads = [].map.call(table.querySelectorAll("thead th"), function (th) { return th.textContent.trim(); });
    table.querySelectorAll("tbody tr").forEach(function (tr) {
      [].forEach.call(tr.children, function (td, i) { if (heads[i]) td.setAttribute("data-label", heads[i]); });
    });
  });

  /* in-page sub navigation: highlight the section in view */
  var subLinks = document.querySelectorAll(".subnav a[href^='#']");
  if (subLinks.length && "IntersectionObserver" in window) {
    var map = {};
    subLinks.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var so = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        subLinks.forEach(function (a) { a.classList.remove("is-active"); a.removeAttribute("aria-current"); });
        var link = map[entry.target.id];
        if (link) {
          link.classList.add("is-active"); link.setAttribute("aria-current", "true");
          link.scrollIntoView({ block: "nearest", inline: "center", behavior: reduceMotion ? "auto" : "smooth" });
        }
      });
    }, { rootMargin: "-40% 0px -55% 0px" });
    Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) so.observe(s); });
  }

  /* count-up numbers: <span data-count="24" data-suffix="+"> */
  var counters = document.querySelectorAll("[data-count]");
  function runCount(el) {
    var target = parseFloat(el.getAttribute("data-count"));
    var suffix = el.getAttribute("data-suffix") || "";
    if (reduceMotion) { el.textContent = target + suffix; return; }
    var start = null, dur = 1400;
    function step(ts) {
      if (!start) start = ts;
      var p = Math.min((ts - start) / dur, 1);
      var eased = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(target * eased) + suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  if ("IntersectionObserver" in window) {
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { runCount(entry.target); co.unobserve(entry.target); }
      });
    }, { threshold: 0.4 });
    counters.forEach(function (el) { co.observe(el); });
  } else {
    counters.forEach(runCount);
  }
})();
