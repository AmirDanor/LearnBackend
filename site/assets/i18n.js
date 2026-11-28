/* UI strings per language. Page CONTENT is not here: it lives in content/<section>/<topic>[.<lang>].md.
   To add a language: add a block here, add `title_xx`/`summary_xx` in manifest.json, add *.xx.md pages.
   Missing translations fall back to English automatically. */
window.I18N = {
  en: {
    name: "English", other: "עברית", dir: "ltr",
    search: "Search topics…", home: "Home", loading: "Loading…",
    readFirst: "Read first", next: "Next", prev: "Previous", markDone: "Mark as complete", done: "Completed ✓",
    progress: (n, t) => `${n} of ${t} topics completed`, start: "Start learning",
    notTranslated: "This page isn't translated yet. Showing the English version.",
    callouts: { idea: "Key idea", analogy: "Think of it like this", warn: "Watch out", try: "Try it", remember: "Remember" },
    quiz: "Check your understanding", correct: "Correct!", wrong: "Not quite.", score: (a, b) => `${a} / ${b} correct`,
    listen: "Listen", pause: "Pause", resume: "Resume", stop: "Stop", speed: "Speed", codeSkip: "Code example.",
    noVoice: (l) => `No ${l === "he" ? "Hebrew" : "English"} voice is installed on this device. Add one in Windows: Settings → Time & language → Speech.`,
    copy: "copy", copied: "copied", theme: "Toggle theme", missing: "Could not load this page",
  },
  he: {
    name: "עברית", other: "English", dir: "rtl",
    search: "חיפוש נושאים…", home: "בית", loading: "טוען…",
    readFirst: "קראו קודם", next: "הבא", prev: "הקודם", markDone: "סמן כהושלם", done: "הושלם ✓",
    progress: (n, t) => `${n} מתוך ${t} נושאים הושלמו`, start: "בואו נתחיל",
    notTranslated: "דף זה טרם תורגם. מוצגת הגרסה באנגלית.",
    callouts: { idea: "הרעיון המרכזי", analogy: "תחשבו על זה ככה", warn: "שימו לב", try: "נסו בעצמכם", remember: "כדאי לזכור" },
    quiz: "בדקו את ההבנה", correct: "נכון!", wrong: "לא בדיוק.", score: (a, b) => `${a} / ${b} נכונות`,
    listen: "האזנה", pause: "השהיה", resume: "המשך", stop: "עצירה", speed: "מהירות", codeSkip: "דוגמת קוד.",
    noVoice: (l) => `לא מותקן במחשב קול ${l === "he" ? "בעברית" : "באנגלית"}. אפשר להוסיף ב-Windows: הגדרות ← זמן ושפה ← דיבור.`,
    copy: "העתק", copied: "הועתק", theme: "החלפת ערכת נושא", missing: "לא ניתן לטעון את הדף",
  },
};
