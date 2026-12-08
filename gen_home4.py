#!/usr/bin/env python3
"""Four-language home pages for Sharm Secrets: English default, switch that navigates, choice sticks."""
import io, re, os, json, html as H

BASE = "https://ihabjaz0406-stack.github.io"
src = io.open('index.html', encoding='utf-8').read()

SLUGS = {1:"ras-mohamed-white-island-snorkeling",2:"ras-mohamed-dive-and-snorkel",
 3:"quad-camel-bedouin-dinner-stargazing",4:"sharm-city-tour-old-market-farsha",
 5:"cairo-day-trip-pyramids-gem",6:"ras-mohammed-vip-yacht-cruise",
 7:"hammam-spa-full-body-massage",8:"jeep-colored-canyon-blue-hole-dahab",
 9:"airport-meet-and-assist",10:"airport-vip-plus-lounge",11:"airport-vip-elite-ramp-transfer"}

def ar_page_data(slug):
    t = io.open(f'ar/tours/{slug}.html', encoding='utf-8').read()
    g = lambda p: (re.search(p, t, re.S).group(1) if re.search(p, t, re.S) else '')
    def items(sec):
        block = re.search(sec + r'.*?<ul class="checks">(.*?)</ul>', t, re.S)
        return [H.unescape(x) for x in re.findall(r'<li>(.*?)</li>', block.group(1), re.S)] if block else []
    return {
        'title': H.unescape(g(r'<h1>(.*?)</h1>')),
        'dur': H.unescape(g(r'المدة: <b>(.*?)</b>')),
        'hl': items('أهم المميزات'),
        'itin': H.unescape(g(r'خط السير</h2><p>(.*?)</p>')),
        'inc': items('اللي شامل السعر'),
    }

FEAT = {
 "Skip the line • Private option": "من غير طوابير • خيار خاص",
 "Pickup available • Intro dive option": "استقبال من الفندق • غطسة تعريفية اختيارية",
 "Pickup available • Sunset tour": "استقبال من الفندق • رحلة الغروب",
 "Pickup available • Evening tour": "استقبال من الفندق • رحلة مسائية",
 "Small group • Direct flights": "مجموعة صغيرة • طيران مباشر",
 "Pickup available • VIP 5-star yacht": "استقبال من الفندق • يخت VIP 5 نجوم",
 "Pickup available • Couples rooms": "استقبال من الفندق • غرف للأزواج",
 "Skip the line • Pickup available": "من غير طوابير • استقبال من الفندق",
 "Name-sign greeting • All queues escorted": "استقبال بلوحة الاسم • مرافقة في كل الطوابير",
 "Everything in Meet & Assist • VIP lounge": "كل حاجة في الاستقبال • صالة VIP",
 "Everything in VIP Plus • Ramp service to the aircraft": "كل حاجة في VIP Plus • توصيل للطيارة",
}

AR_UI = '''      AR: {
        catSnorkeling: "سنوركلينج وغطس",
        catQuads: "كواد وبيتش باجي",
        navInspiration: "أفكار للرحلات",
        searchPlaceholder: "دوّر على رحلة، الجزيرة البيضاء، بيتش باجي، قهوة الفرشا...",
        searchBtn: "دوّر",
        crumbHome: "الرئيسية", crumbEgypt: "مصر", crumbSinai: "جنوب سيناء", crumbSharm: "شرم الشيخ",
        heroTitle: "اكتشف شرم الشيخ",
        heroSubtitle: "شعاب مرجانية مخفية، وسفاري في صحراء سيناء، وأماكن محلية مميزة مع شارم سيكريتس.",
        selectDateLabel: "اختار التاريخ", travelersLabel: "المسافرين",
        guestOpt1: "فرد واحد", guestOpt2: "فردين", guestOpt4: "عيلة (4 أفراد)",
        airportEyebrow: "المطار", airportTitle: "خدمات المطار في شرم الشيخ (SSH)", airportSub: "استقبال ومساعدة، صالة VIP، وتوصيل للطيارة. اختار المستوى اللي يناسبك.", airportView: "التفاصيل",
        checkAvailability: "شوف المتاح",
        toursSectionTitle: "الأنشطة والرحلات في شرم الشيخ",
        showingCount: (n) => `بنعرض <span class="font-bold text-navy-900">${n}</span> تجربة محلية متأكدة`,
        filterPickup: "استقبال من الفندق",
        sortRecommended: "الترتيب: المقترح", sortPriceAsc: "السعر: من الأقل", sortPriceDesc: "السعر: من الأعلى",
        activeFiltersLabel: "الفلاتر المختارة:", clearAllFilters: "شيل كل الفلاتر",
        emptyTitle: "مفيش رحلات مطابقة", emptyDesc: "جرّب تشيل كلمات البحث أو ترجع لكل الأنشطة.", showAllBtn: "اعرض كل الأنشطة",
        fromLabel: "من", perPerson: "للفرد",
        sightsEyebrow: "أماكن لازم تشوفها", sightsTitle: "أشهر أماكن شرم الشيخ", activitiesBadge: (n) => `${n} نشاط`,
        guidesEyebrow: "حكايات من أهل البلد", guidesTitle: "دليل السفر وأسرار شرم الشيخ", readGuideBtn: "اقرا الدليل",
        newsBadge: "عروض وخرايط سرية", newsTitle: "اعرف أسرار شرم الشيخ كل أسبوع",
        newsDesc: "خصومات يخت الغروب، وأماكن الشعاب المخفية، ودليل رصد النجوم في سيناء على إيميلك.",
        newsBtn: "افتح الأسرار",
        modalHighlights: "أهم المميزات", modalItinerary: "خط السير", modalIncluded: "اللي شامل السعر",
        modalPerAdult: "/ للفرد", modalTourDate: "تاريخ الرحلة", modalAdultsLabel: "كبار (13+)", modalChildrenLabel: "أطفال (3–12)",
        modalTotal: "الإجمالي", modalReserveBtn: "احجز دلوقتي وادفع بعدين", selectAdultsFirst: "ضيف فرد كبير واحد على الأقل قبل الحجز.",
        drawerWishlistTitle: "قائمة الأمنيات", drawerCartTitle: "حجوزاتك"
      },
'''

