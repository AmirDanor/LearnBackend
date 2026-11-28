/* Text-to-speech ("Listen") using the browser's built-in Web Speech API.
   Free, offline-capable, and nothing leaves the computer: voices are the ones installed in the OS.
   Reads prose only: code blocks are announced, diagrams are read via their captions. */
(function () {
  const synth = window.speechSynthesis;
  const supported = !!synth && "SpeechSynthesisUtterance" in window;
  let items = [], index = 0, state = "idle", token = 0, rate = 1, ui = null, pageLang = "en", bar = null;

  const matches = (v, lang) => {
    const l = v.lang.toLowerCase().replace("_", "-");
    return l === lang || l.startsWith(lang + "-") || (lang === "he" && l.startsWith("iw"));
  };
  function pickVoice(lang) {
    const found = synth.getVoices().filter((v) => matches(v, lang));
    return found.find((v) => v.localService) || found[0] || null;
  }

  /* Collect readable pieces in document order. */
  function collect(root) {
    const out = [];
    root.querySelectorAll("h1,h2,h3,p,li,.callout .label,.q-text,figcaption,.codeblock,table").forEach((el) => {
      if (el.closest(".tts, .done-row, .pager, .banner")) return;
      if (el.matches("p,li") && el.closest(".codeblock")) return;
      let text;
      if (el.matches(".codeblock")) text = ui.codeSkip;
      else if (el.matches("table")) text = [...el.rows].map((r) => [...r.cells].map((c) => c.textContent.trim()).join(", ")).join(". ");
      else text = el.textContent.trim();
      if (text) out.push({ el, text });
    });
    return out;
  }

  function mark(el) {
    document.querySelectorAll(".speaking").forEach((e) => e.classList.remove("speaking"));
    if (el) { el.classList.add("speaking"); el.scrollIntoView({ block: "center", behavior: "smooth" }); }
  }

  function speak(i) {
    if (i >= items.length) return finish();
    index = i;
    const my = token;
    const u = new SpeechSynthesisUtterance(items[i].text);
    const v = pickVoice(pageLang);
    if (v) u.voice = v;
    u.lang = v ? v.lang : pageLang === "he" ? "he-IL" : "en-US";
    u.rate = rate;
    u.onstart = () => my === token && mark(items[i].el);
    u.onend = () => my === token && state === "playing" && speak(i + 1);
    u.onerror = () => my === token && state === "playing" && speak(i + 1);
    synth.speak(u);
  }

  function finish() { state = "idle"; mark(null); render(); }
  function stop() { token++; if (supported) synth.cancel(); state = "idle"; mark(null); if (bar) render(); }

  function play() {
    if (state === "paused") { synth.resume(); state = "playing"; return render(); }
    if (!pickVoice(pageLang)) { bar.querySelector(".tts-msg").textContent = ui.noVoice(pageLang); return; }
    token++; synth.cancel();
    state = "playing"; render();
    speak(index >= items.length ? 0 : index);
  }
  function pause() { synth.pause(); state = "paused"; render(); }
  function restartCurrent() { if (state === "playing") { token++; synth.cancel(); speak(index); } }

  function render() {
    if (!bar) return;
    const b = bar.querySelector("[data-tts=toggle]");
    b.textContent = state === "playing" ? "⏸ " + ui.pause : state === "paused" ? "▶ " + ui.resume : "🔊 " + ui.listen;
    bar.querySelector("[data-tts=stop]").hidden = state === "idle";
    if (state !== "idle") bar.querySelector(".tts-msg").textContent = "";
  }

  window.TTS = {
    stop,
    mount(root, lang, strings) {
      stop(); bar = null;
      if (!supported) return;
      ui = strings; pageLang = lang; index = 0;
      const h1 = root.querySelector("h1");
      bar = document.createElement("div");
      bar.className = "tts";
      bar.innerHTML = `<button data-tts="toggle" class="pill"></button><button data-tts="stop" class="pill" hidden>⏹ ${ui.stop}</button>` +
        `<select data-tts="rate" class="pill" aria-label="${ui.speed}"><option value="0.8">0.8×</option><option value="1" selected>1×</option>` +
        `<option value="1.25">1.25×</option><option value="1.5">1.5×</option></select><span class="tts-msg"></span>`;
      (h1 ? h1.after(bar) : root.prepend(bar));
      items = collect(root);
      bar.querySelector("[data-tts=toggle]").onclick = () => (state === "playing" ? pause() : play());
      bar.querySelector("[data-tts=stop]").onclick = stop;
      bar.querySelector("[data-tts=rate]").onchange = (e) => { rate = +e.target.value; restartCurrent(); };
      bar.querySelector("[data-tts=rate]").value = String(rate);
      render();
    },
  };
  window.addEventListener("beforeunload", () => supported && synth.cancel());
})();
