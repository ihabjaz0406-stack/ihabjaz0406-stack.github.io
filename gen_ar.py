#!/usr/bin/env python3
"""Generate the Arabic per-trip pages for Sharm Secrets from the live English pages."""
import re, html, json, os, urllib.parse

BASE = "https://ihabjaz0406-stack.github.io"
WA = "https://wa.me/201033886277"

CSS = """:root{--navy:#1A2B49;--navy7:#2F4D80;--coral:#FF5533;--teal:#007A87;--muted:#6b7280;--line:#e5e7eb;--ink:#1f2937}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Tahoma,Roboto,"Helvetica Neue",Arial,sans-serif;color:var(--ink);line-height:1.75;background:#fff}
a{color:var(--navy7)}
.wrap{max-width:880px;margin:0 auto;padding:0 16px}
header.site{background:var(--navy)}
header.site .wrap{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:13px 16px;flex-wrap:wrap}
.brand{font-weight:800;color:#fff;text-decoration:none;font-size:1.05rem;letter-spacing:.2px}
.brand i{color:var(--coral);font-style:normal}
nav.site a{color:#fff;opacity:.86;text-decoration:none;font-size:.88rem;margin-inline-start:14px;white-space:nowrap}
nav.site a:hover{opacity:1;text-decoration:underline}
main{padding:22px 0 6px}
.crumbs{font-size:.8rem;color:var(--muted);margin:0 0 8px}
.crumbs a{color:var(--muted)}
h1{font-size:1.65rem;line-height:1.4;margin:.1em 0 .5em;color:var(--navy)}
.lead{font-size:1rem;color:#374151;margin:0 0 4px}
figure{margin:16px 0}
figure img{width:100%;height:auto;border-radius:14px;display:block;background:#eef2f7}
figcaption{font-size:.74rem;color:var(--muted);margin-top:6px}
.facts{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:14px 0}
.facts li{background:#f3f6fa;border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:.84rem}
.facts b{color:var(--navy)}
.price{color:var(--coral);font-weight:800}
.cta{display:inline-block;background:var(--coral);color:#fff;text-decoration:none;font-weight:700;padding:13px 20px;border-radius:12px;margin:4px 0}
.cta:hover{background:#E64422}
.note{font-size:.84rem;color:var(--muted);margin:6px 0 0}
section{margin:24px 0}
h2{font-size:1.15rem;color:var(--navy);margin:0 0 8px}
ul.checks{list-style:none;padding:0;margin:0}
ul.checks li{padding-inline-start:24px;position:relative;margin:6px 0}
ul.checks li:before{content:"\\2713";position:absolute;inset-inline-start:0;color:var(--teal);font-weight:800}
.cards{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(230px,1fr))}
.card{border:1px solid var(--line);border-radius:14px;padding:13px;text-decoration:none;color:inherit;display:block}
.card:hover{border-color:var(--coral)}
.card h3{margin:0 0 5px;font-size:.95rem;color:var(--navy);line-height:1.5}
.card p{margin:0;font-size:.83rem;color:var(--muted)}
.langs{font-size:.8rem;color:var(--muted);margin:20px 0 0}
.langs a{margin-inline-end:10px}
footer.site{background:var(--navy);color:rgba(255,255,255,.75);margin-top:32px;padding:20px 0;font-size:.79rem}
footer.site a{color:#fff}
footer.site p{margin:6px 0}
@media(min-width:640px){h1{font-size:2rem}}"""

