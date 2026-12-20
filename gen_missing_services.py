#!/usr/bin/env python3
# Build the five missing Sharm Secrets service pages in all five languages,
# from the existing per-language trip page as the layout skeleton.
# Prices are "on request": no invented numbers, no invented durations.
import json, re, os

ROOT = '/tmp/ss'
SKEL = {
    'en': 'tours/jeep-colored-canyon-blue-hole-dahab.html',
    'ar': 'ar/tours/jeep-colored-canyon-blue-hole-dahab.html',
    'ru': 'ru/tours/jeep-colored-canyon-blue-hole-dahab.html',
    'it': 'it/tours/jeep-colored-canyon-blue-hole-dahab.html',
    'bg': 'bg/tours/jeep-colored-canyon-blue-hole-dahab.html',
}
OUTDIR = {
    'en': 'tours',
    'ar': 'ar/tours',
    'ru': 'ru/tours',
    'it': 'it/tours',
    'bg': 'bg/tours',
}
LANGNAME = {'en': 'en', 'ar': 'ar', 'ru': 'ru', 'it': 'it', 'bg': 'bg'}

# ---- fixed wording pulled from the existing pages -------------------------
L = {
 'en': dict(
   credit_prefix='Photo: ', on_request='Price on request', on_request_short='On request', price_label='Price', category_label='Category',
   pickup_label='Hotel pickup', pickup_value='Included', meet_label='Meeting point',
   meet_value='Airport arrivals', time_label='Time', start_label='Start',
   highlights='Highlights', includes='What is included',
   total_label='Total', note_default='Send the date and how many adults and children. We confirm on WhatsApp.',
   msg=lambda name: ("Hello Sharm Secrets! I would like to book: " + name +
                     ". Name: {n}. Date: {d}. Adults: {a}, children: {c}. Please send me the price."),
   reserve='Reserve on WhatsApp', title_suffix=' | Sharm Secrets'),
 'ar': dict(
   credit_prefix='الصورة: ', on_request='السعر حسب الطلب', on_request_short='حسب الطلب', price_label='السعر', category_label='النوع',
   pickup_label='الاستقبال من الفندق', pickup_value='شامل', meet_label='مكان اللقاء',
   meet_value='صالة الوصول بالمطار', time_label='الوقت', start_label='البداية',
   highlights='أهم المميزات', includes='اللي شامل السعر',
   total_label='السعر', note_default='ابعتوا التاريخ وعدد الأشخاص، وإحنا بنأكد على واتساب.',
   msg=lambda name: ("مرحبًا شرم سيكرتس! عايز أحجز: " + name +
                     ". الاسم: {n}. التاريخ: {d}. كبار: {a}، أطفال: {c}. من فضلكم ابعتوا لي السعر."),
   reserve='احجز على واتساب', title_suffix=''),
 'ru': dict(
   credit_prefix='Фото: ', on_request='Цена по запросу', on_request_short='По запросу', price_label='Цена', category_label='Категория',
   pickup_label='Трансфер из отеля', pickup_value='Включён', meet_label='Место встречи',
   meet_value='Зал прилёта в аэропорту', time_label='Время', start_label='Начало',
   highlights='Главное', includes='Что включено',
   total_label='Цена', note_default='Напишите дату и число гостей. Подтвердим в WhatsApp.',
   msg=lambda name: ("Здравствуйте, Sharm Secrets! Хочу забронировать: " + name +
                     ". Имя: {n}. Дата: {d}. Взрослых: {a}, детей: {c}. Пришлите, пожалуйста, стоимость."),
   reserve='Забронировать в WhatsApp', title_suffix=' | Sharm Secrets'),
 'it': dict(
   credit_prefix='Foto: ', on_request='Prezzo su richiesta', on_request_short='Su richiesta', price_label='Prezzo', category_label='Categoria',
   pickup_label='Pickup in hotel', pickup_value='Incluso', meet_label='Punto d\'incontro',
   meet_value='Arrivi in aeroporto', time_label='Orario', start_label='Partenza',
   highlights='Punti forti', includes='Cosa è incluso',
   total_label='Prezzo', note_default='Indicate la data e quante persone. Confermiamo su WhatsApp.',
   msg=lambda name: ("Ciao Sharm Secrets! Vorrei prenotare: " + name +
                     ". Nome: {n}. Data: {d}. Adulti: {a}, bambini: {c}. Per favore inviatemi il prezzo."),
   reserve='Prenota su WhatsApp', title_suffix=' | Sharm Secrets'),
 'bg': dict(
   credit_prefix='Снимка: ', on_request='Цена при запитване', on_request_short='При запитване', price_label='Цена', category_label='Категория',
   pickup_label='Трансфер от хотела', pickup_value='Включен', meet_label='Място на среща',
   meet_value='Зала пристигане на летището', time_label='Време', start_label='Начало',
   highlights='Акценти', includes='Включено в цената',
   total_label='Цена', note_default='Изпратете дата и брой хора. Потвърждаваме в WhatsApp.',
   msg=lambda name: ("Здравейте, Sharm Secrets! Искам да резервирам: " + name +
                     ". Име: {n}. Дата: {d}. Възрастни: {a}, деца: {c}. Моля, изпратете ми цената."),
   reserve='Резервирайте в WhatsApp', title_suffix=' | Sharm Secrets'),
}

