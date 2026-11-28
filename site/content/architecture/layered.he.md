# ארכיטקטורת שכבות (Layered / N-tier)

> [!idea] ארכיטקטורת שכבות מערימה קוד לפי **תפקיד טכני**: presentation למעלה, חוקי עסק באמצע, גישה לנתונים למטה. כל שכבה קוראת רק לשכבה שמתחתיה.

> [!analogy] היררכיה בחברה: שירות לקוחות מקבל בקשות, התפעול עושה את העבודה, המחסן מאחסן. לקוחות אף פעם לא נכנסים ישר למחסן.

מפצלים את האפליקציה לשכבות אופקיות. כל שכבה קוראת רק לשכבה ש**ישירות מתחתיה**.

```text
Presentation  (controllers, request parsing, HTTP status codes)
     ↓
Business      (rules, validation, workflows)
     ↓
Data          (repositories, SQL, ORM)
```

## הקוד

ארבעה קבצים קטנים, אחד לכל שכבה, ועוד `models.py`:

@include examples/layered/models.py

@include examples/layered/data.py

@include examples/layered/business.py

@include examples/layered/presentation.py

@include examples/layered/main.py

## החוזקות

- כולם כבר מכירים אותה, קליטה של אנשים חדשים היא טריוויאלית.
- מתאימה מצוין לאפליקציות עתירות CRUD.
- קל למצוא "איפה X יושב".

## איפה זה כואב

- **ה-Business תלוי ב-Data.** `business.py` מייבא את `OrderRepository` ישירות. כדי להחליף אחסון, או לבדוק את החוקים בלי מסד נתונים, צריך לגעת בקוד העסקי.
- **Services אנמיים.** הלוגיקה גולשת למחלקות `*Service` ענקיות מלאות ב-if-ים, בזמן שה-models הם סתם שקית של שדות.
- **שינויים שכבה אחרי שכבה.** עריכה של פיצ'ר אחד נוגעת ב-3-4 תיקיות.
- **שכבות מעבר.** ב-CRUD פשוט, שכבת ה-business רק מעבירה קריאות הלאה.

## משפרים בלי לצאת מ-Layered

1. גורמים ל-`business.py` להיות תלוי ב-`Protocol` ולא ב-repository הקונקרטי. (זה הצעד הראשון לכיוון Hexagonal.)
2. שומרים על controllers דקים, בלי חוקים בתוכם.
3. שמים התנהגות על ה-model (`order.mark_paid()`), לא רק ב-services.

> **משתמשים בה כש**הדומיין פשוט והצוות רוצה מהירות. **עוברים הלאה כש**אי אפשר לבדוק חוקים בלי ה-DB, או כשה-services מתחילים לקרוא זה לזה בסבך.

```quiz
Q: מהי החולשה הקלאסית של ארכיטקטורת שכבות?
- היא לא יודעת לטפל ב-HTTP
+ שכבת ה-business תלויה בשכבת ה-data, מה שמצמיד את החוקים לאחסון
- היא צריכה מעט מדי קבצים
? Hexagonal ו-Onion הופכות את החץ הזה.

Q: מה שייך לשכבת ה-presentation?
+ הפיכת גוף בקשה לקריאה, ומיפוי שגיאות ל-status codes
- הפעלת חוקי הנחה
- כתיבת SQL
? חוקים שייכים ל-business, ו-SQL ל-data.

Q: שינוי בפיצ'ר אחד נוגע בתיקיות controller, service ו-repository. זה סימן ל...
+ ארגון שכבה אחרי שכבה (כדאי לשקול vertical slices)
- באג
- עיצוב טוב
? קיבוץ לפי פיצ'ר מרכז את השינויים במקום אחד.
```