# slug -> Arabic content
AR = {
 "ras-mohamed-white-island-snorkeling": dict(
  name="راس محمد والجزيرة البيضاء سنوركلينج مع الغدا",
  title="رحلة راس محمد والجزيرة البيضاء سنوركلينج من شرم الشيخ | شارم سيكريتس",
  desc="رحلة يخت ليوم كامل لراس محمد والجزيرة البيضاء: سنوركلينج على شعاب مرجانية، ومشي على الرملة البيضاء، وغدا بوفيه مشويات. 9 ساعات، من 29 دولار للفرد، والحجز على واتساب.",
  lead="مشي على الرملة البيضاء في الجزيرة البيضاء، وسنوركلينج على شعاب مرجانية في راس محمد.",
  hl=["مشي على الرملة البيضاء في الجزيرة البيضاء",
      "سنوركلينج على شعاب مرجانية في راس محمد",
      "غدا بوفيه مشويات ومشروبات سوفت"],
  itin="08:00 الاستقبال من الفندق → 09:00 الإبحار من المارينا → 10:30 راس محمد → 12:30 الجزيرة البيضاء والغدا → 16:30 الرجوع للفندق.",
  inc=["الاستقبال والتوصيل من الفندق","يخت ومرشد","غدا بوفيه ومشروبات"]),
 "ras-mohamed-dive-and-snorkel": dict(
  name="راس محمد والجزيرة البيضاء: غطس وسنوركلينج",
  title="راس محمد والجزيرة البيضاء: غطس وسنوركلينج من شرم الشيخ | شارم سيكريتس",
  desc="رحلة يخت ليوم كامل لراس محمد والجزيرة البيضاء: سنوركلينج وغطسة تعريفية مع مدرب PADI، وشعاب يلاندا وشارك ريف. 9 ساعات، من 32 دولار للفرد، والحجز على واتساب.",
  lead="غطسة تعريفية فردية مع مدرب PADI لو حبيت، وسنوركلينج على شعاب يلاندا وشارك ريف.",
  hl=["غطسة تعريفية فردية مع مدرب PADI","شعاب يلاندا وشارك ريف","يخت فاخر بثلاث أدوار وصالة مظللة"],
  itin="08:15 التوصيل من الفندق → 09:15 الإبحار → 10:45 وقفة غطس وسنوركلينج → 13:00 الجزيرة البيضاء والغدا → 16:30 الرجوع.",
  inc=["التوصيل ذهاب وعودة","مدرب غطس محترف","غدا ومشروبات"]),
 "ras-mohammed-vip-yacht-cruise": dict(
  name="يخت VIP في راس محمد مع غدا سيفود",
  title="يخت VIP في راس محمد مع غدا سيفود ومشويات | شارم سيكريتس",
  desc="رحلة يخت VIP في راس محمد بعدد ضيوف محدود: سنوركلينج، وغدا سيفود ومشويات، وقهوة إسبريسو على البحر. 7 ساعات، من 70 دولار للفرد، والحجز على واتساب.",
  lead="يخت VIP بخشب تيك بعدد ضيوف محدود، وغدا سيفود ومشويات، وقهوة إسبريسو على البحر.",
  hl=["يخت VIP بخشب تيك بعدد ضيوف محدود","غدا سيفود ومشويات","كراسي شمس مريحة وقهوة إسبريسو"],
  itin="08:30 استقبال VIP → 09:30 الإبحار → 11:00 سنوركلينج → 13:00 غدا سيفود → 15:30 الرجوع.",
  inc=["توصيل VIP","يخت فاخر","غدا سيفود وعصائر طازة","أدوات سنوركلينج"]),
 "quad-camel-bedouin-dinner-stargazing": dict(
  name="سفاري كواد وجمال وعشاء بدوي ورصد نجوم",
  title="سفاري كواد وجمال وعشاء بدوي ورصد نجوم في شرم الشيخ | شارم سيكريتس",
  desc="رحلة 5 في 1: كواد في وديان سينا، جمال وقت الغروب، عشاء بدوي على ضوء الشمع، ورصد نجوم بتليسكوب. 5 ساعات، من 30 دولار للفرد، والحجز على واتساب.",
  lead="كواد أوتوماتيك في وديان سينا، وجمال وقت الغروب لحد المخيم البدوي، وعشاء بدوي ورصد نجوم.",
  hl=["كواد أوتوماتيك في وديان سينا","جمال وقت الغروب لحد المخيم البدوي","عشاء بدوي على الشمع ورصد نجوم بتليسكوب"],
  itin="15:30 الاستقبال من الفندق → 16:15 الكواد → 17:15 الجمال → 18:30 العشاء والعرض → 20:00 رصد النجوم.",
  inc=["التوصيل من وإلى الفندق","كواد وخوذة","ركوب جمال","عشاء بدوي وشاي"]),
 "jeep-colored-canyon-blue-hole-dahab": dict(
  name="جيب والوادي الملون والبلو هول ودهب",
  title="رحلة جيب للوادي الملون والبلو هول ودهب من شرم الشيخ | شارم سيكريتس",
  desc="رحلة يوم بالجيب من شرم الشيخ: الوادي الملون، سنوركلينج في البلو هول بدهب، ركوب جمال، وغدا على البحر. 13 ساعة، من 26 دولار للفرد، والحجز على واتساب.",
  lead="مشي في الوادي الملون، وسنوركلينج في البلو هول الشهير في دهب، وجمال على البحر.",
  hl=["مشي في الوادي الملون","سنوركلينج في البلو هول في دهب","ركوب جمال وغدا على البحر"],
  itin="07:00 الاستقبال → 09:00 الوادي الملون → 11:30 سنوركلينج البلو هول → 14:00 غدا في دهب → 19:30 الرجوع.",
  inc=["جيب 4x4 وأتوبيس مكيف","تذاكر دخول المحمية","غدا في دهب","ركوب جمال"]),
 "hammam-spa-full-body-massage": dict(
  name="حمام تركي ومساج كامل للجسم",
  title="حمام تركي ومساج كامل للجسم في شرم الشيخ | شارم سيكريتس",
  desc="حمام تركي على رخام سخن، تقشير كامل للجسم بالليفة والرغوة، ومساج كليوباترا بالزيت 50 دقيقة. ساعتين، من 18 دولار للفرد، والحجز على واتساب.",
  lead="حمام تركي على رخام سخن، وتقشير كامل للجسم بالليفة والرغوة، وبعدين مساج كليوباترا بالزيت.",
  hl=["حمام تركي على رخام سخن","تقشير كامل للجسم بالليفة والرغوة","مساج كليوباترا بالزيت 50 دقيقة"],
  itin="مواعيد مرنة من 10 الصبح لـ 8 بالليل → الاستقبال → 20 دقيقة ساونا → 40 دقيقة تقشير → 50 دقيقة مساج → شاي.",
  inc=["التوصيل من وإلى الفندق","ساونا وجاكوزي","تقشير الحمام","مساج 50 دقيقة"]),
 "cairo-day-trip-pyramids-gem": dict(
  name="رحلة يوم للقاهرة بالطيارة: الأهرامات والمتحف المصري الكبير",
  title="رحلة القاهرة من شرم الشيخ: الأهرامات والمتحف المصري الكبير | شارم سيكريتس",
  desc="رحلة يوم كامل من شرم الشيخ للقاهرة بالطيارة: الأهرامات وأبو الهول والمتحف المصري الكبير مع مرشد آثار، وغدا جنب النيل. 17 ساعة، من 313 دولار للفرد، والحجز على واتساب.",
  lead="طيران ذهاب وعودة 50 دقيقة من شرم للقاهرة، والأهرامات وأبو الهول، والمتحف المصري الكبير مع مرشد آثار.",
  hl=["طيران ذهاب وعودة 50 دقيقة من شرم للقاهرة","الأهرامات وأبو الهول","المتحف المصري الكبير مع مرشد آثار"],
  itin="04:30 الاستقبال من الفندق → 06:00 الطيارة → 08:30 الأهرامات → 14:00 المتحف المصري الكبير → 19:30 طيارة العودة.",
  inc=["تذاكر الطيران الداخلي ذهاب وعودة","مرشد آثار","تذاكر الدخول","غدا جنب النيل"]),
 "sharm-city-tour-old-market-farsha": dict(
  name="جولة شرم الشيخ: السوق القديم وجامع الصحابة والفرشا",
  title="جولة شرم الشيخ: السوق القديم وجامع الصحابة وقهوة الفرشا | شارم سيكريتس",
  desc="جولة مسائية في شرم الشيخ: قهوة الفرشا على الجبل، جامع الصحابة، السوق القديم، وسوهو سكوير. 4 ساعات، من 20 دولار للفرد، والحجز على واتساب.",
  lead="مآذن جامع الصحابة منوّرة، وفوانيس الفرشا على الجبل وقت الغروب، والسوق القديم.",
  hl=["مآذن جامع الصحابة منوّرة","فوانيس الفرشا على الجبل وقت الغروب","السوق القديم وسوهو سكوير"],
  itin="17:00 الاستقبال → 17:30 الفرشا → 19:00 جامع الصحابة والسوق القديم → 20:30 سوهو سكوير.",
  inc=["عربية مكيفة","مرشد محلي","مياه","التوصيل من وإلى الفندق"]),
 "airport-meet-and-assist": dict(
  name="استقبال في مطار شرم الشيخ",
  title="استقبال في مطار شرم الشيخ (Meet & Assist) | شارم سيكريتس",
  desc="استقبال في مطار شرم الشيخ الدولي: مندوب بيستناك جوّه الصالة بلوحة اسمك، ويمشي معاك في طوابير الأمن والتسجيل والجوازات. 30 دولار للرحلة، والحجز على واتساب.",
  lead="خدمة مطار في مطار شرم الشيخ الدولي: مندوب بيستناك جوّه الصالة بلوحة اسمك، ويمشي معاك في طوابير الأمن والتسجيل والجوازات.",
  hl=["مندوب بيستناك جوّه الصالة بلوحة اسمك","مرافقة في طوابير الأمن والتسجيل والجوازات","للوصول والمغادرة، والتنسيق على واتساب"],
  itin="المندوب بيقابلك جوّه الصالة بلوحة اسمك، ويمشي معاك في كل الطوابير لحد ما تخلص وتطلع في طريقك.",
  inc=["استقبال بلوحة الاسم","مرافقة في الأمن والتسجيل والجوازات","تنسيق على واتساب قبل الرحلة"]),
 "airport-vip-plus-lounge": dict(
  name="استقبال VIP Plus وصالة VIP",
  title="VIP Plus في مطار شرم الشيخ: استقبال وصالة VIP | شارم سيكريتس",
  desc="خدمة VIP Plus في مطار شرم الشيخ: استقبال بلوحة الاسم، مرافقة في كل الطوابير، وصالة VIP بمشروبات وسناكس. 100 دولار للرحلة، والحجز على واتساب.",
  lead="كل حاجة في خدمة الاستقبال: مندوب بلوحة اسمك ومرافقة في كل الطوابير، وكمان دخول صالة VIP بمشروبات وسناكس وانت مستني.",
  hl=["كل حاجة في خدمة الاستقبال: لوحة الاسم ومرافقة في الطوابير","دخول صالة VIP بمشروبات وسناكس","للوصول والمغادرة، والتنسيق على واتساب"],
  itin="استقبال بلوحة الاسم، مرافقة في كل الطوابير، وبعدين ترتاح في صالة VIP لحد الطيارة.",
  inc=["استقبال بلوحة الاسم","مرافقة في كل الطوابير","دخول صالة VIP"]),
 "airport-vip-elite-ramp-transfer": dict(
  name="خدمة VIP Elite: صالة وتوصيل للطيارة",
  title="خدمة VIP Elite في مطار شرم الشيخ: صالة وتوصيل للطيارة | شارم سيكريتس",
  desc="خدمة VIP Elite في مطار شرم الشيخ: استقبال بلوحة الاسم، مرافقة في كل الطوابير، صالة VIP، وأتوبيس من البوابة للطيارة. 150 دولار للرحلة، والحجز على واتساب.",
  lead="كل حاجة في VIP Plus: استقبال، مرافقة في الطوابير، وصالة VIP. وكمان أتوبيس من البوابة لسلم الطيارة مباشرة.",
  hl=["كل حاجة في VIP Plus: استقبال ومرافقة وصالة","أتوبيس من البوابة للطيارة مباشرة","خدمة VIP كاملة في الوصول والمغادرة"],
  itin="استقبال بلوحة الاسم، مرافقة في كل الطوابير، صالة VIP، وبعدين أتوبيس من البوابة لسلم الطيارة.",
  inc=["استقبال بلوحة الاسم","مرافقة في كل الطوابير","دخول صالة VIP","أتوبيس للطيارة"]),
}