# ---- the five services ----------------------------------------------------
SERVICES = [
 dict(slug='private-airport-transfer',
      img=dict(src='https://thumb.wikimedia.org/wikipedia/commons/thumb/4/48/Arival_Hall_At_Sharm_El-Sheikh_Airport.jpg/960px-Arival_Hall_At_Sharm_El-Sheikh_Airport.jpg',
               credit='Photo: Wikimedia Commons, CC BY-SA · Sharm Secrets'),
      c={ 'en': dict(name='Private Airport Transfer',
              lead='A private car between Sharm El Sheikh airport and your hotel, for your own group only.',
              highlights=['Driver waits for you in the arrivals hall with your name',
                          'Private car for your group, no shared shuttle',
                          'Hotel drop-off, and pick-up for the way back',
                          'Flight number confirmed with you before the day'],
              includes=['Private car and driver','Meet and greet in the arrivals hall','Luggage space for the group','One way or return, your choice'],
              category='Transfer',
              note='Send the date, your flight number and how many people. We confirm the price on WhatsApp.'),
           'ar': dict(name='توصيل خاص من وإلى المطار',
              lead='عربية خاصة بين مطار شرم الشيخ والفندق، ليكم لوحدكم.',
              highlights=['السواق مستنيكم في صالة الوصول بلوحة باسمكم','عربية خاصة للمجموعة، مش أتوبيس مشترك','توصيل للفندق، واستقبال في يوم الرجوع','بنأكد رقم الرحلة معاكم قبل اليوم'],
              includes=['عربية خاصة وسواق','استقبال في صالة الوصول','مساحة للشنط','اتجاه واحد أو ذهاب وعودة زي ما تحبوا'],
              category='توصيل',
              note='ابعتوا التاريخ ورقم الرحلة وعدد الأشخاص، وإحنا بنأكد السعر على واتساب.'),
           'ru': dict(name='Частный трансфер из аэропорта',
              lead='Частный автомобиль между аэропортом Шарм-эль-Шейха и вашим отелем, только для вашей группы.',
              highlights=['Водитель ждёт в зале прилёта с табличкой','Частный автомобиль, без общих шаттлов','Доставка в отель и встреча на обратный путь','Номер рейса подтверждаем заранее'],
              includes=['Автомобиль и водитель','Встреча в зале прилёта','Место для багажа','В одну сторону или туда и обратно'],
              category='Трансфер',
              note='Напишите дату, номер рейса и число гостей. Стоимость подтвердим в WhatsApp.'),
           'it': dict(name="Trasferimento privato dall'aeroporto",
              lead="Auto privata tra l'aeroporto di Sharm El Sheikh e il vostro hotel, solo per il vostro gruppo.",
              highlights=["L'autista vi aspetta agli arrivi con il vostro nome",'Auto privata, nessuno shuttle condiviso','Viaggio in hotel e ripresa per il ritorno','Numero del volo confermato prima della partenza'],
              includes=['Auto privata e autista','Accoglienza agli arrivi','Spazio per i bagagli','Solo andata o andata e ritorno'],
              category='Trasferimento',
              note='Inviate la data, il numero del volo e quante persone. Confermiamo il prezzo su WhatsApp.'),
           'bg': dict(name='Частен трансфер от летището',
              lead='Частен автомобил между летището на Шарм ел Шейх и вашия хотел, само за вашата група.',
              highlights=['Шофьорът ви чака в зала пристигане с табелка','Частен автомобил, без общ трансфер','Трансфер до хотела и посрещане за връщане','Номерът на полета се потвърждава предварително'],
              includes=['Автомобил и шофьор','Посрещане в зала пристигане','Място за багажа','Еднопосочно или двупосочно'],
              category='Трансфер',
              note='Изпратете дата, номер на полета и брой хора. Цената потвърждаваме в WhatsApp.'),
      }, fact3='meet'),

 dict(slug='petra-day-trip',
      img=dict(src='/img/petra/petra-1.jpg', credit='Sharm Secrets'),
      c={ 'en': dict(name='Petra Day Trip by Ferry',
              lead='A full day from Sharm El Sheikh to Petra in Jordan: ferry across the Gulf of Aqaba, then the rose-red city with a guide.',
              highlights=['Ferry crossing to Aqaba','Guided walk through the Siq to the Treasury','Free time inside Petra','Back to Sharm the same day'],
              includes=['Hotel pickup and drop-off','Ferry tickets','Guide in Petra','Entry ticket to Petra'],
              category='Day trip',
              note='Send the date and how many adults and children. We confirm the price and the pickup time on WhatsApp.'),
           'ar': dict(name='رحلة بترا بالعبارة',
              lead='يوم كامل من شرم الشيخ لبترا في الأردن: عبارة عبر خليج العقبة، وبعدها المدينة الوردية مع مرشد.',
              highlights=['عبور بالعبارة للعقبة','مشي مع المرشد في السيق لحد الخزنة','وقت حر جوه بترا','الرجوع لشرم في نفس اليوم'],
              includes=['الاستقبال من الفندق والرجوع','تذاكر العبارة','مرشد في بترا','تذكرة دخول بترا'],
              category='رحلة يوم واحد',
              note='ابعتوا التاريخ وعدد الكبار والأطفال، وإحنا بنأكد السعر وميعاد الاستقبال على واتساب.'),
           'ru': dict(name='Петра на пароме за один день',
              lead='Полный день из Шарм-эль-Шейха в Петру в Иордании: паром через залив Акаба, затем розовый город с гидом.',
              highlights=['Переезд на пароме в Акабу','С гидом по ущелью Сик к Сокровищнице','Свободное время в Петре','Возвращение в Шарм в тот же день'],
              includes=['Трансфер из отеля и обратно','Билеты на паром','Гид в Петре','Входной билет в Петру'],
              category='Однодневная экскурсия',
              note='Напишите дату и число взрослых и детей. Стоимость и время трансфера подтвердим в WhatsApp.'),
           'it': dict(name='Petra in giornata con il traghetto',
              lead='Una giornata intera da Sharm El Sheikh a Petra, in Giordania: traghetto sul golfo di Aqaba e poi la città rosa con la guida.',
              highlights=['Traversata in traghetto per Aqaba','Passeggiata guidata nel Siq fino al Tesoro','Tempo libero dentro Petra','Ritorno a Sharm in giornata'],
              includes=['Pickup e rientro in hotel','Biglietti del traghetto','Guida a Petra',"Biglietto d'ingresso a Petra"],
              category='Day trip',
              note='Inviate la data e quanti adulti e bambini. Confermiamo prezzo e orario di pickup su WhatsApp.'),
           'bg': dict(name='Петра с ферибот за един ден',
              lead='Цял ден от Шарм ел Шейх до Петра в Йордания: ферибот през залива Акаба, после розовият град с гид.',
              highlights=['Преход с ферибот до Акаба','Разходка с гид през Сик до Съкровищницата','Свободно време в Петра','Връщане в Шарм същия ден'],
              includes=['Трансфер от хотела и обратно','Билети за ферибота','Гид в Петра','Входен билет за Петра'],
              category='Еднодневна екскурзия',
              note='Изпратете дата и брой възрастни и деца. Цената и часът на трансфера се потвърждават в WhatsApp.'),
      }, fact3='pickup'),

 dict(slug='jeep-safari-morning',
      img=None,
      c={ 'en': dict(name='Jeep Safari (Morning)',
              lead='A morning in the Sinai desert by 4x4: sand tracks, rock valleys and a Bedouin tea stop, back before the afternoon.',
              highlights=['4x4 with a local driver','Desert valleys and viewpoints','Bedouin tea stop','Back by midday'],
              includes=['4x4 and driver','Hotel pickup and drop-off','Bedouin tea','Water'],
              category='Desert safari',
              note='Send the date and how many people. We confirm the price and the pickup time on WhatsApp.'),
           'ar': dict(name='سفاري بالجيب (صباحًا)',
              lead='صباح في صحراء سيناء بالجيب: طرق رملية ووديان صخرية واستراحة شاي بدوي، والرجوع قبل الضهر.',
              highlights=['جيب 4x4 مع سواق محلي','وديان صخرية وأماكن تصوير','استراحة شاي بدوي','الرجوع قبل الضهر'],
              includes=['جيب وسواق','الاستقبال من الفندق والرجوع','شاي بدوي','مياه'],
              category='سفاري صحراء',
              note='ابعتوا التاريخ وعدد الأشخاص، وإحنا بنأكد السعر وميعاد الاستقبال على واتساب.'),
           'ru': dict(name='Джип-сафари (утро)',
              lead='Утро в пустыне Синай на внедорожнике: песчаные тропы, скальные вади и чай у бедуинов, назад до обеда.',
              highlights=['Внедорожник с местным водителем','Пустынные вади и смотровые точки','Чай у бедуинов','Возвращение к полудню'],
              includes=['Внедорожник и водитель','Трансфер из отеля и обратно','Бедуинский чай','Вода'],
              category='Сафари в пустыне',
              note='Напишите дату и число гостей. Стоимость и время трансфера подтвердим в WhatsApp.'),
           'it': dict(name='Safari in jeep (mattina)',
              lead='Una mattina nel deserto del Sinai in 4x4: piste di sabbia, valli rocciose e una sosta per il tè beduino, di ritorno prima di pranzo.',
              highlights=['4x4 con autista locale','Valli e punti panoramici del deserto','Sosta per il tè beduino','Ritorno per mezzogiorno'],
              includes=['4x4 e autista','Pickup e rientro in hotel','Tè beduino','Acqua'],
              category='Safari nel deserto',
              note='Inviate la data e quante persone. Confermiamo prezzo e orario di pickup su WhatsApp.'),
           'bg': dict(name='Джип сафари (сутрин)',
              lead='Сутрин в пустинята Синай с джип: пясъчни пътеки, скални долини и спирка за бедуински чай, връщане преди обед.',
              highlights=['Джип 4x4 с местен шофьор','Пустинни долини и гледки','Спирка за бедуински чай','Връщане по обед'],
              includes=['Джип и шофьор','Трансфер от хотела и обратно','Бедуински чай','Вода'],
              category='Сафари в пустинята',
              note='Изпратете дата и брой хора. Цената и часът на трансфера се потвърждават в WhatsApp.'),
      }, fact3='pickup'),

 dict(slug='sunrise-quad-bike-safari',
      img=dict(src='https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c5/Desert_Bikes.jpg/960px-Desert_Bikes.jpg',
               credit='Photo: Wikimedia Commons, CC BY-SA · Sharm Secrets'),
      c={ 'en': dict(name='Sunrise Quad Bike Safari',
              lead='Ride a quad into the desert before sunrise, watch the sun come up over the mountains and ride back for breakfast.',
              highlights=['Quad ride in the dark before dawn','Sunrise over the Sinai mountains','Guide with the group the whole way','Hotel pickup and drop-off'],
              includes=['Quad bike','Helmet and guide','Hotel pickup and drop-off','Water'],
              category='Desert safari',
              note='Send the date and how many people. We confirm the price and the pickup time on WhatsApp.'),
           'ar': dict(name='سفاري كواد وقت الشروق',
              lead='اركبوا الكواد في الصحرا قبل الشروق، شوفوا الشمس وهي بتطلع على الجبال، وارجعوا للإفطار.',
              highlights=['مشوار كواد في الضلمة قبل الشروق','الشروق على جبال سيناء','مرشد مع المجموعة طول الطريق','الاستقبال من الفندق والرجوع'],
              includes=['كواد','خوذة ومرشد','الاستقبال من الفندق والرجوع','مياه'],
              category='سفاري صحراء',
              note='ابعتوا التاريخ وعدد الأشخاص، وإحنا بنأكد السعر وميعاد الاستقبال على واتساب.'),
           'ru': dict(name='Сафари на квадроциклах на рассвете',
              lead='Поездка на квадроциклах в пустыню до рассвета: солнце встаёт над горами, а потом возвращение к завтраку.',
              highlights=['Квадроциклы в темноте перед рассветом','Рассвет над горами Синая','Гид с группой всю дорогу','Трансфер из отеля и обратно'],
              includes=['Квадроцикл','Шлем и гид','Трансфер из отеля и обратно','Вода'],
              category='Сафари в пустыне',
              note='Напишите дату и число гостей. Стоимость и время трансфера подтвердим в WhatsApp.'),
           'it': dict(name="Safari in quad all'alba",
              lead="Un giro in quad nel deserto prima dell'alba: il sole sorge sulle montagne e si torna per colazione.",
              highlights=["Quad nel buio prima dell'alba",'Alba sulle montagne del Sinai','Guida con il gruppo per tutto il percorso','Pickup e rientro in hotel'],
              includes=['Quad','Casco e guida','Pickup e rientro in hotel','Acqua'],
              category='Safari nel deserto',
              note='Inviate la data e quante persone. Confermiamo prezzo e orario di pickup su WhatsApp.'),
           'bg': dict(name='Сафари с АТВ на изгрев',
              lead='Разходка с АТВ в пустинята преди изгрев: слънцето изгрява над планините и се връщате за закуска.',
              highlights=['АТВ в тъмното преди изгрев','Изгрев над планините на Синай','Гид с групата по целия път','Трансфер от хотела и обратно'],
              includes=['АТВ','Каска и гид','Трансфер от хотела и обратно','Вода'],
              category='Сафари в пустинята',
              note='Изпратете дата и брой хора. Цената и часът на трансфера се потвърждават в WhatsApp.'),
      }, fact3='pickup'),

 dict(slug='st-catherine-monastery-dahab',
      img=dict(src='https://thumb.wikimedia.org/wikipedia/commons/thumb/6/6b/Katharinenkloster_Sinai_BW_2.jpg/960px-Katharinenkloster_Sinai_BW_2.jpg',
               credit='Photo: Berthold Werner, Wikimedia Commons, CC BY-SA 3.0 · Sharm Secrets'),
      c={ 'en': dict(name="St Catherine's Monastery & Dahab Day Trip",
              lead='A full day to the monastery at the foot of Mount Sinai, then the afternoon in Dahab on the Red Sea.',
              highlights=["St Catherine's Monastery, one of the oldest working monasteries in the world",'The Sinai mountains on the drive','Afternoon in Dahab','Back to Sharm in the evening'],
              includes=['Hotel pickup and drop-off','Visit to the monastery','Time in Dahab','Guide with the group'],
              category='Day trip',
              note='Send the date and how many adults and children. We confirm the price and the pickup time on WhatsApp.'),
           'ar': dict(name='دير سانت كاترين ودهب في يوم واحد',
              lead='يوم كامل للدير اللي عند سفح جبل موسى، وبعدها بعد الظهر في دهب على البحر الأحمر.',
              highlights=['دير سانت كاترين، من أقدم الأديرة اللي لسه شغالة في العالم','جبال سيناء في الطريق','بعد الظهر في دهب','الرجوع لشرم في المسا'],
              includes=['الاستقبال من الفندق والرجوع','زيارة الدير','وقت في دهب','مرشد مع المجموعة'],
              category='رحلة يوم واحد',
              note='ابعتوا التاريخ وعدد الكبار والأطفال، وإحنا بنأكد السعر وميعاد الاستقبال على واتساب.'),
           'ru': dict(name='Монастырь Святой Екатерины и Дахаб за один день',
              lead='Полный день к монастырю у подножия горы Синай, а затем вторая половина дня в Дахабе на Красном море.',
              highlights=['Монастырь Святой Екатерины, один из древнейших действующих монастырей мира','Горы Синая по дороге','Вторая половина дня в Дахабе','Возвращение в Шарм вечером'],
              includes=['Трансфер из отеля и обратно','Посещение монастыря','Время в Дахабе','Гид с группой'],
              category='Однодневная экскурсия',
              note='Напишите дату и число взрослых и детей. Стоимость и время трансфера подтвердим в WhatsApp.'),
           'it': dict(name='Monastero di Santa Caterina e Dahab in giornata',
              lead='Una giornata al monastero ai piedi del monte Sinai, poi il pomeriggio a Dahab sul Mar Rosso.',
              highlights=['Il monastero di Santa Caterina, uno dei più antichi ancora attivi al mondo','Le montagne del Sinai lungo il percorso','Pomeriggio a Dahab','Ritorno a Sharm la sera'],
              includes=['Pickup e rientro in hotel','Visita al monastero','Tempo a Dahab','Guida con il gruppo'],
              category='Day trip',
              note='Inviate la data e quanti adulti e bambini. Confermiamo prezzo e orario di pickup su WhatsApp.'),
           'bg': dict(name='Манастир Света Екатерина и Дахаб за един ден',
              lead='Цял ден до манастира в подножието на планината Синай, после следобеда в Дахаб на Червено море.',
              highlights=['Манастирът Света Екатерина, един от най-старите действащи в света','Планините на Синай по пътя','Следобед в Дахаб','Връщане в Шарм вечерта'],
              includes=['Трансфер от хотела и обратно','Посещение на манастира','Време в Дахаб','Гид с групата'],
              category='Еднодневна екскурзия',
              note='Изпратете дата и брой възрастни и деца. Цената и часът на трансфера се потвърждават в WhatsApp.'),
      }, fact3='pickup'),
]

