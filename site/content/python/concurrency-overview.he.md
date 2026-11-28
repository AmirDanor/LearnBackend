# Concurrency מול Parallelism

> [!idea] **Concurrency** (מקביליות לסירוגין) = להתמודד עם הרבה דברים ביחד (לפי תור). **Parallelism** (מקביליות אמיתית) = לעשות הרבה דברים באותו רגע בדיוק (דורש כמה ליבות CPU). בוחרים כלי לפי שאלה אחת: *האם התוכנית שלי בעיקר מחכה, או בעיקר מחשבת?*

> [!analogy] טבח אחד שמבשל שלוש מנות: קוצץ בזמן שהמים רותחים, מערבב בזמן שהתנור מתחמם. זו **Concurrency**: אדם אחד שעובר בין משימות בכל פעם שמשהו מחכה. שלושה טבחים בשלושה מטבחים זו **Parallelism**.

## ההחלטה

| צוואר הבקבוק שלכם | דוגמאות | משתמשים ב- | למה |
| --- | --- | --- | --- |
| המתנה לרשת/דיסק (I/O-bound) | קריאות HTTP, שאילתות DB, קבצים | `asyncio` (או Threads) | המתנה לא עולה כלום; מחפיפים את ההמתנות |
| חישוב כבד (CPU-bound) | עיבוד תמונה, חישובים מספריים | `multiprocessing` / `ProcessPoolExecutor` | Processes נפרדים בורחים מה-[GIL](#/python/gil) |
| ספרייה חוסמת שאי אפשר לשנות | SDK ישן | Threads / `asyncio.to_thread` | מעביר את הקריאה החוסמת מחוץ ל-Event loop |
| מערכים מספריים גדולים | ML, Data science | NumPy / Polars / הרחבות נייטיב | הם משחררים את ה-GIL ומשתמשים ב-SIMD/Threads מבפנים |

> [!remember] Threads ו-asyncio נותנים **Concurrency** ל-I/O. רק Processes (או Python ללא GIL, או קוד נייטיב) נותנים **Parallelism** לעבודת CPU.

## תראו את זה במו עיניכם

### I/O-bound: 10 משימות שכל אחת ממתינה 0.2 שניות

@include examples/py_concurrency/io_bound.py

הרצה סדרתית לוקחת בערך 2 שניות. Threads ו-asyncio לוקחים בערך 0.2 שניות, כי כל עשר ההמתנות חופפות. נמדד על המחשב הזה: 2.00 שניות, 0.20 שניות, 0.22 שניות.

### CPU-bound: 4 חתיכות של חישוב טהור

@include examples/py_concurrency/cpu_bound.py

כאן Threads **לא** עוזרים (1.92 שניות סדרתי מול 1.73 עם Threads) אבל Processes כן (0.84 שניות), כי לכל Process יש Interpreter משלו ו-[GIL](#/python/gil) משלו.

> [!try] הריצו את שני הסקריפטים: `python examples/py_concurrency/io_bound.py` ו-`cpu_bound.py`. שנו את `JOB` או את `WORKERS` וחזו את התוצאה *לפני* שאתם מריצים. לנחש ואז לבדוק, ככה זה נקלט.

## השוואת הכלים

| | `threading` | `asyncio` | `multiprocessing` |
| --- | --- | --- | --- |
| יחידה | OS thread | Coroutine (Task) | OS process |
| תזמון | Preemptive (מערכת ההפעלה) | Cooperative (`await`) | Preemptive (מערכת ההפעלה) |
| זיכרון | משותף | משותף | נפרד (צריך לעשות pickle לנתונים) |
| עלות ליחידה | ~8 MB של Stack | ~1 KB | ~10+ MB, התחלה איטית |
| מתרחב עד | מאות | עשרות אלפים | מספר הליבות |
| סכנה | Race conditions | קריאה חוסמת אחת מקפיאה הכול | עלות סריאליזציה |

## במצב משותף חיים הבאגים

שני Threads שמריצים `counter += 1` יכולים לאבד עדכונים, כי השורה הזו היא כמה צעדי bytecode, ואפשר לעבור בין Threads באמצע.

@include examples/py_concurrency/thread_safety.py

> [!warn] ב-CPython עדכני, הגרסה בלי Lock לעיתים קרובות *במקרה* נותנת תשובה נכונה. זה מזל, לא בטיחות. תמיד הגנו על מצב משותף ושנוי באמצעות `Lock`, או עוד יותר טוב: הימנעו משיתוף והעבירו הודעות דרך `Queue`.

## ה-API הכי קל: `concurrent.futures`

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

with ThreadPoolExecutor(10) as pool:      # I/O-bound
    results = list(pool.map(fetch, urls))

with ProcessPoolExecutor() as pool:       # CPU-bound
    results = list(pool.map(crunch, chunks))
```

אותו ממשק, ולכן החלפת אסטרטגיה היא שינוי של מילה אחת. עטפו Process pools ב-`if __name__ == "__main__":` ב-Windows/macOS.

```quiz
Q: אתם קוראים ל-50 API חיצוניים ובעיקר ממתינים לתשובות. מה הבחירה הראשונה הכי טובה?
- multiprocessing עם 50 Processes
+ asyncio (או Thread pool)
- לכתוב מחדש ב-C
? ההמתנה שולטת, ולכן חפיפת ההמתנות מספיקה והיא זולה בהרבה מ-Processes.

Q: ארבעה Threads מריצים כל אחד לולאת Python טהורה של 10 מיליון חיבורים. בהשוואה להרצה אחד אחרי השני, הזמן הכולל הוא...
- בערך פי 4 מהיר יותר
+ בערך אותו דבר (אולי קצת גרוע יותר)
- פי 4 איטי יותר, תמיד
? בגלל ה-GIL רק Thread אחד יכול להריץ Python bytecode בכל רגע.

Q: מה נותן Parallelism אמיתי לקוד Python שהוא CPU-bound?
- asyncio
- threading
+ multiprocessing
? לכל Process יש Interpreter ו-GIL משלו, ולכן הליבות רצות במקביל.
```