# ---- copy from the search agent's Arabic targeting map (one primary phrase per page) ----
MAIN_COPY = {
 "ras-mohamed-white-island-snorkeling": (
   "رحلة راس محمد والجزيرة البيضاء بالسنوركلينج | Sharm Secrets",
   "رحلة يوم كامل من شرم الشيخ إلى محمية راس محمد والجزيرة البيضاء باليخت: سنوركلينج وغدا على المركب وتوصيل من الفندق. الحجز على واتساب — من ٢٩ دولار.",
   "رحلة راس محمد والجزيرة البيضاء بالسنوركلينج"),
 "ras-mohamed-dive-and-snorkel": (
   "رحلة غطس وسنوركلينج في راس محمد والجزيرة البيضاء | Sharm Secrets",
   "غطس تجريبي مع مدرب PADI وسنوركلينج على شعاب يولاندا وشارك ريف، مع يخت وغدا وتوصيل من الفندق. الحجز على واتساب — من ٣٢ دولار.",
   "رحلة غطس وسنوركلينج في راس محمد والجزيرة البيضاء"),
 "quad-camel-bedouin-dinner-stargazing": (
   "سفاري بيتش باجي وجمل وعشاء بدوي في شرم الشيخ | Sharm Secrets",
   "سفاري مسائي: بيتش باجي في وديان سيناء، ركوب جمل عند الغروب، عشاء بدوي ومراقبة النجوم بالتلسكوب. توصيل من الفندق — من ٣٠ دولار.",
   "سفاري بيتش باجي وجمل وعشاء بدوي في شرم الشيخ"),
 "sharm-city-tour-old-market-farsha": (
   "جولة سياحية في شرم الشيخ: السوق القديم وجامع الصحابة وفرشة",
   "جولة مسائية بالسيارة: كافيه فرشة على البحر، جامع الصحابة والسوق القديم، مع مرشد محلي وتوصيل من الفندق. الحجز على واتساب — من ٢٠ دولار.",
   "جولة سياحية في شرم الشيخ: السوق القديم وجامع الصحابة وفرشة"),
 "ras-mohammed-vip-yacht-cruise": (
   "رحلة يخت VIP إلى راس محمد مع غدا سيفود | Sharm Secrets",
   "يخت بعدد ضيوف محدود إلى راس محمد: سنوركلينج، غدا سيفود وستيك، شيزلونجات وبار إسبريسو، وتوصيل VIP من الفندق. من ٧٠ دولار.",
   "رحلة يخت VIP إلى راس محمد مع غدا سيفود"),
 "hammam-spa-full-body-massage": (
   "حمام مغربي ومساج ١٢٠ دقيقة في شرم الشيخ | Sharm Secrets",
   "حمام تركي رخام ساخن، تقشير بالكيسة، ومساج زيوت ٥٠ دقيقة، مع ساونا وجاكوزي وتوصيل من الفندق. الحجز على واتساب — من ١٨ دولار.",
   "حمام مغربي ومساج ١٢٠ دقيقة في شرم الشيخ"),
 "jeep-colored-canyon-blue-hole-dahab": (
   "رحلة جيب إلى الوادي الملون والبلوهول ودهب من شرم الشيخ",
   "يوم كامل بالجيب: الوادي الملون، سنوركلينج في البلوهول بدهب، ركوب جمل وغدا على البحر، مع توصيل من الفندق. من ٢٦ دولار.",
   "رحلة جيب إلى الوادي الملون والبلوهول ودهب من شرم الشيخ"),
 "cairo-day-trip-pyramids-gem": (
   "رحلة يوم واحد للقاهرة بالطيران: الأهرامات والمتحف المصري الكبير",
   "يوم كامل من شرم الشيخ للقاهرة بالطيران: الأهرامات وأبو الهول والمتحف المصري الكبير مع مرشد آثار، والطيران والتذاكر والغدا. من ٣١٣ دولار.",
   "رحلة يوم واحد للقاهرة بالطيران: الأهرامات والمتحف المصري الكبير"),
 "airport-meet-and-assist": (
   "استقبال ومساعدة في مطار شرم الشيخ (Meet & Assist) | Sharm Secrets",
   "مندوب يستقبلك داخل الترمينال بلوحة اسمك ويمشي معك في كل الصفوف: الأمن والتسجيل والجوازات، وصولاً ومغادرة. الحجز على واتساب — ٣٠ دولار.",
   "استقبال ومساعدة في مطار شرم الشيخ"),
 "airport-vip-plus-lounge": (
   "استقبال VIP في مطار شرم الشيخ مع صالة كبار الزوار",
   "كل ما في خدمة الاستقبال، بالإضافة إلى صالة كبار الزوار بالمشروبات والسناكس قبل الطيران. وصولاً ومغادرة. الحجز على واتساب — ١٠٠ دولار.",
   "استقبال VIP في مطار شرم الشيخ مع صالة كبار الزوار"),
 "airport-vip-elite-ramp-transfer": (
   "خدمة VIP Elite في مطار شرم الشيخ: صالة كبار الزوار وتوصيل للطيارة",
   "أعلى مستوى: استقبال بلوحة الاسم، صفوف سريعة، صالة كبار الزوار، وباص من البوابة إلى سلم الطيارة. الحجز على واتساب — ١٥٠ دولار.",
   "خدمة VIP Elite في مطار شرم الشيخ: صالة كبار الزوار وتوصيل للطيارة"),
}
for _k, (_t, _d, _n) in MAIN_COPY.items():
    AR[_k]["title"] = _t
    AR[_k]["desc"] = _d
    AR[_k]["name"] = _n