def esc(t):
    return (t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
             .replace('"','&quot;'))

def request_script(lang, name):
    d = L[lang]
    msg = d['msg'](name)
    return """<script>
(function(){
  var NAME=%(name)s;
  var a=0, c=0;
  var PF=null; try{ PF=JSON.parse(sessionStorage.getItem('ss_party')||'null'); }catch(e){}
  if(PF){ a=Math.max(0,Math.min(15,PF.adults|0)); c=Math.max(0,Math.min(10,PF.children|0));
    if(PF.date){ var _d=document.getElementById('ss-date'); if(_d) _d.value=PF.date; } }
  var fa=document.getElementById('ss-adults'), fc=document.getElementById('ss-children'),
      go=document.getElementById('ss-go');
  if(!fa||!go) return;
  function paint(){
    fa.textContent=a; fc.textContent=c;
    var on=a>0;
    go.classList.toggle('is-off', !on);
    go.setAttribute('aria-disabled', on ? 'false' : 'true');
    if(on){
      var name=(document.getElementById('ss-name').value||'').trim();
      var date=document.getElementById('ss-date').value;
      try{ sessionStorage.setItem('ss_party', JSON.stringify({date:date, adults:a, children:c})); }catch(e){}
      var msg=%(msg)s
        .replace('{n}', name || '-').replace('{d}', date || '-')
        .replace('{a}', a).replace('{c}', c);
      go.href='https://wa.me/201033886277?text='+encodeURIComponent(msg);
    } else { go.removeAttribute('href'); }
  }
  Array.prototype.forEach.call(document.querySelectorAll('.step-c button'), function(b){
    b.addEventListener('click', function(){
      var k=b.getAttribute('data-k'), d=parseInt(b.getAttribute('data-d'),10);
      if(k==='adults') a=Math.max(0,a+d); else c=Math.max(0,c+d);
      paint();
    });
  });
  ['ss-name','ss-date'].forEach(function(id){ var el=document.getElementById(id); if(el) el.addEventListener('input', paint); });
  paint();
})();
</script>""" % dict(name=json.dumps(name, ensure_ascii=False), msg=json.dumps(msg, ensure_ascii=False))

