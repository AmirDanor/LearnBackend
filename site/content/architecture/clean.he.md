# Clean Architecture

> [!idea] Clean Architecture מוסיפה דבר אחד על hexagonal/onion: כל **Use case** הוא יחידה מהשורה הראשונה, והתוצאות יוצאות מהליבה דרך **Output boundary** (‏Presenter) ולא מוחזרות כנתונים בצורה של web.

> [!analogy] הזמנה במסעדה: המלצר (Controller) מביא פתק בפורמט אחיד, המטבח (Use case) מבשל, ותחנת הגשה (Presenter) מחליטה איך המנה תוצג. למטבח לא אכפת אם המנה תגיע בצלחת או בקופסה.

רוברט סי. מרטין ("הדוד בוב"), 2012. שילוב של hexagonal, onion וגישות נוספות, עם שכבת **Use case** ברורה מאוד וכלל לגבי האופן שבו נתונים חוצים גבולות.

```text
 4  Frameworks & drivers   web framework, DB driver, UI
 3  Interface adapters     controllers, presenters, gateways
 2  Use cases              application-specific rules (interactors)
 1  Entities               enterprise-wide business rules
         dependencies point  4 → 3 → 2 → 1
```

## התוספות שכדאי להכיר

1. **Use cases הם אזרחים מהשורה הראשונה.** מחלקה אחת לכל Use case (‏`PlaceOrderInteractor`). רשימת התיקיות נקראת כמו רשימת הפיצ'רים של המערכת.
2. **Input ו-Output boundaries.** ה-Use case מקבל DTO פשוט של בקשה, ושולח DTO פשוט של תשובה אל **Output boundary** (‏Presenter). הוא לא *מחזיר* נתונים בצורת HTTP, ולכן הליבה לא יודעת אם התשובה תהפוך ל-JSON, ל-HTML או לשורה ב-CLI.
3. **נתונים שחוצים גבול הם DTOs פשוטים**, אף פעם לא שורות ORM או אובייקטים של framework.

## הקוד

@include examples/clean/entities.py

@include examples/clean/use_cases.py

@include examples/clean/interface_adapters.py

@include examples/clean/main.py

בואו נעקוב אחרי בקשה אחת: `controller.post` ← בונה `PlaceOrderInput` ← ה-Interactor מריץ את הכללים ← קורא ל-`presenter.present(PlaceOrderOutput)` ← ה-Presenter מעצב status code ו-JSON. מחליפים את `JsonPresenter` ב-Presenter של HTML, והליבה נשארת בלי שינוי.

## מתי זה שווה את זה

- מערכות לטווח ארוך, שבהן ה-frameworks עוד ישתנו.
- הרבה ערוצי הפעלה (REST + CLI + jobs).
- צוותים שמרוויחים ממבנה "צועק", שבו ה-Use cases נראים לעין.

## מתי זה מוגזם

אפליקציית ניהול CRUD לא צריכה Presenters ושלוש גרסאות של אותו DTO. צוותים רבים משתמשים ב**גרסה קלה יותר**: פונקציות Use case שמחזירות DTOs, בלי Output boundary. זה לגמרי סביר.

## הערה ל-C#

מבנה טיפוסי של solution: ‏`Domain`, ‏`Application` (‏Use cases, ממשקים), ‏`Infrastructure`, ‏`WebApi`. ‏MediatR handlers הם בדרך כלל ה-"Interactor", וה-requests של MediatR הם ה-DTOs של הקלט.

```quiz
Q: מה עושה Presenter ב-Clean Architecture?
- מדבר עם מסד הנתונים
+ ממיר את ה-DTO של הפלט מה-Use case ל-view model (‏JSON, ‏HTML, טקסט ל-CLI)
- מאמת סיסמאות
? הוא משאיר את פורמט התשובה מחוץ לליבה.

Q: מה מותר לעבור בין המעגלים?
- שורות ORM ואובייקטים של framework
+ DTOs פשוטים / מבני נתונים פשוטים
- חיבורים פתוחים למסד נתונים
? כך המעגלים הפנימיים נשארים בלתי תלויים בטכנולוגיה החיצונית.

Q: האם Clean Architecture מלאה תמיד שווה את המאמץ?
- כן
+ לא, לעיתים גרסה קלה (פונקציות Use case שמחזירות DTOs) מספיקה
- רק ב-microservices
? בחרו את המשקל שמתאים לפרויקט.
```
