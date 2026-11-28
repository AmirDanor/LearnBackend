# CPython והמפרש (Interpreter)

> [!idea] “Python” היא שפה. **CPython** היא התוכנה (שנכתבה ב-C) שמריצה אותה. היא לא מפרשת ישירות את הטקסט שכתבתם: היא **מקמפלת** את קוד המקור ל-**bytecode**, ואז מכונה וירטואלית מבצעת את ה-bytecode הזה הוראה אחר הוראה.

@diagram python-pipeline | מה קורה כשמריצים `python app.py`.

## מימושים (Implementations)

| שם | הערות |
| --- | --- |
| **CPython** | המימוש המקורי (reference implementation). זה מה ש-`python` אומר ב-99% מהמקרים |
| PyPy | עם קומפילציית JIT. לרוב מהיר בהרבה עבור קוד Python טהור שרץ זמן רב |
| Jython / IronPython | רצים על JVM / .NET. ברובם כבר לא מתוחזקים |
| MicroPython | מיקרו-בקרים |
| GraalPy | רץ על GraalVM |

## הצינור (Pipeline)

1. **Parse**: קוד המקור הופך ל-AST (עץ תחביר מופשט).
2. **Compile**: ה-AST מתקמפל ל-**bytecode**, הוראות קומפקטיות כמו `LOAD_FAST`, `BINARY_OP`, `RETURN_VALUE`.
3. **Cache**: ה-bytecode נשמר ב-`__pycache__/*.pyc`, כדי שבפעם הבאה ה-import ידלג על שלבים 1-2.
4. **Execute**: הביצוע קורה ב-**eval loop**: `switch` ענק ב-C על פני opcodes, שעובד עם **stack** של ערכים ועם **frames** (אחד לכל קריאה לפונקציה).

אפשר להסתכל על ה-bytecode בעצמכם:

@include examples/py_internals/bytecode.py

> [!try] הריצו, ואז הוסיפו ל-`add_one` לולאה או `if` והריצו שוב, כדי לראות opcodes חדשים (`FOR_ITER`, `POP_JUMP_IF_FALSE`). קריאת bytecode מפשטת שאלות כמו “למה זה איטי?” ו”למה זה לא אטומי?”.

## הכול הוא אובייקט

מספרים שלמים, פונקציות, מחלקות, מודולים: כולם `PyObject*` ב-C, עם מצביע לטיפוס ו-refcount. ההשלכות:

- אפילו `1 + 2` מקצה ומחפש אובייקטים ומבצע dispatch דינמי. בגלל זה לולאות Python טהורות איטיות לעומת C.
- שמות הם בסך הכול חיפושים במילון (`globals()`, ה-`__dict__` של המופע).
- פונקציות הן אובייקטים שאפשר להעביר הלאה, והן נושאות איתן `__code__`, `__defaults__` ו-closures.

## האצות ב-CPython המודרני

- **3.11:** ה-*specializing adaptive interpreter* משכתב bytecode "חם" למסלולים מהירים שמותאמים לטיפוס. בממוצע בערך 25% מהר יותר.
- **3.12-3.14:** שיפורים ב-comprehensions וב-inlining, **JIT** ניסיוני (copy-and-patch) שאפשר להפעיל, ובנייה ללא GIL (free-threaded). ראו [GIL](#/python/gil).

## Imports

`import x` מחפש קודם ב-`sys.modules` (המטמון), ואז דרך ה-finders של `sys.path`. הוא מריץ את קוד הרמה העליונה של המודול **פעם אחת** ושומר את התוצאה. ראו [packaging](#/python/packaging).

## כלים להצצה מתחת למכסה המנוע

| כלי | שימוש |
| --- | --- |
| `dis.dis(fn)` | פירוק bytecode |
| `python -X importtime app.py` | מה איטי ב-import |
| `cProfile`, `py-spy` | איפה הזמן הולך |
| `tracemalloc` | איפה מוקצה זיכרון |
| `sys.getrefcount`, `gc` | התנהגות זיכרון ([הדף הבא](#/python/memory-gc)) |

```quiz
Q: מה CPython מריצה בפועל?
- את טקסט המקור, שורה אחר שורה
+ Bytecode שנוצר מקוד המקור
- קוד מכונה שנוצר מראש
? קוד המקור מתקמפל ל-bytecode (שנשמר ב-.pyc), ואז ה-eval loop מריץ אותו.

Q: מהו קובץ .pyc?
- קובץ הרצה מקומפל
+ Bytecode שמור במטמון, כך שה-import הבא יכול לדלג על parsing וקומפילציה
- קובץ קונפיגורציה של Python
? הוא נמצא ב-__pycache__ ונוצר מחדש כשקוד המקור משתנה.

Q: למה `counter += 1` אינו אטומי?
+ הוא מתקמפל לכמה הוראות bytecode, ומעבר בין threads יכול לקרות ביניהן
- מספרים שלמים ב-Python הם mutable
- ה-GIL כבוי עבור מספרים שלמים
? טעינה, חיבור ושמירה הם שלבים נפרדים. אפשר לראות זאת עם dis.
```