def booking_section(lang, name):
    d = L[lang]
    return """<section class="booking">
<div class="prices"><span><b>%(onreq)s</b></span></div>
<form id="ss-form" onsubmit="return false">
<label class="fld">%(name_lbl)s<input id="ss-name" type="text" autocomplete="name" placeholder="%(name_ph)s"></label>
<label class="fld">%(date_lbl)s<input id="ss-date" type="date"></label>
<div class="step"><span>%(ad_lbl)s</span><div class="step-c"><button type="button" data-k="adults" data-d="-1" aria-label="%(ad_less)s">&minus;</button><output id="ss-adults">0</output><button type="button" data-k="adults" data-d="1" aria-label="%(ad_more)s">+</button></div></div>
<div class="step"><span>%(ch_lbl)s</span><div class="step-c"><button type="button" data-k="children" data-d="-1" aria-label="%(ch_less)s">&minus;</button><output id="ss-children">0</output><button type="button" data-k="children" data-d="1" aria-label="%(ch_more)s">+</button></div></div>
<a id="ss-go" class="cta is-off" href="#" aria-disabled="true">%(reserve)s</a>
</form>
</section>""" % dict(
        onreq=d['on_request'], name_lbl=FORMS[lang]['name_lbl'], name_ph=FORMS[lang]['name_ph'],
        date_lbl=FORMS[lang]['date_lbl'], ad_lbl=FORMS[lang]['ad_lbl'], ad_less=FORMS[lang]['ad_less'], ad_more=FORMS[lang]['ad_more'],
        ch_lbl=FORMS[lang]['ch_lbl'], ch_less=FORMS[lang]['ch_less'], ch_more=FORMS[lang]['ch_more'],
        reserve=d['reserve'])

