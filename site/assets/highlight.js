/* Minimal regex syntax highlighter. No dependencies.
   To support a new language: add an entry to LANGS (rules are tried in order, first match wins). */
(function () {
  const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const words = (list) => "\\b(?:" + list.join("|") + ")\\b";

  const PY_KW = ("False None True and as assert async await break class continue def del elif else except finally for " +
    "from global if import in is lambda nonlocal not or pass raise return try while with yield match case self cls").split(" ");
  const CS_KW = ("abstract as async await base bool break case catch char class const continue decimal default delegate do double " +
    "else enum event false finally float for foreach if in int interface internal is lock long namespace new null object " +
    "out override private protected public readonly record ref return sealed short static string struct switch this throw " +
    "true try using var virtual void while yield").split(" ");

  const LANGS = {
    python: [
      ["com", "#.*"],
      ["str", "[rRbBfFuU]{0,2}(?:\"\"\"[\\s\\S]*?\"\"\"|'''[\\s\\S]*?''')"],
      ["str", "[rRbBfFuU]{0,2}(?:\"(?:\\\\.|[^\"\\\\\\n])*\"|'(?:\\\\.|[^'\\\\\\n])*')"],
      ["deco", "@[A-Za-z_][\\w.]*"],
      ["kw", words(PY_KW)],
      ["num", "\\b\\d[\\d_]*(?:\\.\\d+)?(?:e[+-]?\\d+)?\\b"],
      ["fn", "\\b[A-Za-z_]\\w*(?=\\()"],
    ],
    csharp: [
      ["com", "//.*|/\\*[\\s\\S]*?\\*/"],
      ["str", "\\$?@?\"(?:\\\\.|[^\"\\\\\\n])*\""],
      ["deco", "\\[[A-Z]\\w*(?:\\([^\\)]*\\))?\\]"],
      ["kw", words(CS_KW)],
      ["num", "\\b\\d[\\d_]*(?:\\.\\d+)?[mMfFdDlL]?\\b"],
      ["fn", "\\b[A-Za-z_]\\w*(?=[(<])"],
    ],
    json: [
      ["fn", "\"(?:\\\\.|[^\"\\\\])*\"(?=\\s*:)"],
      ["str", "\"(?:\\\\.|[^\"\\\\])*\""],
      ["kw", "\\b(?:true|false|null)\\b"],
      ["num", "-?\\b\\d+(?:\\.\\d+)?\\b"],
    ],
    bash: [
      ["com", "#.*"],
      ["str", "\"(?:\\\\.|[^\"\\\\])*\"|'[^']*'"],
      ["kw", words("if then else fi for do done while case esac function export".split(" "))],
      ["fn", "^\\s*(?:\\$ )?(?:pip|python|py|uv|pytest|git|cd|ls|npm|docker)\\b"],
    ],
  };
  LANGS.py = LANGS.python; LANGS.cs = LANGS.csharp; LANGS.sh = LANGS.bash;
  LANGS.powershell = LANGS.bash; LANGS.shell = LANGS.bash;

  const cache = {};
  function compile(lang) {
    if (!cache[lang]) {
      const rules = LANGS[lang];
      cache[lang] = { rules, re: new RegExp(rules.map((r) => "(" + r[1] + ")").join("|"), "gm") };
    }
    return cache[lang];
  }

  window.highlight = function (code, lang) {
    if (!LANGS[lang]) return esc(code);
    const { rules, re } = compile(lang);
    let out = "", last = 0, m;
    re.lastIndex = 0;
    while ((m = re.exec(code))) {
      if (m[0] === "") { re.lastIndex++; continue; }
      let idx = 1;
      while (m[idx] === undefined) idx++;
      out += esc(code.slice(last, m.index)) + `<span class="tk-${rules[idx - 1][0]}">${esc(m[0])}</span>`;
      last = m.index + m[0].length;
    }
    return out + esc(code.slice(last));
  };
})();