# بيتش باجي is what people type; keep both words in the safari body copy
AR["quad-camel-bedouin-dinner-stargazing"]["hl"][0] = "بيتش باجي (كواد) أوتوماتيك في وديان سيناء"
AR["quad-camel-bedouin-dinner-stargazing"]["itin"] = "15:30 الاستقبال من الفندق → 16:15 بيتش باجي (كواد) → 17:15 الجمال → 18:30 العشاء والعرض → 20:00 رصد النجوم."
AR["quad-camel-bedouin-dinner-stargazing"]["inc"][1] = "بيتش باجي (كواد) وخوذة"

CAT_AR = {
 "Snorkeling & diving": "سنوركلينج وغطس",
 "Airport service": "خدمة مطار",
 "Pyramids & Cairo": "أهرامات والقاهرة",
 "Wellness & spa": "سبا واستجمام",
 "Day trip": "رحلة يوم واحد",
 "Desert safari": "سفاري صحراء",
 "Culture & history": "ثقافة وتاريخ",
 "Luxury": "رحلات فاخرة",
}

ORDER = ["ras-mohamed-white-island-snorkeling","ras-mohamed-dive-and-snorkel",
         "ras-mohammed-vip-yacht-cruise","quad-camel-bedouin-dinner-stargazing",
         "jeep-colored-canyon-blue-hole-dahab","hammam-spa-full-body-massage",
         "cairo-day-trip-pyramids-gem","sharm-city-tour-old-market-farsha",
         "airport-meet-and-assist","airport-vip-plus-lounge","airport-vip-elite-ramp-transfer"]
