# pip, venv ואריזה (Packaging)

> [!idea] **pip** מוריד *distributions* (קבצי wheel או ארכיוני מקור) מ-index (‏PyPI) ופורס אותם בתיקיית **site-packages**. **סביבה וירטואלית** (virtual environment) היא פשוט עותק פרטי של אותו מבנה, כך שלכל פרויקט יש גרסאות Dependency משלו.

> [!analogy] venv הוא ארגז כלים נפרד לכל פרויקט. בלי זה, כל הפרויקטים חולקים ארגז אחד, ושדרוג מברג בשביל פרויקט A שובר את פרויקט B.

## מה ש-`import` רואה

הריצו כדי לבדוק את הסביבה שלכם (קריאה בלבד):

@include examples/py_internals/imports_and_paths.py

עובדות מפתח: Python בודקת את `sys.modules` (המטמון), ואז כל תיקייה ב-`sys.path` לפי הסדר. `pip install` מעתיק קבצים לתיקיית `site-packages` של המפרש **הפעיל**.

## סביבות וירטואליות (Virtual environments)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install requests
python -m pip freeze > requirements.txt
```

- תמיד השתמשו ב-`python -m pip`, כדי להיות בטוחים ה-pip של איזה מפרש רץ.
- venv הוא תיקייה: `pyvenv.cfg` + `Scripts/` (או `bin/`) + `Lib/site-packages`. אפשר למחוק וליצור מחדש בחופשיות, ואין לעשות לה commit.

## Wheel מול מקור (source)

| | Wheel (`.whl`) | sdist (`.tar.gz`) |
| --- | --- | --- |
| תוכן | קבצים שנבנו מראש | מקור + הוראות בנייה |
| התקנה | רק פריסה (unzip): מהיר | שלב בנייה (ייתכן שיידרש מהדר C) |
| דוגמה ל-tag | `cp313-win_amd64` | לא רלוונטי |

שגיאות “Failed building wheel” אומרות בדרך כלל שאין wheel מתאים לגרסת ה-Python וה-OS שלכם, ולכן pip ניסה לקמפל מהמקור.

## תיאור פרויקט: `pyproject.toml`

```text
[project]
name = "handbook-demo"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["httpx>=0.27", "pydantic>=2"]

[project.optional-dependencies]
dev = ["pytest", "ruff"]

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"
```

הקובץ הסטנדרטי הזה החליף את `setup.py`. את הפרויקט שלכם מתקינים במצב editable עם `pip install -e .[dev]`.

## ניהול Dependencies: בחרו אחד

| כלי | יתרון |
| --- | --- |
| `pip` + `requirements.txt` | מובנה, פשוט |
| `uv` | מהיר במיוחד (Rust). תואם ל-pip, מנהל גרסאות Python ו-lock files |
| `poetry` / `pdm` / `hatch` | זרימות עבודה של פרויקט + Lock file + פרסום |
| `pip-tools` | מייצר `requirements.txt` נעול מקבצים רפויים |

> [!remember] נעלו גרסאות מדויקות ב**אפליקציות** (פריסות ברות שחזור, באמצעות Lock file), והשתמשו בטווחים תואמים ב**ספריות**.

## בעיות נפוצות

- **“אצלי זה עובד”:** גרסאות Dependency שונות. פתרון: Lock file + venv + CI.
- **pip לא נכון:** ההתקנה הלכה ל-Python של המערכת ולא ל-venv. פתרון: `python -m pip`, ובדיקת `sys.prefix`.
- **קונפליקטים בין Dependencies:** שתי חבילות דורשות גרסאות שלא מתיישבות. `pip check` ו-`uv pip tree` מציגים את הגרף.
- **Supply chain:** התקינו רק חבילות שאתם סומכים עליהן, השתמשו ב-lock files עם hash לפרודקשן, ובדקו typosquats (שמות שדומים לחבילות לגיטימיות).

```quiz
Q: למה להריץ `python -m pip install x` ולא `pip install x`?
- זה מהיר יותר
+ זה מבטיח שמתקינים אל המפרש שבו אתם באמת משתמשים
- זה מדלג על בדיקות Dependency
? ל-`pip` חשוף עשוי להיות שייך ל-Python אחר שנמצא ב-PATH.

Q: מה סביבה וירטואלית נותנת לכם?
- Python מהיר יותר
+ site-packages מבודד לכל פרויקט
- מערכת הפעלה נפרדת
? Dependencies של פרויקטים שונים לא יכולים להתנגש.

Q: "Failed building wheel for X" אומר ככל הנראה...
+ אין wheel מוכן שמתאים לפלטפורמה/ל-Python שלכם, ולכן pip ניסה לקמפל מהמקור
- X הוצא משימוש
- ה-venv שלכם פגום
? התקינו מהדר/כלי בנייה, או השתמשו בגרסת Python שיש לה wheels.
```
