/* Small Markdown renderer. No dependencies.

   Standard:  headings, paragraphs, lists, fenced code, tables, hr, **bold**, *italic*, `code`, [links](url)

   Extensions (each is one self-contained block, easy to add to):
     @include examples/x/main.py          embed a real, runnable file as a code block
     @diagram onion | optional caption    inline site/diagrams/onion.svg (themed via CSS classes)
     > [!idea] Text...                    callout. Types: idea, analogy, warn, try, remember
     ```quiz                              interactive multiple choice (format below)

   Quiz format (blank line between questions; "+" marks the correct option):
     Q: Which layer owns business rules?
     - Presentation
     + Business
     ? Explanation shown after answering.
*/
(function () {
  const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const ui = () => (window.currentUI ? window.currentUI() : window.I18N.en);
  let figures = [];

  function inline(s) {
    const stash = [];
    s = s.replace(/`([^`]+)`/g, (_, c) => { stash.push("<code>" + esc(c) + "</code>"); return "\u0000" + (stash.length - 1) + "\u0000"; });
    s = esc(s)
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/(^|[^*])\*([^*\s][^*]*)\*/g, "$1<em>$2</em>")
      .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2">$1</a>')
      .replace(/&lt;(https?:\/\/[^&]+)&gt;/g, '<a href="$1" target="_blank" rel="noopener">$1</a>');
    return s.replace(/\u0000(\d+)\u0000/g, (_, i) => stash[i]);
  }

  function codeBlock(code, lang, title) {
    return `<div class="codeblock"><div class="bar"><span>${esc(title || lang || "")}</span><button data-copy>${ui().copy}</button></div>` +
      `<pre><code>${window.highlight(code.replace(/\n$/, ""), lang)}</code></pre></div>`;
  }

  function quiz(src) {
    const qs = src.split(/\n(?=Q:)/).map((block) => {
      const lines = block.split("\n");
      const q = (lines.find((l) => l.startsWith("Q:")) || "").slice(2).trim();
      const opts = lines.filter((l) => /^[-+]\s/.test(l)).map((l) => ({ ok: l[0] === "+", text: l.slice(2).trim() }));
      const why = lines.filter((l) => l.startsWith("?")).map((l) => l.slice(1).trim()).join(" ");
      return `<div class="q"><div class="q-text">${inline(q)}</div>` +
        opts.map((o) => `<button class="opt" data-ok="${o.ok ? 1 : 0}">${inline(o.text)}</button>`).join("") +
        `<div class="why">${inline(why)}</div></div>`;
    });
    return `<div class="quiz"><h3>🧠 ${ui().quiz}</h3>${qs.join("")}<div class="score"></div></div>`;
  }

  const langOf = (path) => ({ py: "python", cs: "csharp", json: "json", sh: "bash", ps1: "bash" })[path.split(".").pop()] || "text";

  /* Async pre-pass: fetch @include files and @diagram SVGs, leave placeholders for the sync renderer. */
  async function resolveIncludes(md) {
    const lines = md.replace(/\r\n/g, "\n").split("\n");   // files saved on Windows may use CRLF
    for (let i = 0; i < lines.length; i++) {
      let m = lines[i].match(/^@include\s+(\S+)\s*$/);
      if (m) {
        try {
          const res = await fetch("/" + m[1]);
          if (!res.ok) throw new Error(res.status);
          const text = await res.text();
          lines[i] = "```" + langOf(m[1]) + " title=" + m[1].replace(/^examples\//, "") + "\n" + text.replace(/\n$/, "") + "\n```";
        } catch (e) { lines[i] = "> [!warn] Missing include: `" + m[1] + "`"; }
        continue;
      }
      m = lines[i].match(/^@diagram\s+([\w-]+)\s*(?:\|\s*(.*))?$/);
      if (m) {
        try {
          const res = await fetch(`diagrams/${m[1]}.svg`);
          if (!res.ok) throw new Error(res.status);
          figures.push(`<figure class="diagram">${await res.text()}${m[2] ? `<figcaption>${inline(m[2])}</figcaption>` : ""}</figure>`);
          lines[i] = `@@FIG${figures.length - 1}@@`;
        } catch (e) { lines[i] = "> [!warn] Missing diagram: `" + m[1] + "`"; }
      }
    }
    return lines.join("\n");
  }

  function render(md) {
    const lines = md.replace(/\r\n/g, "\n").split("\n");
    let html = "", i = 0, m;
    while (i < lines.length) {
      const line = lines[i];
      if ((m = line.match(/^```(\w*)\s*(?:title=(\S+))?\s*$/))) {
        const buf = []; i++;
        while (i < lines.length && !/^```\s*$/.test(lines[i])) buf.push(lines[i++]);
        i++;
        html += m[1] === "quiz" ? quiz(buf.join("\n")) : codeBlock(buf.join("\n"), m[1] || "text", m[2]);
        continue;
      }
      if ((m = line.match(/^@@FIG(\d+)@@$/))) { html += figures[+m[1]]; i++; continue; }
      if ((m = line.match(/^(#{1,4})\s+(.*)$/))) { html += `<h${m[1].length}>${inline(m[2])}</h${m[1].length}>`; i++; continue; }
      if (/^---+\s*$/.test(line)) { html += "<hr>"; i++; continue; }
      if (/^>/.test(line)) {
        const buf = [];
        while (i < lines.length && /^>/.test(lines[i])) buf.push(lines[i++].replace(/^>\s?/, ""));
        const c = buf[0].match(/^\[!(\w+)\]\s*(.*)$/);
        if (c) {
          buf[0] = c[2];
          const label = (ui().callouts || {})[c[1]] || c[1];
          html += `<blockquote class="callout callout-${c[1]}"><span class="label">${label}</span>${render(buf.join("\n"))}</blockquote>`;
        } else html += "<blockquote>" + render(buf.join("\n")) + "</blockquote>";
        continue;
      }
      if (/^\|.*\|\s*$/.test(line) && /^\|[\s:|-]+\|\s*$/.test(lines[i + 1] || "")) {
        const cells = (l) => l.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
        const head = cells(line); i += 2; const rows = [];
        while (i < lines.length && /^\|.*\|\s*$/.test(lines[i])) rows.push(cells(lines[i++]));
        html += "<table><thead><tr>" + head.map((c) => `<th>${inline(c)}</th>`).join("") + "</tr></thead><tbody>" +
          rows.map((r) => "<tr>" + r.map((c) => `<td>${inline(c)}</td>`).join("") + "</tr>").join("") + "</tbody></table>";
        continue;
      }
      if (/^\s*([-*]|\d+\.)\s+/.test(line)) {
        const tag = /^\s*\d+\./.test(line) ? "ol" : "ul";
        html += `<${tag}>`;
        while (i < lines.length && /^\s*([-*]|\d+\.)\s+/.test(lines[i])) {
          const nested = /^\s{2,}/.test(lines[i]);
          const text = lines[i].replace(/^\s*([-*]|\d+\.)\s+/, "");
          html += nested ? `<ul><li>${inline(text)}</li></ul>` : `<li>${inline(text)}</li>`;
          i++;
        }
        html += `</${tag}>`; continue;
      }
      if (/^\s*$/.test(line)) { i++; continue; }
      const buf = [];
      while (i < lines.length && !/^\s*$/.test(lines[i]) && !/^(```|#{1,4}\s|>|---+\s*$|@@FIG|\s*([-*]|\d+\.)\s+)/.test(lines[i])) buf.push(lines[i++]);
      html += "<p>" + inline(buf.join(" ")) + "</p>";
    }
    return html;
  }

  window.renderMarkdown = async (md) => { figures = []; return render(await resolveIncludes(md)); };
})();
