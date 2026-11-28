# ארכיטקטורת Onion

> [!idea] אותו היפוך כמו ב-Hexagonal, מצויר כ**טבעות**: מודל הדומיין במרכז, אחריו Domain services, אחריהם Application services, ובחוץ התשתית. התלויות מצביעות רק פנימה.

> [!analogy] שכבות של בצל או של טירה: האוצר (הדומיין) במרכז ומוגן, וכל טבעת יכולה להסתכל פנימה, אבל המרכז אף פעם לא מסתכל החוצה.

Jeffrey Palermo, 2008. אותו היפוך כמו ב-Hexagonal, מצויר כ**טבעות קונצנטריות**. תלויות מותר להן להצביע רק **פנימה**.

@diagram onion | תלויות חוצות גבולות בין טבעות בכיוון אחד בלבד: פנימה.

## במה זה שונה מ-Hexagonal

- **הדומיין מפוצל לטבעות**: Entities במרכז, Domain services סביבם.
- **ממשק ה-Repository יושב בטבעת מודל הדומיין**, ליד ה-Entity שהוא שומר (ב-Hexagonal קוראים לזה Ports ושמים אותם בקצה ה-Application).
- טעם חזק של DDD: המרכז הוא *המודל*.

## הקוד

@include examples/onion/domain_model.py

@include examples/onion/domain_services.py

@include examples/onion/application_services.py

@include examples/onion/infrastructure.py

@include examples/onion/main.py

שימו לב ש-`DiscountPolicy` יושב בטבעת 2: זה חוק עסקי שחל על כמה שורות הזמנה, לא עניין של תשתית או של Use case.

## Hexagonal מול Onion במשפט אחד

> Hexagonal מדגישה **צדדים** (מי מניע ומי מונע). Onion מדגישה **שכבות** (מה יציב יותר ממה). בפועל צוותים משתמשים בשני השמות לאותו קוד.

## העלויות

אותו דבר כמו ב-Hexagonal: יותר קבצים, מיפוי DTO, וצורך לאכוף את הכיוון אוטומטית.

```quiz
Q: בארכיטקטורת Onion, איפה יושב ממשק ה-repository?
- בתשתית
+ בטבעת מודל הדומיין, ליד ה-Entity
- ב-UI
? הליבה היא הבעלים של החוזה, והתשתית מממשת אותו.

Q: איפה צריך לשבת חוק כמו "10% הנחה על הזמנות מעל 100" שחל על כמה שורות?
+ Domain services (טבעת 2)
- תשתית
- ה-controller
? זה חוק עסקי, לא פרט טכני.

Q: מה ההבדל מ-Hexagonal?
- אין, הן שונות לגמרי
+ בעיקר בדגש: Onion מדגישה טבעות יציבות, Hexagonal מדגישה צדדים ו-Ports
- Onion אוסרת ממשקים
? צוותים משתמשים בשני השמות כמעט לאותו קוד.
```
