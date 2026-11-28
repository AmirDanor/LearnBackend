# ספריות שימושיות

> [!idea] רק לעיתים רחוקות צריך *הרבה* ספריות, מספיקות הנכונות. הדף הזה הוא מפה לפי **המשימה שצריך לבצע**, עם בחירת ברירת מחדל לכל אחת. התחילו מאלה שמודגשות.

## Web ו-APIs

| משימה | ברירת מחדל | חלופות / הערות |
| --- | --- | --- |
| Web framework (APIs אסינכרוניים) | **FastAPI** | Starlette, Litestar. Django אם רוצים הכול מובנה, Flask למינימליסטי וסינכרוני |
| שרת ASGI | **uvicorn** | hypercorn, granian. אפשר להריץ כמה workers דרך gunicorn |
| HTTP client | **httpx** (סינכרוני + אסינכרוני) | aiohttp, requests (סינכרוני בלבד) |
| ולידציה / הגדרות | **Pydantic v2** (+ pydantic-settings) | attrs, msgspec (מהיר יותר), dataclasses |
| משימות רקע | **arq** (async) / **Celery** | RQ, Dramatiq, ו-Temporal ל-workflows |

## נתונים

| משימה | ברירת מחדל |
| --- | --- |
| ערכת כלי SQL/ORM | **SQLAlchemy 2.0** (סינכרוני ואסינכרוני) |
| Migrations | **Alembic** |
| דרייבר Postgres אסינכרוני | **asyncpg** או psycopg 3 |
| Cache / תורים | **redis-py** |
| Data frames | **Polars** (מהיר) או Pandas |

## Concurrency וביצועים

| משימה | ברירת מחדל |
| --- | --- |
| עזרי async מובנים (structured) | **anyio** (עובד עם asyncio ועם trio) |
| event loop מהיר יותר | **uvloop** (Linux/macOS) |
| ניסיונות חוזרים עם backoff | **tenacity** |
| Pools של תהליכים/Threads | **concurrent.futures** מהספרייה הסטנדרטית |
| עבודה מספרית מקבילית | **NumPy**, **Numba**, **Cython**, ו-Rust דרך **PyO3/maturin** |
| Profiling | **py-spy** (דגימה, אפשר להתחבר לתהליך רץ), **cProfile**, **scalene** |

## איכות

| משימה | ברירת מחדל |
| --- | --- |
| בדיקות | **pytest** (+ pytest-asyncio / anyio, ו-hypothesis לבדיקות property) |
| Lint + עיצוב | **ruff** |
| בדיקת טיפוסים | **mypy** או **pyright** |
| כללי ארכיטקטורה | `ast` מהספרייה הסטנדרטית (ראו `examples/archcheck.py`) או **import-linter** |

## Observability (תצפית)

**structlog** (לוגים מובנים), **OpenTelemetry** (traces/metrics), **Sentry** (שגיאות), **prometheus-client**.

## עזרים לארכיטקטורה

- Dependency injection: קודם כול constructors פשוטים. **dependency-injector** או **FastAPI Depends** כשהחיווט מתרחב.
- אירועים/הודעות: **faststream**, **aio-pika**, **aiokafka**.
- CQRS/mediator: בדרך כלל אין צורך בספרייה, מילון של handlers מספיק (ראו את [דוגמת vertical slice](#/architecture/vertical-slice)).

> [!warn] העדיפו את **הספרייה הסטנדרטית** כשהיא מספיקה (`dataclasses`, `asyncio`, `concurrent.futures`, `sqlite3`, `logging`, `pathlib`, `argparse`). כל Dependency היא משהו שצריך לשדרג, לבדוק ולדבג.

## איך בוחרים ספרייה

1. האם היה release ופעילות commits בשנה האחרונה?
2. האם היא תומכת בגרסת ה-Python שלכם, וב-async אם צריך?
3. האם ה-API קטן ומוגדר בטיפוסים?
4. כמה Dependencies טרנזיטיביות היא גוררת איתה?
5. האם אפשר להחליף אותה ביום אחד? אם לא, הסתירו אותה מאחורי interface (‏[port](#/architecture/hexagonal)).

```quiz
Q: אתם צריכים לבצע הרבה קריאות HTTP במקביל מקוד async. מה בוחרים?
- requests
+ httpx (client אסינכרוני)
- urllib בתוך לולאת for
? requests חוסם, והיה מקפיא את ה-event loop.

Q: איפה צריך לבצע ולידציה לקלט API שאינו אמין?
+ בקצה, למשל עם מודלים של Pydantic, לפני שהוא מגיע ל-domain
- עמוק בתוך שכבת מסד הנתונים
- בשום מקום, סומכים על ה-client
? מבצעים ולידציה בגבולות, ואז עובדים עם טיפוסים אמינים בפנים.

Q: Dependency חדשה תשמש ב-3 מקומות ואולי נרצה להחליף אותה בהמשך. מה הנוהג הטוב?
- לייבא אותה ישירות בכל מקום
+ לעטוף אותה מאחורי interface קטן שבבעלותכם
- להעתיק את קוד המקור שלה לריפו
? כך ההחלפה זולה: adapter אחד משתנה ולא כל בסיס הקוד.
```
