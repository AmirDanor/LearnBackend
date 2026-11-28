# ארכיטקטורה הקסגונלית (Ports & Adapters)

> [!idea] שמים את הלוגיקה העסקית באמצע (המשושה). כל מה שהיא צריכה מהעולם החיצון מתואר ב-**Port** (ממשק). מסד הנתונים, ה-API או ה-UI האמיתיים מתחברים דרך **Adapter**.

> [!analogy] מחשב נייד עם יציאות USB-C. למחשב (הליבה) לא אכפת אם מחברים עכבר, מסך או מטען: לכל מכשיר יש Adapter משלו, והליבה מכירה רק את ה-Port.

Alistair Cockburn, 2005. דמיינו את האפליקציה כליבה עם **Ports** על הקצה שלה. כל מה שבחוץ (HTTP, מסד נתונים, Stripe, CLI, בדיקה) מתחבר דרך **Adapter**.

@diagram hexagon | ה-Adapters בחוץ מתרגמים; הליבה רואה רק Ports.

- **הצד המניע (Driving / primary):** מי *משתמש* באפליקציה. ה-Adapters קוראים ל-Use case.
- **הצד המונע (Driven / secondary):** מה האפליקציה *צריכה*. הליבה מגדירה את הממשק וה-Adapters מממשים אותו.

לצורת המשושה אין משמעות. היא רק אומרת "יש יותר מצד אחד".

## הקוד

ל-Domain אין אפילו import אחד מהפרויקט:

@include examples/hexagonal/domain.py

ה-Ports הם `Protocol`ים, לא יותר מצורות:

@include examples/hexagonal/ports.py

ה-Use case מדבר רק עם Ports:

@include examples/hexagonal/application.py

ה-Adapters מחזיקים כל פרט של העולם החיצון:

@include examples/hexagonal/adapters.py

ה-Composition Root מחבר Ports ל-Adapters, ו**בדיקה אוכפת את כלל התלות**:

@include examples/hexagonal/main.py

שימו לב מה הבדיקה עשתה: היא הפעילה את כל זרימת ביצוע ההזמנה, כולל תשלום שנדחה, **בלי מסד נתונים ובלי רשת**.

## למה זה משתלם

- בודקים את הליבה באלפיות שנייה עם fakes.
- מחליפים תשתית (SQLite → Postgres, REST → gRPC, Stripe → Adyen) על ידי כתיבת Adapter אחד.
- מוסיפים נקודת כניסה שנייה (CLI, queue consumer, job מתוזמן) בלי להעתיק לוגיקה.

## העלויות

- יותר קבצים ויותר שכבות עקיפה באפליקציות פשוטות.
- המיפוי בין אובייקטי דומיין לאובייקטי DB/API (DTOs) הוא קוד חוזר ומשעמם.
- דורשת משמעת: הכלל מתקיים רק אם משהו בודק אותו (ראו `archcheck.py`).

## הערה ל-C#

אותו מבנה: ה-Ports הם `interface`s בפרויקט ה-Application, ה-Adapters הם מחלקות בפרויקט Infrastructure, והחיבור נעשה ב-`Program.cs` עם מיכל ה-DI המובנה (`services.AddScoped<IOrderRepository, SqlOrderRepository>()`). הפניות בין פרויקטים אוכפות את הכלל בזמן קומפילציה: Domain לא מפנה לכלום.

```csharp
public interface IPaymentGateway { Task ChargeAsync(string customer, int amountCents); } // port (Application)
public sealed class StripePaymentGateway : IPaymentGateway { /* ... */ }                  // adapter (Infrastructure)
```

```quiz
Q: איזה מהבאים הוא Port מונע (driven / secondary)?
- ה-HTTP controller
+ PaymentGateway, שהליבה קוראת לו כדי לחייב כרטיס
- main.py
? Ports מונעים הם מה שהליבה צריכה מבחוץ. Controllers הם Adapters מניעים.

Q: איך בודקים את ה-Use case של ביצוע הזמנה בלי מסד נתונים?
- אי אפשר
+ מזריקים Adapters בזיכרון או fakes במקום ה-Ports
- עושים mock למפרש של Python
? זה הרווח המרכזי של Ports ו-Adapters.

Q: איפה מחברים Ports ל-Adapters?
+ ב-Composition Root (main)
- בתוך ה-Domain
- בכל Use case
? ריכוז החיבור במקום אחד משאיר את הליבה חופשית מבחירות קונקרטיות.
```
