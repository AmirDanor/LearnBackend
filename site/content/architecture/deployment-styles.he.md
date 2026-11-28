# Monolith, modular monolith, microservices

> [!idea] מבנה הקוד (שכבות, hexagonal...) ו**יחידות ה-deployment** (אפליקציה אחת או הרבה services) הן שתי בחירות שונות. ‏Modular monolith נותן לכם גבולות ברורים היום, ואפשרות לפצל מחר.

> [!analogy] בניין גדול אחד עם משרדים נפרדים ונעולים (modular monolith) לעומת כמה בניינים בכל רחבי העיר (microservices). האפשרות השנייה הגיונית רק כשצוותים או עומסים באמת צריכים בניינים נפרדים, כי עכשיו צריך כבישים, טלפונים ואבטחה ביניהם.

העמודים הקודמים עסקו ב**מבנה הקוד**. העמוד הזה עוסק ב**יחידות deployment**. אלה בחירות בלתי תלויות: אפשר לקבל monolith עם clean architecture, או בלגן סבוך של microservices.

| | Monolith | Modular monolith | Microservices |
| --- | --- | --- | --- |
| נפרס כ | יחידה אחת | יחידה אחת | הרבה יחידות |
| גבולות פנימיים | אין אכיפה | מודולים קפדניים, רק דרך APIs ציבוריים | APIs ברשת / events |
| נתונים | schema משותף אחד | schema לכל מודול (לפי מוסכמה) | מסד נתונים לכל service |
| קריאות | קריאות לפונקציות | קריאות לפונקציות דרך ממשק המודול | HTTP/gRPC/הודעות |
| החלק הקשה | Big ball of mud | משמעת | מערכות מבוזרות |

## המלצה

**התחילו כ-modular monolith.** כל מודול הוא הבעלים של הנתונים שלו וחושף ממשק ציבורי קטן; מודולים אחרים לא רשאים לייבא את הפנימיות שלו.

```text
orders/            ← module
  api.py           ← the ONLY file other modules may import
  _domain.py, _db.py, ...
billing/
  api.py
```

בהמשך, מודול שיש לו צוות משלו או צורך בסקיילינג משלו יכול להפוך ל-service, כשהקריאות לפונקציות דרך `api.py` מוחלפות בקריאת רשת. מכיוון שהגבול כבר קיים, זה שינוי קטן ולא כתיבה מחדש.

## המחיר של microservices (תהיו כנים לגביו)

- כשלי רשת, latency, ‏retries ו-timeouts בכל מקום.
- אין transactions בין services: צריך sagas ו-idempotency (ראו [Event-driven](#/distributed/event-driven)).
- עומס תפעולי: צינורות deployment, ‏tracing, ‏APIs עם גרסאות, ‏service discovery.
- ‏joins של נתונים הופכים לקריאות API.

הם שווים את זה בשביל **סקיילינג עצמאי של צוותים** ו**deployment/סקיילינג עצמאי של נקודות חמות**. הם אינם אסטרטגיה לאיכות קוד.

## Bounded contexts הם קו החיתוך

איפה מפצלים מודולים או services? לאורך [Bounded contexts](#/ddd/strategic), ולא לאורך שכבות טכניות. "Orders", ‏"Billing", ‏"Shipping", אף פעם לא "Controllers" או "Database service".

```quiz
Q: מוצר חדש וצוות קטן. מהי נקודת ההתחלה המומלצת?
- עשרים microservices
+ ‏Modular monolith
- קובץ בודד
? שומרים על גבולות בלי המחיר של מערכות מבוזרות.

Q: לפי מה כדאי שגבולות המודולים או ה-services ילכו?
- שכבות טכניות
+ ‏Bounded contexts
- סדר אלפביתי
? ‏Orders, ‏Billing, ‏Shipping, ולא Controllers או Database service.

Q: מהו מחיר אמיתי של microservices?
- ‏joins פשוטים
+ אין transactions בין services: צריך sagas ו-idempotency
- פחות deployments
? בעיות רשת ועקביות מופיעות בכל מקום.
```
