# ה-GIL (Global Interpreter Lock)

> [!idea] ה-GIL הוא Mutex בתוך CPython: **רק Thread אחד יכול להריץ Python bytecode בכל רגע**, אפילו על מעבד עם 16 ליבות. Threads עדיין עוזרים כשהם *ממתינים*, כי המתנה משחררת את הנעילה.

> [!analogy] מטבח עם הרבה טבחים ותנור אחד. כולם יכולים לקצוץ ירקות או לחכות למשלוחים באותו זמן (I/O), אבל רק אחד יכול להשתמש בתנור (להריץ Python) בכל רגע נתון.

@diagram gil-timeline | למעלה: Threads של CPU-bound מתחלפים. למטה: המתנות I/O חופפות, ולכן Threads עוזרים.

## למה הוא קיים?

CPython מנהלת זיכרון באמצעות [reference counting](#/python/memory-gc). לכל אובייקט יש מונה שמתעדכן בכל השמה. אם שני Threads ישנו מונה אחד בו-זמנית, הספירה עלולה להתקלקל, ולגרום לדליפות או לקריסות. נעילה גלובלית אחת הופכת את זה לבטוח **בזול**, והקלה על כתיבת הרחבות C. המחיר: אין Parallelism של CPU בין Threads.

## על מה הוא משפיע ועל מה לא

| מצב | השפעה |
| --- | --- |
| Threads שעושים I/O של רשת/דיסק | בסדר גמור. ה-GIL משתחרר בזמן המתנה |
| Threads שעושים חישוב Python טהור | אין האצה |
| NumPy, Pandas, `hashlib`, `zlib`, והרבה הרחבות C | לעיתים קרובות משחררות את ה-GIL, ולכן Threads יכולים להתרחב |
| `multiprocessing` | לא מושפע: לכל Process יש GIL משלו |
| `asyncio` | לא מושפע: זה Thread אחד בכל מקרה |

ראיתם את זה ב-[דמו ה-CPU-bound](#/python/concurrency-overview): זמן הרצה עם Threads ≈ זמן הרצה סדרתי.

## האם ה-GIL הופך את הקוד שלי ל-thread-safe?

> [!warn] **לא.** ה-GIL מגן על הפנימיות של ה-Interpreter, לא על הלוגיקה שלכם. החלפת Thread יכולה לקרות *בין* הוראות bytecode, ו-`counter += 1` היא כמה מהן. השתמשו ב-Locks למצב משותף.

אפשר לראות את זה ב-bytecode:

@include examples/py_internals/bytecode.py

## החלפה בין Threads

ה-Interpreter מבקש מה-Thread הרץ לשחרר את ה-GIL כל **5 מילישניות** (`sys.getswitchinterval()`), או כשהוא מבצע I/O חוסם, וכך Threads מתחלפים בתורות.

## העתיד: Python ללא GIL (free-threaded)

- **Python 3.13** הציגה build *free-threaded* ניסיוני (PEP 703, `python3.13t`) שבו ה-GIL כבוי.
- **3.14** הפכה אותו לנתמך רשמית (לא עוד ניסיוני), אם כי הוא עדיין אופציונלי, עם האטה מסוימת ב-Thread יחיד ועם עבודת תאימות להרחבות שנותרה.
- כדי לבדוק על מה אתם רצים: `sys._is_gil_enabled()`.

ברוב עבודת ה-Backend היום, ה-GIL הוא לא בעיה: שרתי Web הם I/O-bound ומתרחבים עם Processes (`gunicorn -w 4`) ועם async.

## עצות מעשיות

1. I/O-bound? `asyncio` או Threads.
2. CPU-bound? `ProcessPoolExecutor`, או להעביר את הלולאה החמה ל-NumPy/Cython/Rust (PyO3).
3. צריכים Parallelism *וגם* זיכרון משותף? הציצו ב-`multiprocessing.shared_memory`, או נסו builds של free-threaded.

```quiz
Q: מה ה-GIL מבטיח?
- שהקוד שלכם thread-safe
+ שרק Thread אחד מריץ Python bytecode בכל רגע
- ש-Threads אף פעם לא רצים במקביל, אפילו ב-I/O
? הוא מגן על הפנימיות של ה-Interpreter. Race conditions בלוגיקה שלכם עדיין אפשריים, והמתנות I/O חופפות בלי בעיה.

Q: למה multiprocessing עוקף את מגבלת ה-GIL?
- הוא מכבה את ה-GIL
+ לכל Process יש Interpreter משלו ו-GIL משלו
- הוא משתמש ב-green threads
? Processes נפרדים אומרים GILs נפרדים, ולכן עבודת CPU באמת רצה במקביל.

Q: למה ה-GIL קיים ב-CPython?
+ הוא הופך את ה-reference counting לבטוח ופשוט בלי נעילות לכל אובייקט
- Python היא חד-תהליכונית בעיצובה
- כדי למנוע Deadlocks
? עדכוני Refcount קורים כל הזמן; נעילה גלובלית אחת היא דרך זולה לשמור עליהם עקביים.
```