AR_CAT = {
 "All Activities":"كل الأنشطة","Airport services":"خدمات المطار","Day trips":"رحلات يوم واحد",
 "Snorkeling & Diving":"سنوركلينج وغطس","Desert safaris":"سفاري صحراء","Quads & ATVs":"كواد وبيتش باجي",
 "Boat cruises":"رحلات يخت","Culture & history":"ثقافة وتاريخ","Wellness & spas":"سبا واستجمام",
 "Luxury":"رحلات فاخرة","Pyramids & Cairo":"أهرامات والقاهرة"}
AR_BADGE = {"Top pick":"الأنسب","Bestseller":"الأكثر حجزاً","Secret Gem":"مكان سري","Luxury":"فاخر","Airport service":"خدمة مطار"}
AR_SIGHT = {
 "Farsha Café": ("قهوة الفرشا","قهوة على الجبل بفوانيس قديمة"),
 "Ras Muhammad National Park": ("محمية راس محمد","شعاب مرجانية عالمية، والبحيرة السحرية، والجزيرة البيضاء"),
 "Old Market & Al Sahaba": ("السوق القديم وجامع الصحابة","مآذن منوّرة، أسواق بهارات، وفوانيس مصنوعة بإيد"),
}
AR_GUIDE = {
 1: dict(readTime="قراءة 5 دقايق", tag="لازم تعملها",
         title="حاجات تعملها في شرم الشيخ متفوتهاش",
         excerpt="من المشي على رملة الجزيرة البيضاء لسفاري بيتش باجي وقت الغروب...",
         full=["شرم الشيخ بين جبال سيناء الذهبية والبحر الأحمر.",
               "1. اطلع بدري للجزيرة البيضاء وراس محمد.",
               "2. سفاري بيتش باجي وقت الغروب في وادي الصدى وشاي حبك بدوي."]),
 2: dict(readTime="قراءة 4 دقايق", tag="ليل شرم",
         title="شرم الشيخ بالليل: أحلى حاجات بعد الغروب",
         excerpt="جوامع منوّرة، ورصد نجوم بتليسكوب، وفوانيس على البحر...",
         full=["لما الشمس تغيب ورا جبال سيناء، شرم بتتحول لواحة فوانيس.",
               "زور جامع الصحابة وقت الغروب واقعد في قهوة الفرشا على الشعاب."]),
}

def js(v):
    return json.dumps(v, ensure_ascii=False)

s = src

# 1. AR UI strings at the top of UI_STRINGS
s = s.replace("    const UI_STRINGS = {\n      EN: {", "    const UI_STRINGS = {\n" + AR_UI + "      EN: {", 1)

# 2. categories + badges
for k, v in AR_CAT.items():
    pat = re.compile(r'("%s": \{[^}]*?RU: "[^"]*")\s*\}' % re.escape(k))
    s, n = pat.subn(lambda m: m.group(1) + ', AR: ' + js(v) + ' }', s, count=1)
    assert n == 1, k
