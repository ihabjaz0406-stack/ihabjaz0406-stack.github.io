#!/usr/bin/env python3
"""Repair the tour data: drop the misplaced AR keys and give duration/features their AR value."""
import io, re, html as H, json

SLUGS = {1:"ras-mohamed-white-island-snorkeling",2:"ras-mohamed-dive-and-snorkel",
 3:"quad-camel-bedouin-dinner-stargazing",4:"sharm-city-tour-old-market-farsha",
 5:"cairo-day-trip-pyramids-gem",6:"ras-mohammed-vip-yacht-cruise",
 7:"hammam-spa-full-body-massage",8:"jeep-colored-canyon-blue-hole-dahab",
 9:"airport-meet-and-assist",10:"airport-vip-plus-lounge",11:"airport-vip-elite-ramp-transfer"}

def dur_of(slug):
    t = io.open(f'ar/tours/{slug}.html', encoding='utf-8').read()
    m = re.search(r'المدة: <b>(.*?)</b>', t)
    return H.unescape(m.group(1)) if m else 'للرحلة'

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

def fix(path):
    s = io.open(path, encoding='utf-8').read()
    for tid, slug in SLUGS.items():
        start = s.index('        id: %d,' % tid)
        nxt = s.find('\n      {\n        id: ', start + 10)
        end = nxt if nxt > 0 else s.index('\n    ];', start)
        block = s[start:end]
        d_ar = dur_of(slug)
        en_feat = re.search(r'features: \{ EN: "([^"]*)"', block).group(1)
        f_ar = FEAT.get(en_feat, en_feat)
        # 1. drop the AR keys that landed inside highlights
        for junk in (d_ar, f_ar):
            block = block.replace('\n          AR: %s,' % json.dumps(junk, ensure_ascii=False), '')
        # 2. single-line duration / features get their AR value
        if not re.search(r'duration: \{[^}]*AR:', block):
            block = re.sub(r'(duration: \{ EN: "[^"]*", BG: "[^"]*", RU: "[^"]*")(\s*\})',
                           lambda m: m.group(1) + ', AR: ' + json.dumps(d_ar, ensure_ascii=False) + m.group(2), block, count=1)
        if not re.search(r'features: \{[^}]*AR:', block):
            block = re.sub(r'(features: \{ EN: "[^"]*", BG: "[^"]*", RU: "[^"]*")(\s*\})',
                           lambda m: m.group(1) + ', AR: ' + json.dumps(f_ar, ensure_ascii=False) + m.group(2), block, count=1)
        s = s[:start] + block + s[end:]
    io.open(path, 'w', encoding='utf-8').write(s)

for f in ('index.html', 'ar/index.html', 'bg/index.html', 'ru/index.html'):
    fix(f)
    t = io.open(f, encoding='utf-8').read()
    print(f, 'dupAR-in-highlights left:', len(re.findall(r'AR: "[^"]*",\n          AR: \[', t)),
          '| duration AR:', len(re.findall(r'duration: \{[^}]*AR:', t)),
          '| features AR:', len(re.findall(r'features: \{[^}]*AR:', t)))
