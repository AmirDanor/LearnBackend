# Vertical slice architecture

> [!idea] מארגנים את הקוד לפי **פיצ'ר** ולא לפי שכבה טכנית. כל מה שבקשה אחת צריכה (קלט, ולידציה, לוגיקה, גישה לנתונים) יושב יחד, כך ששינוי נוגע במקום אחד.

> [!analogy] פוד קורט לעומת קו חלוקה בקפטריה. בפוד קורט כל דוכן (פיצ'ר) מטפל בבישול ובתשלום שלו מקצה לקצה. סגירת דוכן אחד לא משבשת את האחרים.

ארכיטקטורות שכבתיות מקבצות קוד לפי **תפקיד טכני** (כל ה-controllers יחד, כל ה-services יחד). ב-Vertical slices מקבצים לפי **פיצ'ר**: כל מה שבקשה אחת צריכה יושב יחד.

```text
Layered                       Vertical slice
controllers/                  features/
  order_controller.py           place_order.py    ← request + validation + logic + data
  user_controller.py            cancel_order.py
services/                       register_user.py
  order_service.py
repositories/
  order_repository.py
```

## הקוד

@include examples/vertical_slice/features/place_order.py

@include examples/vertical_slice/features/cancel_order.py

@include examples/vertical_slice/main.py

הוספת פיצ'ר = הוספת קובץ אחד ורישום שלו. הסרה = מחיקת קובץ אחד. אף פיצ'ר אחר לא יכול להישבר, כי ה-slices כמעט לא חולקים כלום.

## Trade-offs

- **מעולה:** צימוד נמוך בין פיצ'רים, פחות קונפליקטים במיזוג, מחיקה קלה, וכל slice יכול לבחור גישה משלו (קריאה פשוטה יכולה לדלג על ה-domain model; כתיבה מורכבת יכולה להשתמש ב-Aggregates עשירים).
- **שימו לב:** לוגיקה משוכפלת בין slices. הוציאו כללי domain משותפים למודול משותף קטן *כשמופיע העותק השלישי*; אל תבנו מראש שכבת "common" משותפת.
- זה משתלב היטב עם CQRS (כל command וכל query הם באופן טבעי slice) ועם רעיונות מ-hexagonal *בתוך* slices מורכבים.

> Vertical slices הם ההתאמה החזקה ביותר למטרה של "קל לשינוי בידי מפתח עתידי או סוכן AI": רדיוס הפגיעה של שינוי הוא קובץ אחד.

## הערה ל-C#

אותו רעיון ב-.NET: תיקייה לכל פיצ'ר עם MediatR request, ‏handler ו-validator, או Minimal API endpoints מקובצים לפי פיצ'ר ("FastEndpoints", ‏"Carter").

```quiz
Q: מהו היתרון העיקרי של vertical slices לצוות (או לסוכן AI)?
- פחות פיצ'רים
+ רדיוס הפגיעה של שינוי הוא פיצ'ר אחד, ולכן פחות קונפליקטים ורגרסיות
- הם מבטלים את הצורך במסד נתונים
? פיצ'רים חולקים מעט, ולכן הם לא שוברים זה את זה בקלות.

Q: מה עושים אם שני slices משכפלים כלל?
- ממזגים את כל ה-slices
+ מוציאים אותו למודול domain משותף קטן, ברגע שהשכפול אמיתי
- מתעלמים ממנו לנצח
? כלל השלוש: קודם שלושה עותקים, ואז מוציאים.

Q: איך מסירים פיצ'ר?
+ מוחקים את הקובץ שלו ואת שורת הרישום
- עושים refactor לארבע שכבות
- אי אפשר
? ה-slices עצמאיים.
```