for k, v in AR_BADGE.items():
    pat = re.compile(r'("%s": \{[^}]*?RU: "[^"]*")\s*\}' % re.escape(k))
    s, n = pat.subn(lambda m: m.group(1) + ', AR: ' + js(v) + ' }', s, count=1)
    if n == 0:  # "Airport service" has no entry yet
        s = s.replace('    const BADGE_LABELS = {\n', '    const BADGE_LABELS = {\n      "Airport service": { EN: "Airport service", BG: "Летищна услуга", RU: "Аэропортовая услуга", AR: "خدمة مطار" },\n', 1)

# 3. tours: AR into each multilingual field
for tid, slug in SLUGS.items():
    d = ar_page_data(slug)
    start = s.index('        id: %d,' % tid)
    nxt = s.find('\n      {\n        id: ', start + 10)
    end = nxt if nxt > 0 else s.index('\n    ];', start)
    block = s[start:end]
    en_feat = re.search(r'features: \{ EN: "([^"]*)"', block).group(1)
    for field, value_js in (('title', js(d['title'])), ('duration', js(d['dur'])),
                            ('features', js(FEAT.get(en_feat, en_feat))), ('highlights', js(d['hl'])),
                            ('itinerary', js(d['itin'])), ('included', js(d['inc']))):
        pat = re.compile(r'(\n        %s: \{[\s\S]*?)(\n        \})' % field)
        m = pat.search(block)
        assert m, (tid, field)
        block = block[:m.end(1)] + ',\n          AR: ' + value_js + block[m.end(1):]
    s = s[:start] + block + s[end:]

# 4. top sights
for en, (nm, tl) in AR_SIGHT.items():
    pat = re.compile(r'(name: \{ EN: "%s"[^}]*?RU: "[^"]*")\s*\}' % re.escape(en))
    s, n = pat.subn(lambda m: m.group(1) + ', AR: ' + js(nm) + ' }', s, count=1)
    assert n == 1, en
    idx = s.index('name: { EN: "%s"' % en)
    seg_end = s.find('image:', idx)
    seg = s[idx:seg_end]
    pat2 = re.compile(r'(tagline: \{[\s\S]*?RU: "[^"]*")(\s*\})')
    seg2, n2 = pat2.subn(lambda m: m.group(1) + ', AR: ' + js(tl) + m.group(2), seg, count=1)
    assert n2 == 1, en
    s = s[:idx] + seg2 + s[seg_end:]

# 5. travel guides
for gid, g in AR_GUIDE.items():
    start = s.index('        id: %d,\n        readTime:' % gid)
    end = s.find('\n      {\n        id: ', start + 5)
    if end < 0: end = s.index('\n    ];', start)
    block = s[start:end]
    for field, value_js, arr in (('readTime', g['readTime'], False), ('tag', g['tag'], False),
                                 ('title', g['title'], False), ('excerpt', g['excerpt'], False),
                                 ('fullContent', g['full'], True)):
        if arr:
            pat = re.compile(r'(\n\s*%s: \{[\s\S]*?RU: \[[\s\S]*?\])(\n\s*\})' % field)
        else:
            pat = re.compile(r'(\n\s*%s: \{[^}]*?RU: "[^"]*")(\s*\})' % field)
        m = pat.search(block)
        assert m, (gid, field)
        if arr:
            block = block[:m.end(1)] + ',\n            AR: ' + js(value_js) + block[m.end(1):]
        else:
            block = block[:m.end(1)] + ', AR: ' + js(value_js) + m.group(2) + block[m.end(2):]
    s = s[:start] + block + s[end:]

# 6. trip links follow the language
s = s.replace("const prefix = state.lang === 'BG' ? '/bg' : (state.lang === 'RU' ? '/ru' : '');",
              "const prefix = state.lang === 'AR' ? '/ar' : state.lang === 'BG' ? '/bg' : state.lang === 'RU' ? '/ru' : '';")

# 7. default language per page
s = s.replace("    let state = {\n      lang: 'EN',", "    const PAGE_LANG = 'EN';\n    let state = {\n      lang: PAGE_LANG,", 1)
s = s.replace("      applyLanguage('EN');", "      applyLanguage(PAGE_LANG);\n      const lsSel = document.getElementById('language-selector');\n      if (lsSel) lsSel.value = PAGE_LANG;", 1)

# 8. the switch navigates to the matching home and remembers the choice
s = s.replace("""      document.getElementById('language-selector').addEventListener('change', (e) => {
        applyLanguage(e.target.value);
      });""",
"""      document.getElementById('language-selector').addEventListener('change', (e) => {
        const L = e.target.value;
        try { localStorage.setItem('ss_lang', L.toLowerCase()); } catch (err) {}
        location.href = (L === 'EN') ? '/' : '/' + L.toLowerCase() + '/';
      });""", 1)