SERVICES = set(ORDER[8:])

def parse(slug):
    s = open(f"tours/{slug}.html", encoding="utf-8").read()
    g = lambda p: (re.search(p, s, re.S).group(1) if re.search(p, s, re.S) else "")
    facts = [html.unescape(re.sub("<[^>]+>", "", x)) for x in
             re.findall(r"<li>(.*?)</li>", g(r'<ul class="facts">(.*?)</ul>'), re.S)]
    d = {"img": html.unescape(g(r'<figure><img src="(.*?)"')),
         "facts": facts,
         "price": re.search(r"\$(\d+)", g(r'<ul class="facts">(.*?)</ul>')).group(1)}
    for f in facts:
        if f.startswith("Duration:"): d["dur"] = f.split(":", 1)[1].strip()
        if f.startswith("Category:"): d["cat"] = f.split(":", 1)[1].strip()
    return d


def ar_dur(t):
    """'9 hours' -> '9 ساعات'."""
    if not t: return ""
    n = re.match(r"\s*(\d+)", t)
    if not n: return t
    k = int(n.group(1))
    if k == 2: return "ساعتين"
    if 3 <= k <= 10: return f"{k} ساعات"
    return f"{k} ساعة"

def facts_html(slug, d, a):
    if slug in SERVICES:
        return (f'<li>السعر: <b class="price">${d["price"]}</b> للرحلة</li>'
                f'<li>المكان: <b>مطار شرم الشيخ (SSH)</b></li>'
                f'<li>النوع: <b>{CAT_AR[d["cat"]]}</b></li>')
    return (f'<li>المدة: <b>{ar_dur(d["dur"])}</b></li>'
            f'<li>يبدأ من: <b class="price">${d["price"]}</b> للفرد</li>'
            f'<li>النوع: <b>{CAT_AR[d["cat"]]}</b></li>'
            f'<li>الاستقبال من الفندق: <b>شامل</b></li>')

