/* App shell. Knows nothing about specific topics: everything comes from content/manifest.json.
   Convention: topic `t` in section `s` lives at content/<s>/<t>.md (English) and content/<s>/<t>.<lang>.md (translation). */
(async function () {
  const $ = (sel) => document.querySelector(sel);
  const safe = (fn, fallback) => { try { return fn(); } catch (e) { return fallback; } };
  const manifest = await (await fetch("content/manifest.json")).json();
  const flat = manifest.sections.flatMap((s) => s.topics.map((t) => ({ ...t, section: s })));

  let lang = safe(() => localStorage.getItem("lang"), null) || ((navigator.language || "").toLowerCase().indexOf("he") === 0 ? "he" : "en");
  if (!window.I18N[lang]) lang = "en";
  const done = new Set(safe(() => JSON.parse(localStorage.getItem("done") || "[]"), []));

  window.currentUI = () => window.I18N[lang];
  const T = () => window.I18N[lang];
  const tr = (obj, key) => obj[`${key}_${lang}`] || obj[key] || "";          // title_he falls back to title
  const keyOf = (t) => `${t.section.id}/${t.id}`;
  const save = () => safe(() => localStorage.setItem("done", JSON.stringify([...done])));

  function applyLang() {
    document.documentElement.lang = lang;
    document.documentElement.dir = T().dir;
    safe(() => localStorage.setItem("lang", lang));
    $("#lang-btn").textContent = "🌐 " + T().other;
    $("#filter").placeholder = T().search;
    $("#brand-text").textContent = tr(manifest, "title");
    document.title = tr(manifest, "title");
    buildNav($("#filter").value);
  }

  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    safe(() => localStorage.setItem("theme", theme));
    $("#theme-btn").textContent = theme === "dark" ? "☀" : "🌙";
  }

  /* Sidebar: one collapsible group per section (icon + color from manifest). Open state is remembered. */
  const openSecs = new Set(safe(() => JSON.parse(localStorage.getItem("open") || "null"), null) || ["start", "architecture"]);
  const saveOpen = () => safe(() => localStorage.setItem("open", JSON.stringify([...openSecs])));

  function buildNav(filter = "") {
    const f = filter.trim().toLowerCase();
    $("#nav").innerHTML = manifest.sections.map((s) => {
      const items = s.topics.filter((t) => !f || (tr(t, "title") + " " + tr(t, "summary")).toLowerCase().includes(f));
      if (!items.length) return "";
      const n = s.topics.filter((t) => done.has(s.id + "/" + t.id)).length;
      return `<div class="nav-group ${f || openSecs.has(s.id) ? "open" : ""}" style="--sc:${s.color || "var(--accent)"}">` +
        `<button class="nav-head" data-toggle="${s.id}"><span class="chip">${s.icon || "•"}</span>` +
        `<span class="nav-title">${tr(s, "title")}</span><span class="count">${n}/${s.topics.length}</span><span class="chev">▾</span></button>` +
        `<div class="nav-items">` + items.map((t) =>
          `<a href="#/${s.id}/${t.id}" data-key="${s.id}/${t.id}" class="${done.has(s.id + "/" + t.id) ? "done" : ""} ${t.featured ? "featured" : ""}">` +
          (t.featured ? `<span class="badge">★ ${T().readFirst}</span>` : "") +
          `<span class="t-title">${tr(t, "title")}</span><span class="tick">✓</span></a>`).join("") + `</div></div>`;
    }).join("");
    markActive();
  }

  function markActive() {
    const key = location.hash.replace(/^#\//, "");
    document.querySelectorAll("#nav a").forEach((a) => a.classList.toggle("active", a.dataset.key === key));
  }

  function home() {
    const total = flat.length, n = flat.filter((t) => done.has(keyOf(t))).length;
    const first = flat[0];
    return `<section class="hero"><h1>${tr(manifest, "title")}</h1><p>${tr(manifest, "tagline")}</p>` +
      `<a class="btn" href="#/${keyOf(first)}">${T().start} ${T().dir === "rtl" ? "←" : "→"}</a><div class="stat">${T().progress(n, total)}</div></section>` +
      manifest.sections.map((s) => `<h2 class="sec-h" style="--sc:${s.color}"><span class="chip">${s.icon}</span>${tr(s, "title")}</h2><p>${tr(s, "description")}</p><div class="cards" style="--sc:${s.color}">` +
        s.topics.map((t) => `<a class="card ${t.featured ? "featured" : ""}" href="#/${s.id}/${t.id}">${t.featured ? `<em class="badge">★ ${T().readFirst}</em>` : ""}<b>${tr(t, "title")}</b><span>${tr(t, "summary")}</span>` +
          `${done.has(s.id + "/" + t.id) ? '<i class="tick">✓</i>' : ""}</a>`).join("") + "</div>").join("");
  }

  async function loadMarkdown(t) {
    if (lang !== "en") {
      const r = await fetch(`content/${t.section.id}/${t.id}.${lang}.md`);
      if (r.ok) return { text: await r.text(), fallback: false };
    }
    const r = await fetch(`content/${t.section.id}/${t.id}.md`);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return { text: await r.text(), fallback: lang !== "en" };
  }

  async function route() {
    window.TTS && window.TTS.stop();
    document.body.classList.remove("menu-open");
    const key = location.hash.replace(/^#\//, "");
    const idx = flat.findIndex((t) => keyOf(t) === key);
    const el = $("#content");
    if (idx >= 0 && !openSecs.has(flat[idx].section.id)) { openSecs.add(flat[idx].section.id); saveOpen(); buildNav($("#filter").value); }
    markActive();
    window.scrollTo(0, 0);
    if (idx < 0) { $("#crumb").textContent = ""; el.innerHTML = home(); return; }
    const t = flat[idx];
    $("#crumb").textContent = `${tr(t.section, "title")}  ›  ${tr(t, "title")}`;
    try {
      const { text, fallback } = await loadMarkdown(t);
      const body = await window.renderMarkdown(text);
      const prev = flat[idx - 1], next = flat[idx + 1], rtl = T().dir === "rtl";
      const link = (x, label, cls, arrow) => x
        ? `<a class="${cls}" href="#/${keyOf(x)}"><small>${arrow[0]}${label}${arrow[1]}</small>${tr(x, "title")}</a>` : "<span></span>";
      el.innerHTML = (fallback ? `<div class="banner">${T().notTranslated}</div>` : "") + body +
        `<div class="done-row"><button class="done-btn ${done.has(key) ? "on" : ""}" data-done="${key}">${done.has(key) ? T().done : T().markDone}</button></div>` +
        `<div class="pager">${link(prev, T().prev, "prv", rtl ? ["", " →"] : ["← ", ""])}${link(next, T().next, "nxt", rtl ? ["← ", ""] : ["", " →"])}</div>`;
      document.title = `${tr(t, "title")} · ${tr(manifest, "title")}`;
      window.TTS && window.TTS.mount(el, fallback ? "en" : lang, T());
    } catch (e) {
      el.innerHTML = `<h1>${T().missing}</h1><p>${e.message} — <code>content/${t.section.id}/${t.id}.md</code></p>`;
    }
    onScroll();
  }

  /* ---------- events (delegated, so re-rendering never loses handlers) ---------- */
  document.addEventListener("click", (e) => {
    const copy = e.target.closest("[data-copy]");
    if (copy) {
      navigator.clipboard.writeText(copy.closest(".codeblock").querySelector("code").textContent);
      copy.textContent = T().copied; setTimeout(() => (copy.textContent = T().copy), 1200); return;
    }
    const tg = e.target.closest("[data-toggle]");
    if (tg) {                                                      // collapse/expand sidebar group
      const id = tg.dataset.toggle;
      openSecs.has(id) ? openSecs.delete(id) : openSecs.add(id);
      saveOpen(); buildNav($("#filter").value); return;
    }
    const opt = e.target.closest(".opt");
    if (opt && !opt.disabled) {                                   // quiz answer
      const q = opt.closest(".q");
      q.classList.add("answered");
      q.querySelectorAll(".opt").forEach((o) => { o.disabled = true; if (o.dataset.ok === "1") o.classList.add("right"); });
      if (opt.dataset.ok !== "1") opt.classList.add("wrong");
      const quiz = opt.closest(".quiz"), all = quiz.querySelectorAll(".q");
      opt.classList.add("picked");
      const answered = quiz.querySelectorAll(".q.answered").length;
      const correct = [...quiz.querySelectorAll(".opt.picked")].filter((o) => o.dataset.ok === "1").length;
      if (answered === all.length) quiz.querySelector(".score").textContent = T().score(correct, all.length);
      return;
    }
    const d = e.target.closest("[data-done]");
    if (d) {
      const k = d.dataset.done;
      done.has(k) ? done.delete(k) : done.add(k);
      save(); d.classList.toggle("on", done.has(k)); d.textContent = done.has(k) ? T().done : T().markDone; buildNav($("#filter").value);
    }
  });
  $("#filter").addEventListener("input", (e) => buildNav(e.target.value));
  $("#menu-btn").addEventListener("click", () => document.body.classList.toggle("menu-open"));
  $("#scrim").addEventListener("click", () => document.body.classList.remove("menu-open"));
  $("#lang-btn").addEventListener("click", () => { lang = lang === "en" ? "he" : "en"; applyLang(); route(); });
  $("#theme-btn").addEventListener("click", () => applyTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark"));
  window.addEventListener("hashchange", route);

  function onScroll() {
    const h = document.documentElement, max = h.scrollHeight - h.clientHeight;
    $("#progress div").style.width = max > 0 ? (h.scrollTop / max) * 100 + "%" : "0";
  }
  window.addEventListener("scroll", onScroll, { passive: true });

  applyTheme(document.documentElement.dataset.theme || "dark");
  applyLang();
  route();
})();
