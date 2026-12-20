#!/usr/bin/env python3
# Add the five new services to the "All trips" catalogue page in every language.
# Cards show "price on request" and no duration.
import re, html, sys
sys.path.insert(0, '/tmp/ss')
from gen_missing_services import SERVICES, L

CAT = {
 'en': {'private-airport-transfer':'Transfer','petra-day-trip':'Day trip','jeep-safari-morning':'Desert safari',
        'sunrise-quad-bike-safari':'Desert safari','st-catherine-monastery-dahab':'Day trip'},
 'ar': {'private-airport-transfer':'توصيل','petra-day-trip':'رحلة يوم واحد','jeep-safari-morning':'سفاري صحراء',
        'sunrise-quad-bike-safari':'سفاري صحراء','st-catherine-monastery-dahab':'رحلة يوم واحد'},
 'ru': {'private-airport-transfer':'Трансфер','petra-day-trip':'Однодневная поездка','jeep-safari-morning':'Сафари по пустыне',
        'sunrise-quad-bike-safari':'Сафари по пустыне','st-catherine-monastery-dahab':'Однодневная поездка'},
 'it': {'private-airport-transfer':'Trasferimento','petra-day-trip':'Gita di un giorno','jeep-safari-morning':'Safari nel deserto',
        'sunrise-quad-bike-safari':'Safari nel deserto','st-catherine-monastery-dahab':'Gita di un giorno'},
 'bg': {'private-airport-transfer':'Трансфер','petra-day-trip':'Еднодневна екскурзия','jeep-safari-morning':'Сафари в пустинята',
        'sunrise-quad-bike-safari':'Сафари в пустинята','st-catherine-monastery-dahab':'Еднодневна екскурзия'},
}
META = {
 'en': {'private-airport-transfer':'Private car · Door to door','_':'Hotel pickup included'},
 'ar': {'private-airport-transfer':'عربية خاصة · من الباب للباب','_':'الاستقبال من الفندق شامل'},
 'ru': {'private-airport-transfer':'Частный автомобиль · От двери до двери','_':'Трансфер из отеля включён'},
 'it': {'private-airport-transfer':'Auto privata · Porta a porta','_':"Pickup in hotel incluso"},
 'bg': {'private-airport-transfer':'Частен автомобил · От врата до врата','_':'Включен трансфер от хотела'},
}
ORDER = ['private-airport-transfer','petra-day-trip','jeep-safari-morning','sunrise-quad-bike-safari','st-catherine-monastery-dahab']
FILES = {'en':'tours/index.html','ar':'ar/tours/index.html','ru':'ru/tours/index.html','it':'it/tours/index.html','bg':'bg/tours/index.html'}
PREFIX = {'en':'/tours/','ar':'/ar/tours/','ru':'/ru/tours/','it':'/it/tours/','bg':'/bg/tours/'}

by_slug = {s['slug']: s for s in SERVICES}
for lang, path in FILES.items():
    s = open(path, encoding='utf-8').read()
    # drop any earlier copy of these cards so re-runs stay in order
    for slug in ORDER:
        href = '%s%s.html' % (PREFIX[lang], slug)
        s = re.sub(r'<a class="card" href="%s">.*?</a>' % re.escape(href), '', s, flags=re.S)
    cards = []
    for slug in ORDER:
        svc = by_slug[slug]
        c = svc['c'][lang]
        href = '%s%s.html' % (PREFIX[lang], slug)
        IMGSTYLE = 'width:100%%;height:170px;object-fit:cover;border-radius:10px;margin:0 0 9px;display:block'
        if svc.get('img'):
            img = '<img src="%s" alt="%s" loading="lazy" decoding="async" style="%s">' % (
                html.escape(svc['img']['src'], quote=True), html.escape(c['name']), IMGSTYLE)
        else:
            img = ('<div aria-hidden="true" style="width:100%%;height:170px;border-radius:10px;margin:0 0 9px;'
                   'background:linear-gradient(135deg,#1A2B49,#33517d)"></div>')
        meta = META[lang].get(slug) or META[lang]['_']
        cards.append('<a class="card" href="%s">%s<p class="cat">%s</p><h3>%s</h3><p class="meta">%s</p><p class="price"><b>%s</b></p></a>'
                     % (href, img, CAT[lang][slug], html.escape(c['name']), html.escape(meta), L[lang]['on_request']))
    i = s.find('<section id="all-trips">')
    j = s.find('</div></section>', i)
    assert i > 0 and j > 0, path
    s = s[:j] + ''.join(cards) + s[j:]
    open(path, 'w', encoding='utf-8').write(s)
    print(lang, 'wrote', len(cards), 'new cards ->', path)