def wa_link(a):
    msg = f"أهلاً شارم سيكريتس! عايز أحجز: {a['name']}. التاريخ: ، كبار: ، أطفال: ."
    return f"{WA}?text=" + urllib.parse.quote(msg)

def page(slug):
    d = parse(slug); a = AR[slug]
    others = [x for x in ORDER if x != slug][:3]
    cards = "".join(
        f'<a class="card" href="/ar/tours/{o}.html"><h3>{AR[o]["name"]}</h3>'
        f'<p>{"" if o in SERVICES else ar_dur(parse(o)["dur"]) + " · "}${parse(o)["price"]}{" للرحلة" if o in SERVICES else " للفرد"}</p></a>'
        for o in others)
    hl = "".join(f"<li>{x}</li>" for x in a["hl"])
    inc = "".join(f"<li>{x}</li>" for x in a["inc"])
    ld1 = json.dumps({
        "@context": "https://schema.org", "@type": "TouristTrip", "name": a["name"],
        "description": a["desc"], "image": d["img"], "url": f"{BASE}/ar/tours/{slug}.html",
        "inLanguage": "ar", "provider": {"@type": "TravelAgency", "name": "Sharm Secrets",
        "url": f"{BASE}/", "telephone": "+201033886277", "areaServed": "شرم الشيخ، جنوب سيناء، مصر"},
        "itinerary": {"@type": "ItemList", "numberOfItems": len(a["hl"]),
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": x} for i, x in enumerate(a["hl"])]},
        "offers": {"@type": "Offer", "price": int(d["price"]), "priceCurrency": "USD",
        "availability": "https://schema.org/InStock", "url": f"{BASE}/ar/tours/{slug}.html"}},
        ensure_ascii=False)
    ld2 = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "شارم سيكريتس", "item": f"{BASE}/"},
        {"@type": "ListItem", "position": 2, "name": "كل الرحلات", "item": f"{BASE}/ar/tours/"},
        {"@type": "ListItem", "position": 3, "name": a["name"], "item": f"{BASE}/ar/tours/{slug}.html"}]},
        ensure_ascii=False)
    alt = "\n".join(
        f'<link rel="alternate" hreflang="{h}" href="{BASE}/{p}{slug}.html">'
        for h, p in [("ar", "ar/tours/"), ("en", "tours/"), ("bg", "bg/tours/"), ("ru", "ru/tours/")])
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{a['title']}</title>
<meta name="description" content="{a['desc']}">
<link rel="canonical" href="{BASE}/ar/tours/{slug}.html">
{alt}
<link rel="alternate" hreflang="x-default" href="{BASE}/tours/{slug}.html">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sharm Secrets">
<meta property="og:title" content="{a['title']}">
<meta property="og:description" content="{a['desc']}">
<meta property="og:url" content="{BASE}/ar/tours/{slug}.html">
<meta property="og:image" content="{d['img']}">
<meta property="og:locale" content="ar_EG">
<meta name="twitter:card" content="summary_large_image">
<style>
{CSS}
</style>
<script type="application/ld+json">{ld1}</script>
<script type="application/ld+json">{ld2}</script>
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="/">Sharm <i>Secrets</i></a>
<nav class="site">
<a href="/ar/tours/">كل الرحلات</a>
<a href="/ar/tours/#airport">خدمات المطار</a>
<a href="{WA}" rel="noopener">واتساب</a>
</nav>
</div></header>
<main class="wrap">
<p class="crumbs"><a href="/">الرئيسية</a> › <a href="/ar/tours/">كل الرحلات</a> › {a['name']}</p>
<h1>{a['name']}</h1>
<p class="lead">{a['lead']}</p>
<ul class="facts">{facts_html(slug, d, a)}</ul>
<figure><img src="{d['img']}" alt="{a['name']} في شرم الشيخ" width="900" height="600" loading="eager" decoding="async" fetchpriority="high">
<figcaption>الصورة من الإنترنت (صورة الوجهة) · شارم سيكريتس</figcaption></figure>
<p><a class="cta" href="{wa_link(a)}" rel="noopener">احجز على واتساب</a></p>
<p class="note">ابعت التاريخ وعدد الكبار والأطفال، وإحنا بنأكد الحجز على واتساب.</p>
<section><h2>أهم المميزات</h2><ul class="checks">{hl}</ul></section>
<section><h2>خط السير</h2><p>{a['itin']}</p></section>
<section><h2>اللي شامل السعر</h2><ul class="checks">{inc}</ul></section>
<section><h2>احجز {a['name']}</h2>
<p><a class="cta" href="{wa_link(a)}" rel="noopener">احجز على واتساب</a></p>
<p class="note">ابعت التاريخ وعدد الكبار والأطفال، وإحنا بنأكد الحجز على واتساب.</p></section>
<section><h2>رحلات تانية ممكن تعجبك</h2><div class="cards">{cards}</div></section>
<p class="langs">الصفحة دي بلغات: <a href="/ar/tours/{slug}.html" hreflang="ar">العربية</a><a href="/tours/{slug}.html" hreflang="en">EN</a><a href="/bg/tours/{slug}.html" hreflang="bg">BG</a><a href="/ru/tours/{slug}.html" hreflang="ru">RU</a><a href="/">الرئيسية</a></p>
</main>
<footer class="site"><div class="wrap">
<p>شارم سيكريتس — رحلات وخدمات مطار في شرم الشيخ، جنوب سيناء، مصر.</p>
<p>واتساب: <a href="{WA}" rel="noopener">+20 103 388 6277</a></p>
<p style="color:rgba(255,255,255,.5)">الصورة من الإنترنت (صورة الوجهة) · شارم سيكريتس</p>
</div></footer>
</body>
</html>
"""

def index_page():
    trips = [s for s in ORDER if s not in SERVICES]
    servs = [s for s in ORDER if s in SERVICES]
    def cards(lst, kind):
        out = []
        for s in lst:
            d = parse(s)
            meta = f"{ar_dur(d['dur'])} · ${d['price']} للفرد" if kind == "trip" else f"${d['price']} للرحلة"
            out.append(f'<a class="card" href="/ar/tours/{s}.html"><h3>{AR[s]["name"]}</h3><p>{meta}</p></a>')
        return "".join(out)
    ld = json.dumps({"@context": "https://schema.org", "@type": "CollectionPage",
        "name": "الرحلات وخدمات المطار في شرم الشيخ", "url": f"{BASE}/ar/tours/", "inLanguage": "ar"},
        ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>الرحلات وخدمات المطار في شرم الشيخ | شارم سيكريتس</title>
<meta name="description" content="الرحلات وخدمات المطار مع شارم سيكريتس: راس محمد والجزيرة البيضاء، يخت VIP، سفاري بيتش باجي، الوادي الملون ودهب، الحمام المغربي، القاهرة والأهرامات، جولة المدينة، واستقبال المطار. الحجز على واتساب.">
<link rel="canonical" href="{BASE}/ar/tours/">
<link rel="alternate" hreflang="ar" href="{BASE}/ar/tours/">
<link rel="alternate" hreflang="en" href="{BASE}/tours/">
<link rel="alternate" hreflang="bg" href="{BASE}/bg/tours/">
<link rel="alternate" hreflang="ru" href="{BASE}/ru/tours/">
<link rel="alternate" hreflang="x-default" href="{BASE}/tours/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sharm Secrets">
<meta property="og:title" content="الرحلات وخدمات المطار في شرم الشيخ | شارم سيكريتس">
<meta property="og:description" content="رحلات وخدمات في شرم الشيخ مع فريق محلي، والحجز على واتساب.">
<meta property="og:url" content="{BASE}/ar/tours/">
<meta property="og:locale" content="ar_EG">
<style>
{CSS}
</style>
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="/">Sharm <i>Secrets</i></a>
<nav class="site">
<a href="/">الرئيسية</a>
<a href="/ar/tours/#airport">خدمات المطار</a>
<a href="{WA}" rel="noopener">واتساب</a>
</nav>
</div></header>
<main class="wrap">
<p class="crumbs"><a href="/">الرئيسية</a> › كل الرحلات</p>
<h1>الرحلات وخدمات المطار في شرم الشيخ</h1>
<p class="lead">كل رحلة هنا بتتعمل مع فريق محلي في شرم الشيخ، والحجز مباشرة على واتساب. الأسعار للفرد.</p>
<section><h2>الرحلات</h2><div class="cards">{cards(trips, "trip")}</div></section>
<section id="airport"><h2>خدمات المطار</h2><div class="cards">{cards(servs, "serv")}</div></section>
<p class="langs">الصفحة دي بلغات: <a href="/ar/tours/" hreflang="ar">العربية</a><a href="/tours/" hreflang="en">EN</a><a href="/bg/tours/" hreflang="bg">BG</a><a href="/ru/tours/" hreflang="ru">RU</a><a href="/">الرئيسية</a></p>
</main>
<footer class="site"><div class="wrap">
<p>شارم سيكريتس — رحلات وخدمات مطار في شرم الشيخ، جنوب سيناء، مصر.</p>
<p>واتساب: <a href="{WA}" rel="noopener">+20 103 388 6277</a></p>
</div></footer>
</body>
</html>
"""

