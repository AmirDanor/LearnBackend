# Tactical DDD

> [!idea] ‏Tactical DDD נותן לכם אבני בניין למודל **בתוך** context אחד: **Value objects** (שווים לפי ערך), **Entities** (בעלי זהות), **Aggregates** (גבול עקביות עם דלת אחת, ה-Root), ו-**Domain events** (עובדות שקרו).

> [!analogy] ‏Aggregate הוא כמו סל קניות בקופה: מוסרים את כל הסל לקופאית (ה-Root). אף אחד לא מושיט יד פנימה מהצד ומוציא פריט באמצע הסריקה, וכך הסכום נשאר אמין.

אבני הבניין למידול **בתוך Bounded context אחד**.

| אבן בניין | זהות? | ניתן לשינוי? | משמעות בשורה אחת |
| --- | --- | --- | --- |
| Value object | לא (שווה לפי ערך) | לא | מדידה או תיאור: `Money`, ‏`Email`, ‏`DateRange` |
| Entity | כן | כן | משהו שעוקבים אחריו לאורך זמן: `Customer`, ‏`OrderLine` |
| Aggregate | ל-Root יש זהות | רק דרך ה-Root | אשכול אובייקטים שמשתנה כיחידה אחת ושומר על invariants |
| Domain event | לא | לא | עובדה שקרתה: `OrderPlaced` |
| Domain service | לא | חסר state | כלל שחוצה כמה Aggregates |
| Repository | | | גישה לאגרגטים בסגנון אוסף (אחד לכל Aggregate root) |
| Factory | | | לוגיקת יצירה מורכבת |

## Value object

בלתי ניתן לשינוי (immutable), מאמת את עצמו ביצירה, ומושווה לפי ערך. פותר את "primitive obsession" (העברת `int` של סנטים ו-`str` של מטבעות גולמיים בכל מקום).

@include examples/ddd/money.py

## Aggregate ו-Domain events

ה-Aggregate root הוא **הדלת היחידה פנימה**. קוד חיצוני לא יכול להוסיף שורה להזמנה שכבר בוצעה, כי ה-Root מסרב. הכללים ("invariants") נאכפים במקום אחד.

@include examples/ddd/order.py

@include examples/ddd/main.py

### כללי אצבע לתכנון Aggregate

1. **הגנו על invariants אמיתיים**, ותו לא. אגרגטים קטנים עדיפים על גדולים.
2. **Transaction אחד = Aggregate אחד.** בין אגרגטים משתמשים ב-eventual consistency באמצעות domain events.
3. **מתייחסים לאגרגטים אחרים לפי ID**, לא לפי אובייקט (`customer_id: str`, ולא `customer: Customer`).
4. **טוענים ושומרים את ה-Aggregate כולו** דרך ה-Repository שלו.

## התנהגות, לא setters

`order.place()` מבטא כוונה בשפה האחידה (ubiquitous language) ואוכף כללים. `order.status = "PLACED"` לא. מודל שבו האובייקטים הם רק שקיות נתונים והלוגיקה יושבת במחלקות `*Service` נקרא **Anemic domain model**, והוא התבנית ש-DDD מתנגד לה.

## איפה זה גר?

בטבעת הפנימית ביותר של [hexagonal, onion או clean](#/architecture/overview): ‏Python טהור, בלי imports של framework. ‏Domain events מתפרסמים בידי שכבת ה-application אחרי השמירה, רצוי באמצעות [Outbox pattern](#/distributed/event-driven).

## טיפים ל-Python

- ‏`@dataclass(frozen=True)` הוא Value object כמעט בחינם.
- השתמשו ב-`Protocol` או ב-`ABC` לממשקי Repository.
- ‏Pydantic מעולה בקצה (קלט API), אבל שמרו את ה-domain על מחלקות פשוטות, כדי שכללי הוולידציה לא יהיו קשורים לספרייה.

```quiz
Q: מה צריך להיות Value object?
- ‏Customer
+ ‏Money(1500, "USD")
- ‏Order
? ל-Money אין זהות, והוא מושווה לפי ערך.

Q: קוד חיצוני רוצה להוסיף שורה להזמנה שכבר בוצעה. מה קורה ב-Aggregate טוב?
- זה עובד בשקט
+ ה-Root דוחה את זה, ובכך שומר על ה-invariants שלו
- מסד הנתונים מסרב
? כל השינויים עוברים דרך המתודות של ה-Root.

Q: איך Aggregate צריך להתייחס ל-Aggregate אחר?
- על ידי החזקת האובייקט המלא
+ לפי ה-ID שלו
- דרך משתנה גלובלי
? כך האגרגטים נשארים קטנים ועקביים באופן עצמאי.
```