FORMS = {
 'en': dict(name_lbl='Guest full name', name_ph='Full name', date_lbl='Tour date',
            ad_lbl='Adults (13+)', ad_less='Fewer adults', ad_more='More adults',
            ch_lbl='Children (3-12)', ch_less='Fewer children', ch_more='More children'),
 'ar': dict(name_lbl='الاسم الكامل للضيف', name_ph='الاسم بالكامل', date_lbl='تاريخ الرحلة',
            ad_lbl='كبار (13+)', ad_less='أقل كبار', ad_more='أكثر كبار',
            ch_lbl='أطفال (3-12)', ch_less='أقل أطفال', ch_more='أكثر أطفال'),
 'ru': dict(name_lbl='Полное имя гостя', name_ph='Полное имя', date_lbl='Дата экскурсии',
            ad_lbl='Взрослые (13+)', ad_less='Меньше взрослых', ad_more='Больше взрослых',
            ch_lbl='Дети (3-12)', ch_less='Меньше детей', ch_more='Больше детей'),
 'it': dict(name_lbl="Nome e cognome dell'ospite", name_ph='Nome e cognome', date_lbl="Data dell'escursione",
            ad_lbl='Adulti (13+)', ad_less='Meno adulti', ad_more='Più adulti',
            ch_lbl='Bambini (3-12)', ch_less='Meno bambini', ch_more='Più bambini'),
 'bg': dict(name_lbl='Три имена на госта', name_ph='Три имена', date_lbl='Дата на екскурзията',
            ad_lbl='Възрастни (13+)', ad_less='По-малко възрастни', ad_more='Повече възрастни',
            ch_lbl='Деца (3-12)', ch_less='По-малко деца', ch_more='Повече деца'),
}