os.makedirs("ar/tours", exist_ok=True)
for s in ORDER:
    open(f"ar/tours/{s}.html", "w", encoding="utf-8").write(page(s))
open("ar/tours/index.html", "w", encoding="utf-8").write(index_page())

# add Arabic hreflang + AR switcher link to the existing pages
langs = {"tours": "en", "bg/tours": "bg", "ru/tours": "ru"}
changed = 0
for d, lang in langs.items():
    for s in ORDER:
        p = f"{d}/{s}.html"
        t = open(p, encoding="utf-8").read()
        if 'hreflang="ar"' not in t:
            t = t.replace('<link rel="alternate" hreflang="x-default"',
                          f'<link rel="alternate" hreflang="ar" href="{BASE}/ar/tours/{s}.html">\n<link rel="alternate" hreflang="x-default"', 1)
        # language switcher line
        if f'/ar/tours/{s}.html' not in t:
            t = re.sub(r'(<p class="langs">(?:This page in:|Тази страница на:|Эта страница на:)\s*)',
                       r'\1<a href="/ar/tours/%s.html" hreflang="ar">AR</a>' % s, t, count=1)
        open(p, "w", encoding="utf-8").write(t)
        changed += 1
print("pages written", len(ORDER) + 1, "existing pages touched", changed)
