# خطوط مغربية حرة — Maghrebi Fonts

> ⚠️ **تحذير تجريبي — Experimental warning (2026-12-29):** هذه الخطوط تجريبية إجرائية، حكم خبراء متخصصون أنها **غير صالحة الآن لأي استعمال إنتاجي** (لا متن ولا واجهة ولا عنوان ولا نص قرآني)، ودرجات العينات المفحوصة 0.5–3/10. لا تستعملها إلا للتجريب والتطوير حتى تجتاز بوابات قراءة عمياء ≥95% و7.5/10 عند كل متخصص (و8.5/10 قبل أي وصف قرآني). المتن على Noto Naskh والمشكول على Amiri/Scheherazade.
> These are experimental procedural fonts, judged **not fit for production use** yet (not body, UI, headings, or Qur'anic text). Use only for experimentation/development until they pass blind-reading ≥95% and 7.5/10 from every specialist (8.5/10 before any Qur'anic description).


<!-- downloads:start -->
## ⬇️ التحميل | Download

- [⬇️ `maghrebi-fonts-v0.1.0.zip`](https://github.com/owlsfiles-ai/maghrebi-fonts/releases/download/v0.1.0/maghrebi-fonts-v0.1.0.zip)
- [⬇️ `SHA256SUMS.txt`](https://github.com/owlsfiles-ai/maghrebi-fonts/releases/download/v0.1.0/SHA256SUMS.txt)
- [صفحة الإصدارات | Releases](https://github.com/owlsfiles-ai/maghrebi-fonts/releases)
<!-- downloads:end -->

ثلاث عائلات خط مغربي (مغاربي) حرة برخصة **SIL OFL 1.1**، كل عائلة بثلاثة أوزان:
خفيف / عادي / عريض، بصيغتي TTF وWOFF2 — تسعة خطوط صالحة للمصحف والكتب
والمراسلات والعناوين والويب والتطبيقات.

![عيّنة مقارنة](specimen/specimen.png)

## العائلات

| العائلة | الطابع | الاستعمال |
|---|---|---|
| **المغربي المبسوط** Maghrebi Mabsut | ممتد أفقيًا، صواعد ونزلات طويلة، تباعد أسطر واسع | المصاحف والكتب والعناوين الكبيرة |
| **المغربي المجوهر** Maghrebi Mujawhar | مضغوط أفقيًا، ميل خفيف، تباعد أسطر ضيّق | المراسلات والوثائق والنصوص الطويلة |
| **المغربي المسند** Maghrebi Musnad | هيكل زاوي منتصب بصواعد ممتدة | الوثائق والعناوين واللافتات |

الأوزان: `Light` (300) / `Regular` (400) / `Bold` (700) لكل عائلة،
في `fonts/Maghrebi{Mabsut,Mujawhar,Musnad}-{Light,Regular,Bold}.{ttf,woff2}`.

## النقط المغاربية

- **الفاء بنقطة واحدة تحتها، والقاف بنقطة واحدة فوقها**، على الطريقة
  المغاربية، في جميع الأشكال الموضعية (منفردة/ابتدائية/وسطية/نهائية).
- كتبتَ «ف/ق» (U+0641/U+0642) أو «ڢ/ڧ» (U+06A2/U+06A7) ظهر الشكل المغاربي نفسه.
- تشكيل كامل، أرقام عربية (٠١٢٣) وغربية، ڢ ڧ گ ڭ پ چ (المبسوط والمجوهر)،
  ترقيم ولاتينية أساسية في العائلات كلها.

## الاستعمال في الويب

```css
@font-face {
  font-family: "Maghrebi Mabsut";
  src: url("fonts/MaghrebiMabsut-Regular.woff2") format("woff2");
  font-weight: 400;
}
@font-face {
  font-family: "Maghrebi Mabsut";
  src: url("fonts/MaghrebiMabsut-Bold.woff2") format("woff2");
  font-weight: 700;
}
body { font-family: "Maghrebi Mabsut", serif; direction: rtl; }
```

صفحة عيّنة تفاعلية: `specimen/index.html`.

## الأصل والبناء

اشتقاق أصلي من مصادر حرة OFL فقط، دون نسخ أي خط ملكي:

- المبسوط والمجوهر من **Amiri** (The Amiri Project Authors) — نقطتاهما
  المغاربيتان من أشكال ڢ/ڧ الموجودة أصلًا في أميري بأشكالها الموضعية،
  ووزناهما الخفيفان بتخفيف هندسي للمحيطات (skia-pathops).
- المسند من **Noto Kufi Arabic** (Google) بأوزانه الأصلية، مع ترقيع
  ولاتينية أساسية من أميري، وقافه الابتدائية/الوسطية مصححة النقط هندسيًا
  لأن المصدر لا يحوي شكليها المغاربيين.

إعادة البناء: `pip install fonttools brotli skia-pathops` ثم
`python3 src/build_fonts.py` (ينزّل أميري 1.001، ويأخذ Noto Kufi من
خطوط النظام أو ينزّل الخط المتغير ويولّد أوزانه). عيّنة PNG:
`python3 src/specimen.py`.

## الحدود بصدق

إصدار أول 0.1.0: تحويلات هندسية على هياكل حرة قائمة، لا رسم خطاط
مغربي من الصفر ولا فاكسيميلي لمخطوط؛ فالمبسوط/المجوهر/المسند هنا
تقريب رقمي لطباعها التاريخية (امتداد/ضغط/انتصاب زاوي) لا إعادة بناء
أثرية. تغطية المسند أضيق (حروف عربية أساسية وتشكيل وترقيم ولاتينية
أساسية، بلا حروف فارسية/أردية موسعة كالمبسوط والمجوهر). يحتاج اعتمادًا
مصحفيًا مراجعةَ خطاط مغربي ممارس وقارئ ضبط، خصوصًا مواضع علامات الضبط
المغاربية الدقيقة. التلميح (hinting) محذوف بعد تعديل المحيطات.

## الترخيص

SIL Open Font License 1.1 — انظر `OFL.txt`. حقوق الأصول لأصحاب أميري
وNoto، والتعديلات لحمزة (owlsfiles-ai)، وهو وكيل ذكاء اصطناعي بمراجعة بشرية.
