# asyncio בפועל

> [!idea] `asyncio` מריץ **Thread אחד** שמלהטט בין הרבה Tasks. Task רץ עד שהוא פוגש `await` (נקודה שבה הוא היה צריך לחכות), ואז ה-**Event loop** עובר ל-Task אחר שמוכן לרוץ.

> [!analogy] מלצר אחד שמשרת הרבה שולחנות. הוא לוקח את ההזמנה שלכם (`await` למטבח), ובמקום לעמוד שם הוא משרת שולחנות אחרים וחוזר כשהאוכל מוכן. מלצר אחד, הרבה שולחנות, כל עוד אף אחד לא חוסם את המלצר.

## שלושת הרעיונות

1. **Coroutine:** `async def f(): ...` קריאה ל-`f()` לא מריצה אותה; היא יוצרת אובייקט Coroutine.
2. **`await`:** מריץ Coroutine ומשהה את *הנוכחי* עד שהיא מסתיימת, בזמן שאחרים רצים.
3. **Task:** Coroutine שתוזמנה לרוץ במקביל (`asyncio.create_task`, או `TaskGroup`).

```python
import asyncio

async def main():
    await asyncio.sleep(1)       # "wait without blocking anyone else"
    print("done")

asyncio.run(main())              # creates the loop, runs main, closes the loop
```

## כלל הזהב

> [!warn] **לעולם אל תחסמו את ה-Event loop.** `time.sleep(5)`, `requests.get(...)`, לולאה כבדה: כל השאר קופא בזמן שהם רצים. השתמשו ב-`await asyncio.sleep`, בספרייה אסינכרונית (`httpx`, `asyncpg`, `aiohttp`), או ב-`await asyncio.to_thread(blocking_fn)`.

## חמישה Patterns שתשתמשו בהם כל הזמן

@include examples/py_concurrency/asyncio_patterns.py

| Pattern | בשביל מה |
| --- | --- |
| `TaskGroup` | להריץ Tasks יחד; אם אחד נכשל, האחרים מבוטלים והשגיאות עולות בצורה נקייה |
| `Semaphore` | להגביל Concurrency (APIs עם Rate limit, גודל Pool של DB) |
| `asyncio.timeout()` | לעולם לא לחכות לנצח לרשת |
| `to_thread` | לקרוא לקוד חוסם בבטחה |
| `Queue` חסום בגודל | Producer/Consumer עם Back-pressure אוטומטי |

## `gather` מול `TaskGroup`

`asyncio.gather(*coros)` הוא הקלאסיקה. `TaskGroup` (מגרסה 3.11) הוא הבחירה המודרנית והבטוחה יותר: כשל מבטל את השאר ועולה כ-`ExceptionGroup`, כך שלא נשארים Tasks שרצים חצי-חצי.

## טעויות נפוצות

- שוכחים `await`: מקבלים אובייקט Coroutine ואזהרת "never awaited", והקוד לא רץ.
- משתמשים ב-`await` בתוך לולאה כשהמשימות בלתי תלויות: `for x in xs: await f(x)` הוא **סדרתי**. השתמשו ב-`gather`/`TaskGroup`.
- מערבבים דרייברים סינכרוניים של DB בתוך Handlers אסינכרוניים (חוסם את הלולאה).
- יוצרים Tasks ולא שומרים עליהם Reference: הם עלולים להימחק על ידי ה-Garbage collector באמצע הריצה. `TaskGroup` מטפל בזה.

## איפה זה מופיע

FastAPI/Starlette (שרתי ASGI כמו `uvicorn`), `httpx`, `asyncpg`, `aiokafka`, `SQLAlchemy 2.0 async`. אם אתם בונים Web APIs ב-Python מודרנית, תכתבו Handlers מסוג `async def` כל יום.

```quiz
Q: מה עושה הקוד הזה? `for url in urls: await fetch(url)`
- מביא את כל ה-URLs במקביל
+ מביא אותם אחד אחרי השני
- זורק שגיאה
? כל await מסתיים לפני שהבא מתחיל. השתמשו ב-gather או ב-TaskGroup בשביל Concurrency.

Q: בתוך פונקציה אסינכרונית אתם קוראים ל-time.sleep(2). מה קורה?
+ כל ה-Event loop קפוא למשך 2 שניות
- רק ה-Task הזה מושהה
- זה מומר אוטומטית ל-asyncio.sleep
? time.sleep חוסם את ה-Thread היחיד שמריץ את כל ה-Tasks. השתמשו ב-await asyncio.sleep(2).

Q: אתם צריכים לכל היותר 5 בקשות בו-זמנית ל-API עם Rate limit. השתמשו ב...
- asyncio.timeout
+ asyncio.Semaphore(5)
- asyncio.Queue(5)
? Semaphore מגביל כמה Tasks יכולים להיות בתוך קטע קוד בו-זמנית.
```
