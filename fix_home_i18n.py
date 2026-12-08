#!/usr/bin/env python3
"""Fix the last English leaks on the home page in Arabic (and BG/RU)."""
import io, re, json

KEYS = {
 'heroBadge':  ("(n) => `OFFICIAL LOCAL MARKETPLACE • ${n} CURATED EXPERIENCES`",
                "(n) => `ОФИЦИАЛЕН МЕСТЕН ПАЗАР • ${n} ИЗБРАНИ ИЗЖИВЯВАНИЯ`",
                "(n) => `ОФИЦИАЛЬНЫЙ МЕСТНЫЙ МАРКЕТПЛЕЙС • ${n} ОТОБРАННЫХ ВПЕЧАТЛЕНИЙ`",
                "(n) => `سوق محلي رسمي • ${n} تجربة مختارة`"),
 'footerTrips': ('"Trips & airport services"', '"Екскурзии и летищни услуги"',
                 '"Туры и аэропортовые услуги"', '"الرحلات وخدمات المطار"'),
 'subscribed':  ('"Welcome aboard! Thank you for subscribing."', '"Добре дошли! Благодарим за абонамента."',
                 '"Добро пожаловать! Спасибо за подписку."', '"أهلاً بيك! شكراً لاشتراكك."'),
}

def patch(path):
    s = io.open(path, encoding='utf-8').read()
    # 1. new UI keys, inserted at the top of each language block that lacks them
    order = ['AR', 'EN', 'BG', 'RU']
    keyidx = {'EN': 0, 'BG': 1, 'RU': 2, 'AR': 3}
    for idx, lang in enumerate(order):
        ki = keyidx[lang]
        block = "        heroBadge: %s,\n        footerTrips: %s,\n        subscribed: %s,\n" % (
            KEYS['heroBadge'][ki], KEYS['footerTrips'][ki], KEYS['subscribed'][ki])
        marker = "      %s: {\n" % lang
        if marker not in s:
            continue
        st = s.index(marker) + len(marker)
        ends = [s.index("      %s: {\n" % l, st) for l in order[idx + 1:] if ("      %s: {\n" % l) in s[st:]]
        en = min(ends) if ends else s.index("    };", st)
        if 'heroBadge:' not in s[st:en]:
            s = s[:st] + block + s[st:]

    # 2. the hero badge line and the newsletter confirmation now follow the language
    s = s.replace("        heroBadge.textContent = `OFFICIAL LOCAL MARKETPLACE • ${cms.tours.length} CURATED EXPERIENCES`;",
                  "        heroBadge.textContent = t('heroBadge', cms.tours.length);")
    s = s.replace('>Welcome aboard! Thank you for subscribing.<', ' data-i18n="subscribed">Welcome aboard! Thank you for subscribing.<')

    # 3. airport services are priced per flight, not per person
    s = s.replace('duration: { EN: "Per flight", BG: "На полет", RU: "За рейс" }',
                  'duration: { EN: "Per flight", BG: "На полет", RU: "За рейс", AR: "للرحلة" }')
    s = s.replace('duration: { EN: "Per flight", BG: "На полет", RU: "За рейс", AR: "" }',
                  'duration: { EN: "Per flight", BG: "На полет", RU: "За рейс", AR: "للرحلة" }')

    # 4. the footer trip list follows the language, in the language's own paths
    s = s.replace('<h2 class="text-[11px] font-extrabold uppercase tracking-wider text-white/50">Trips &amp; airport services</h2>',
                  '<h2 data-i18n="footerTrips" class="text-[11px] font-extrabold uppercase tracking-wider text-white/50">Trips &amp; airport services</h2>')
    s = re.sub(r'<ul class="mt-3 grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-x-5 gap-y-1.5 text-xs">[\s\S]*?</ul>',
               '<ul id="footer-tour-links" class="mt-3 grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-x-5 gap-y-1.5 text-xs"></ul>', s, count=1)
    if 'renderFooterLinks' not in s:
        s = s.replace("    function applyLanguage(newLang) {\n      state.lang = newLang;",
"""    function renderFooterLinks() {
      const ul = document.getElementById('footer-tour-links');
      if (!ul) return;
      ul.innerHTML = cms.tours.map(tour => {
        const name = (tour.title && (tour.title[state.lang] || tour.title.EN)) || '';
        const url = tourPageUrl(tour.id) || '#';
        return `<li><a href="${url}" class="text-white/75 hover:text-white underline-offset-2 hover:underline">${name}</a></li>`;
      }).join('');
    }

    function applyLanguage(newLang) {
      state.lang = newLang;""", 1)
        s = s.replace("      document.getElementById('global-search-input').placeholder = t('searchPlaceholder');",
                      "      document.getElementById('global-search-input').placeholder = t('searchPlaceholder');\n      renderFooterLinks();", 1)
    io.open(path, 'w', encoding='utf-8').write(s)
    return 'heroBadge' in s and 'renderFooterLinks' in s

for f in ('index.html', 'ar/index.html', 'bg/index.html', 'ru/index.html'):
    print(f, patch(f))