def build_main(lang, svc, skel_text):
    d = L[lang]; c = svc['c'][lang]
    name = c['name']
    # other trips block, copied from this language's skeleton
    i = skel_text.find('<p class="langs">')
    before = skel_text[:i]
    j = before.rfind('<section>')
    other = before[j:i].strip()
    langs = skel_text[i:skel_text.find('</p>', i)+4]

    facts = ['<li>%s: <b>%s</b></li>' % (d['price_label'], d['on_request_short']),
             '<li>%s: <b>%s</b></li>' % (d['category_label'], esc(c['category']))]
    if svc['fact3'] == 'meet':
        facts.append('<li>%s: <b>%s</b></li>' % (d['meet_label'], esc(d['meet_value'])))
    elif svc['fact3'] == 'time':
        facts.append('<li>%s: <b>%s</b></li>' % (d['time_label'], esc(c.get('time_value', ''))))
    elif svc['fact3'] == 'start':
        facts.append('<li>%s: <b>%s</b></li>' % (d['start_label'], esc(c.get('start_value', ''))))
    else:
        facts.append('<li>%s: <b>%s</b></li>' % (d['pickup_label'], esc(d['pickup_value'])))

    parts = []
    parts.append('<main class="wrap">')
    parts.append('<p class="crumbs"><a href="%s">%s</a> › <a href="%s">%s</a> › %s</p>'
                 % (CRUMB[lang]['home_href'], CRUMB[lang]['home'], CRUMB[lang]['tours_href'], CRUMB[lang]['tours'], esc(name)))
    parts.append('<h1>%s</h1>' % esc(name))
    parts.append('<p class="lead">%s</p>' % esc(c['lead']))
    parts.append('<ul class="facts">%s</ul>' % ''.join(facts))
    if svc['img']:
        cr = svc['img']['credit']
        if cr.startswith('Photo: '):
            cr = d['credit_prefix'] + cr[len('Photo: '):]
        parts.append('<figure><img src="%s" alt="%s" width="960" height="640" loading="eager" decoding="async" fetchpriority="high">\n<figcaption>%s</figcaption></figure>'
                     % (svc['img']['src'], esc(name), esc(cr)))
    parts.append(booking_section(lang, name))
    parts.append('<p class="note">%s</p>' % esc(c['note']))
    parts.append(request_script(lang, name))
    parts.append('<section><h2>%s</h2><ul class="checks">%s</ul></section>'
                 % (d['highlights'], ''.join('<li>%s</li>' % esc(x) for x in c['highlights'])))
    parts.append('<section><h2>%s</h2><ul class="checks">%s</ul></section>'
                 % (d['includes'], ''.join('<li>%s</li>' % esc(x) for x in c['includes'])))
    parts.append(other)
    parts.append(langs)
    parts.append('</main>')
    return '\n'.join(parts)

