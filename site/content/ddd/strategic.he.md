# Strategic DDD

> [!idea] ‏Strategic DDD עוסק ב**חלוקת בעיה עסקית גדולה** לחלקים שלכל אחד שפה ברורה משלו (Bounded contexts), ובהסכמה על מילים שכולם משתמשים בהן, כולל הקוד (Ubiquitous language).

> [!analogy] המילה "bank" פירושה גדת נהר אצל גיאוגרף, ומוסד פיננסי אצל רואה חשבון. במקום מילון אחד מבולבל, נותנים לכל תחום מילון משלו, ומסכימים איך מתרגמים ביניהם.

‏Domain-Driven Design (אריק אוואנס, 2003) היא גישה לתוכנה שהחלק הקשה בה הוא **תחום העסק עצמו**. יש לה שני חצאים: אסטרטגי (איך מחלקים את הבעיה) ו-[טקטי](#/ddd/tactical) (איך מדגמנים כל חלק בקוד).

> אם האפליקציה שלכם היא בעיקר טפסים שכותבים לטבלאות, אתם לא צריכים DDD. אם הכללים מסובכים ומשתנים הרבה (תמחור, ביטוח, לוגיסטיקה, חיוב), זה משתלם.

## Ubiquitous language

מפתחים ומומחי תחום משתמשים ב**אותן מילים**, בשיחה *וגם* בקוד. אם העסק אומר "פוליסה פגה", יש מתודה `Policy.lapse()`, ולא `policy.setStatus(3)`.

- שנו שמות בקוד כשהשפה מתפתחת.
- מונח עם שתי משמעויות פירושו שני contexts (ראו למטה), ולא מחלקה אחת עמוסה.

## Subdomains

מחלקים את העסק לתחומים, ומשקיעים בהתאם:

| סוג | משמעות | דוגמה | אסטרטגיה |
| --- | --- | --- | --- |
| Core | היתרון התחרותי שלכם | מנוע תמחור | האנשים הטובים ביותר, ‏DDD מלא |
| Supporting | נחוץ, אבל לא ייחודי | מעקב הזמנות | פשוט, אולי פיתוח עצמי |
| Generic | בעיה פתורה | auth, ‏email, ‏payments | קונים או משתמשים בספרייה |

## Bounded context

גבול שבתוכו **המודל והשפה שלו עקביים**. "Customer" ב-Sales (מסגרת אשראי, דרגה) אינו "Customer" ב-Shipping (כתובת, טלפון). אל תבנו `Customer` ענק אחד; בנו אחד לכל context, ותרגמו בגבול.

@include examples/ddd/contexts.py

הפונקציה `recipient_from_crm` היא **Anti-corruption layer (‏ACL)**: היא מתרגמת מודל זר כך שהמוזרויות שלו (`addr_1`, ‏`tel`) לא ילכלכו את המודל הנקי שלכם.

## Context map: איך contexts קשורים

- **Shared kernel**: שני contexts חולקים מודל קטן (מסוכן, דורש תיאום).
- **Customer/supplier**: ה-upstream מספק, ה-downstream תלוי בו; הם מנהלים משא ומתן.
- **Conformist**: ה-downstream פשוט מקבל את המודל של ה-upstream.
- **Anti-corruption layer**: ה-downstream מתרגם את המודל של ה-upstream (השתמשו כשה-upstream הוא legacy או מבולגן).
- **Open host service / published language**: ה-upstream מציע API יציב ומתועד לכולם.

## הקשר לארכיטקטורה

‏Bounded context הוא באופן טבעי **מודול** של [modular monolith](#/architecture/deployment-styles), ובאופן טבעי **service** אם תפצלו בעתיד. בתוכו, השתמשו ב-hexagonal/onion/clean כדי להגן על ה-domain model.

## איך מתחילים

1. סדנת Event storming: פתקים של domain events ("Order placed", ‏"Payment failed") על ציר זמן, יחד עם מומחי תחום.
2. מקבצים את ה-events ל-Aggregates ול-contexts.
3. כותבים את הגלוסרי. שומרים אותו ב-repo.

```quiz
Q: "Customer" פירושו דברים שונים ל-Sales ול-Shipping. מה ההמלצה של DDD?
- מחלקת Customer ענקית אחת
+ מודל לכל Bounded context, עם תרגום בגבול
- לשנות את השם ל-User
? כל context שומר על מודל עקבי וממוקד.

Q: מהו Anti-corruption layer?
+ מתרגם שמונע ממודל זר או legacy לדלוף אל המודל שלכם
- חומת אש לאבטחה
- שכבת caching
? הוא שומר על המודל שלכם נקי כשמשלבים מערכות מבולגנות.

Q: איפה כדאי להשקיע את מירב מאמץ המידול?
- ב-Generic subdomains כמו login
+ ב-Core subdomain, היתרון התחרותי שלכם
- ב-Supporting subdomains
? קונים או משתמשים מחדש בחלקים הגנריים; בונים את ה-Core בקפידה.
```