s = s.replace('<option value="EN">🇬🇧 EN</option>\n                <option value="BG">🇧🇬 БГ</option>\n                <option value="RU">🇷🇺 РУ</option>',
              '<option value="EN">🇬🇧 EN</option>\n                <option value="AR">🇪🇬 العربية</option>\n                <option value="BG">🇧🇬 БГ</option>\n                <option value="RU">🇷🇺 РУ</option>', 1)

# 9. home hreflang + the sticking script
HOME_ALT = ('<link rel="alternate" hreflang="en" href="{B}/">\n'
            '<link rel="alternate" hreflang="ar" href="{B}/ar/">\n'
            '<link rel="alternate" hreflang="bg" href="{B}/bg/">\n'
            '<link rel="alternate" hreflang="ru" href="{B}/ru/">\n'
            '<link rel="alternate" hreflang="x-default" href="{B}/">\n').replace('{B}', BASE)
STICK = """<script>
(function () {
  // The language a visitor picked last time sticks as they move between pages. A first-time
  // visitor always lands on the English page: the browser's own language never redirects anyone.
  try {
    var want = localStorage.getItem('ss_lang');
    if (want) {
      var here = document.documentElement.lang;
      if (want !== here) {
        var alt = document.querySelector('link[rel="alternate"][hreflang="' + want + '"]');
        if (alt && alt.href && alt.href.indexOf(location.pathname) === -1) location.replace(alt.href);
      }
    }
    document.addEventListener('click', function (e) {
      var a = e.target.closest ? e.target.closest('a[hreflang]') : null;
      if (a) { try { localStorage.setItem('ss_lang', a.getAttribute('hreflang')); } catch (err) {} }
    });
  } catch (err) {}
})();
</script>
</body>"""

if 'hreflang="bg"' not in s.split('</head>')[0]:
    s = s.replace('<link rel="canonical" href="%s/">' % BASE if ('<link rel="canonical" href="%s/">' % BASE) in s else '</head>',
                  ('<link rel="canonical" href="%s/">\n' % BASE) + HOME_ALT + '</head>' if ('<link rel="canonical" href="%s/">' % BASE) in s else HOME_ALT + '</head>', 1)
s = s.replace('</body>', STICK, 1)

io.open('index.html', 'w', encoding='utf-8').write(s)

# 10. per-language homes
def variant(lang, langcode, path, direction='ltr'):
    t = s
    t = t.replace("const PAGE_LANG = 'EN';", "const PAGE_LANG = '%s';" % lang, 1)
    t = t.replace('<html lang="en"', '<html lang="%s"' % langcode, 1)
    if direction == 'rtl':
        t = t.replace('<html lang="%s"' % langcode, '<html lang="%s" dir="rtl"' % langcode, 1)
    # canonical + alternates
    t = re.sub(r'<link rel="canonical" href="[^"]*"\s*/?>', '<link rel="canonical" href="%s%s">' % (BASE, path), t, count=1)
    t = re.sub(r'(<link rel="alternate" hreflang="[a-z-]+" href="[^"]*">\n)+', HOME_ALT, t, count=1)
    return t

os.makedirs('ar', exist_ok=True); os.makedirs('bg', exist_ok=True); os.makedirs('ru', exist_ok=True)
io.open('ar/index.html', 'w', encoding='utf-8').write(variant('AR', 'ar', '/ar/', 'rtl'))
io.open('bg/index.html', 'w', encoding='utf-8').write(variant('BG', 'bg', '/bg/'))
io.open('ru/index.html', 'w', encoding='utf-8').write(variant('RU', 'ru', '/ru/'))

# 11. the sticking script on every other Sharm page
import glob
others = ['tours/index.html','bg/tours/index.html','ru/tours/index.html','ar/tours/index.html',
          'airport-services.html','bg/airport-services.html','ru/airport-services.html','ar/airport-services.html']
for d in ('tours','bg/tours','ru/tours','ar/tours'):
    others += [f for f in sorted(glob.glob(d+'/*.html')) if not f.endswith('index.html')]
for f in others:
    t = io.open(f, encoding='utf-8').read()
    if 'ss_lang' in t: continue
    t = t.replace('</body>', STICK, 1)
    io.open(f, 'w', encoding='utf-8').write(t)

# 12. sitemap
sm = io.open('sitemap.xml', encoding='utf-8').read()
for p in ('bg/', 'ru/', 'ar/'):
    loc = 'https://ihabjaz0406-stack.github.io/' + p
    if loc not in sm:
        sm = sm.replace('</urlset>', '  <url><loc>%s</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>\n</urlset>' % loc)
io.open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('homes written; sitemap urls', sm.count('<url>'))