CRUMB = {
 'en': dict(home='Home', home_href='/', tours='All trips', tours_href='/tours/'),
 'ar': dict(home='الرئيسية', home_href='/ar/', tours='كل الرحلات', tours_href='/ar/tours/'),
 'ru': dict(home='Главная', home_href='/ru/', tours='Все экскурсии', tours_href='/ru/tours/'),
 'it': dict(home='Home', home_href='/it/', tours='Tutti i tour', tours_href='/it/tours/'),
 'bg': dict(home='Начало', home_href='/bg/', tours='Всички екскурзии', tours_href='/bg/tours/'),
}

def build_page(lang, svc):
    skel = open(os.path.join(ROOT, SKEL[lang]), encoding='utf-8').read()
    slug = svc['slug']
    # 1. point every reference in the skeleton at the new slug
    s = skel.replace('jeep-colored-canyon-blue-hole-dahab', slug)
    c = svc['c'][lang]
    name = c['name']
    title = name + L[lang]['title_suffix']
    desc = c['lead']

    # 2. head metadata
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % esc(title), s, count=1)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1)+esc(desc)+m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1)+esc(title)+m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1)+esc(desc)+m.group(2), s, count=1)
    if svc['img']:
        img = svc['img']['src']
        if img.startswith('/'):
            img = 'https://sharmsecrets.net' + img
        s = re.sub(r'(<meta property="og:image" content=")[^"]*(")', lambda m: m.group(1)+img+m.group(2), s, count=1)

    # 3. JSON-LD: rewrite the trip block and the breadcrumb; drop any price
    page_url = 'https://sharmsecrets.net/%s/tours/%s.html' % ('' if lang == 'en' else lang, slug)
    def fix_ld(m):
        try:
            data = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        t = data.get('@type')
        if t == 'TouristTrip':
            data['name'] = name
            data['description'] = desc
            data['url'] = page_url
            if svc['img']:
                img = svc['img']['src']
                data['image'] = img if img.startswith('http') else 'https://sharmsecrets.net' + img
            data['inLanguage'] = LANGNAME[lang]
            data.pop('offers', None)
        elif t == 'BreadcrumbList':
            els = data.get('itemListElement') or []
            if len(els) >= 3:
                els[-1]['name'] = name
                els[-1]['item'] = page_url
        return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False)
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, s, flags=re.S)

    # 4. body content
    i = s.find('<main'); j = s.find('</main>') + len('</main>')
    new_main = build_main(lang, svc, s)
    s = s[:i] + new_main + s[j:]
    return s

if __name__ == '__main__':
    written = []
    for svc in SERVICES:
        for lang in SKEL:
            html = build_page(lang, svc)
            out = os.path.join(ROOT, OUTDIR[lang], svc['slug'] + '.html')
            with open(out, 'w', encoding='utf-8') as f:
                f.write(html)
            written.append(out)
    print('wrote', len(written), 'pages')
    for w in written:
        print(' ', w, os.path.getsize(w))
