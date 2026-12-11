#!/usr/bin/env python3
"""Static site build for avtograd.lviv.ua.

    python3 build.py          -> renders src/templates into dist/

All content below is taken from the current avtograd.lviv.ua site.
"""
import json
import os
import re
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).parent
SRC = ROOT / 'src'
DIST = ROOT / 'dist'
SITE_URL = 'https://avtograd.lviv.ua'

CONTACTS = {
    'phone1': '(096) 271-90-74', 'phone1_href': '+380962719074',
    'phone2': '(032) 271-90-74', 'phone2_href': '+380322719074',
    'hours': 'пн–пт 9:00–18:00',
    'email': 'avtograd.lviv@gmail.com',
    'viber': 'viber://chat?number=%2B380962719074',
    'facebook': 'https://www.facebook.com/avtograd.lviv/',
    'instagram': 'https://www.instagram.com/avtograd.lviv.ua/',
    'tiktok': 'https://www.tiktok.com/@avtograd.lviv.ua',
    'map_embed': 'https://www.google.com/maps/d/u/0/embed?mid=1jW68MgVXxIcltdtGFhBZEbKdbMTpp7s&ehbc=2E312F',
}

COURSES = [
    {'cat': 'A', 'name': 'Категорія A', 'kind': 'Мотоцикл', 'img': 'cat-a.webp', 'price': '6 000',
     'icon': 'i-moto',
     'rows': [('i-wheel', 'Практика — від 20 год.', 'Практичні заняття з інструктором'),
              ('i-calendar', 'До 3,5 місяців', 'Тривалість навчання'),
              ('i-clock', '600 грн / год.', 'Вартість години водіння')]},
    {'cat': 'B', 'name': 'Категорія B', 'kind': 'Легковий автомобіль', 'img': 'cat-b.webp', 'price': '8 000',
     'icon': 'i-car',
     'rows': [('i-wheel', 'Практика — 40 год.', 'Практичні заняття з інструктором'),
              ('i-calendar', 'Близько 4 місяців', 'Тривалість — залежить від вас'),
              ('i-clock', '800 грн / год.', 'Година водіння · у неробочий час — 900 грн')]},
    {'cat': 'C', 'name': 'Категорія C', 'kind': 'Вантажний автомобіль', 'img': 'cat-c.webp', 'price': '9 000',
     'icon': 'i-truck',
     'rows': [('i-wheel', 'Практика — 60 год.', 'Практичні заняття з інструктором'),
              ('i-calendar', 'Від 5 місяців', 'Тривалість навчання'),
              ('i-clock', '1 000 грн / год.', 'Вартість години водіння')]},
]

# slug, name, cars (text), transmission tags, areas, drive_exp, instr_exp, extra tags, car photos count, female
INSTRUCTORS = [
    dict(slug='sinyak', name='Сергій Анатолійович', car='Hyundai Accent, 2011 р.в.', gear=['manual'],
         area='Район вул. Пасічна', drive='26 років', teach='17 років', cars=1),
    dict(slug='dyplin', name='Сергій Володимирович', car='Toyota Corolla, 2016 р.в.', gear=['manual'],
         area='Район вул. Пасічна, ТЦ «Спартак»', drive='26 років', teach='16 років', cars=1),
    dict(slug='pashyn', name='Олексій Вікторович', car='Suzuki Swift, 2011 р.в. · мотоцикли Yamaha YBR 125 (2011 і 2021 р.в.)',
         gear=['manual', 'moto'], area='Район вул. Пасічна', drive='31 рік', teach='29 років',
         teach_note='авто; 30 років — мото', cars=2, car2_label='Мото'),
    dict(slug='kramar', name='Орест Володимирович', car='Renault Megane 4, 2017 р.в.', gear=['manual'],
         area='Район вул. Пасічна, пр. Чорновола · можливі заняття в суботу', drive='33 роки', teach='8 років', cars=1, weekend=True),
    dict(slug='yasniy', name='Олег Петрович', car='Kia Rio, 2012 р.в.', gear=['manual'],
         area='Район вул. Пасічна, ТЦ «Спартак»', drive='20 років', teach='4 роки', cars=1),
    dict(slug='ivanochko', name='Зеновій Володимирович', car='Skoda Octavia, 2022 р.в.', gear=['manual'],
         area='Район вул. Пасічна', drive='27 років', teach='23 роки', cars=1),
    dict(slug='serebryakov', name='Віталій В’ячеславович', car='Nissan Leaf, 2015 р.в.', gear=['auto'], ev=True,
         area='Район вул. Пасічна · можливі заняття у вихідні', drive='48 років', teach='8 років', cars=1, weekend=True),
    dict(slug='sychov', name='Ігор Володимирович', car='Mazda 5, 2008 р.в.', gear=['auto'],
         area='Район вул. Пасічна та Галицького перехрестя', drive='21 рік', teach='8 років', cars=1),
    dict(slug='sukharev', name='Геннадій Констянтинович', car='Renault Sandero, 2018 р.в.', gear=['manual'],
         area='Район вул. Пасічна', drive='26 років', teach='17 років', cars=1),
    dict(slug='tymchyshyn', name='Лілія Романівна', car='Kia EV6, 2021 р.в.', gear=['auto'], ev=True, female=True,
         area='Район вул. Пасічна і ринку «Добробут»', drive='9 років', teach='5 років', cars=1),
    dict(slug='kozachenko', name='Наталія Володимирівна', car='Skoda Fabia, 2008 р.в.', gear=['manual'], female=True,
         area='Район вул. Пасічна, Аквапарку, ТЦ «Вікторія Гарденс», перехрестя Стрийська — Наукова',
         drive='28 років', teach='17 років', cars=1),
    dict(slug='kravchuk', name='Володимир Степанович', car='Hyundai Elantra, 2008 р.в.', gear=['manual'],
         area='Район Аквапарку · можливі заняття у вихідні', drive='33 роки', teach='18 років', cars=1, weekend=True),
    dict(slug='griner', name='Олександр Іванович', car='Chevrolet Aveo, 2008 р.в.', gear=['manual'],
         area='Район вул. Пасічна та центр · можливі заняття у вихідні', drive='26 років', teach='16 років', cars=1, weekend=True),
    dict(slug='gonchar', name='Юрій Васильович', car='Hyundai Ioniq, 2021 р.в. (АКПП) і Dacia Logan, 2007 р.в. (МКПП)',
         gear=['auto', 'manual'], area='Район вул. Пасічна', drive='17 років', teach='14 років', cars=2, car_label='Ioniq', car2_label='Logan'),
    dict(slug='marenych', name='Олексій Володимирович', car='Skoda Octavia, 2017 р.в.', gear=['manual'],
         area='Район вул. Пасічна', drive='7 років', teach='4 роки', cars=1),
    dict(slug='bezega', name='Андрій Васильович', car='Toyota Scion, 2015 р.в.', gear=['manual'],
         area='Район вул. Пасічна', drive='11 років', teach='7 років', cars=1),
    dict(slug='illenzeer', name='Михайло Олександрович', car='Mercedes Sprinter 416 CDI, 2011 р.в.', gear=['manual'],
         area='Район вул. Пасічна', drive='28 років', teach='3 роки', cars=1),
    dict(slug='yuriy-v', name='Юрій Володимирович', car='Fiat Grande Punto', gear=['manual'],
         area='Район Мотозаводу, Левандівка, ТЦ «Скриня» · можливі заняття у вихідні', drive='14 років', teach='10 років',
         cars=1, weekend=True, illustration=True),
]

for i in INSTRUCTORS:
    tags = list(i['gear'])
    if i.get('weekend'): tags.append('weekend')
    if i.get('female'): tags.append('female')
    if i.get('ev'): tags.append('ev')
    i['tags'] = ' '.join(tags)
    i['search'] = ' '.join([i['name'], i['car'], i['area']]).lower()

FILTERS = [
    ('all', 'Усі', len(INSTRUCTORS)),
    ('manual', 'Механіка (МКПП)', sum('manual' in i['gear'] for i in INSTRUCTORS)),
    ('auto', 'Автомат (АКПП)', sum('auto' in i['gear'] for i in INSTRUCTORS)),
    ('weekend', 'Заняття у вихідні', sum(bool(i.get('weekend')) for i in INSTRUCTORS)),
    ('female', 'Інструктори-жінки', sum(bool(i.get('female')) for i in INSTRUCTORS)),
    ('moto', 'Мотоцикл (кат. A)', sum('moto' in i['gear'] for i in INSTRUCTORS)),
]

FAQ = [
    ('Як записатися на курси водіння?',
     ['Онлайн — залиште заявку на сайті або напишіть нам у Viber, Telegram чи Instagram. Або приходьте в офіс на Пасічній, 49А чи Сахарова, 19 у Львові.',
      'Ми допоможемо обрати зручну групу та оформити документи для початку навчання.'], True),
    ('Скільки часу триває навчання?',
     ['Теоретичний курс триває 1,5 місяця. Після іспиту з теорії в сервісному центрі ви проходите 40 годин практики на навчальному автомобілі з інструктором — це не менше 2 місяців.',
      'Загалом навчання на категорію B займає близько 4 місяців і залежить від вашого темпу.'], False),
    ('Чи можна навчатися онлайн?',
     ['Так, теоретичний курс можна пройти повністю онлайн через відеоуроки — у зручний для вас час. Практичне водіння обов’язкове і проходить офлайн з інструктором.'], False),
    ('Як оплатити навчання?',
     ['Можна оплатити всю суму одразу або частинами — поетапно протягом навчання. Усі розрахунки безготівкові, на офіційний рахунок автошколи.',
      'Навчання починається одразу після сплати першого внеску — 2 000 грн.'], False),
    ('Які документи потрібні для запису?',
     ['Паспорт, ідентифікаційний код, 2 фотографії 3,5 × 4,5 см, медична довідка (форма Ф-083) і перший внесок 2 000 грн.',
      'Документи можна принести на Пасічну, 49А або надіслати фото у Viber на номер (096) 271-90-74.'], False),
    ('Чи можна обрати інструктора та автомобіль?',
     ['Так, вибір інструктора та авто — вільний. Є автомобілі з механічною та автоматичною коробкою передач, електромобілі, а також інструктори-жінки.'], False),
    ('Маю права, але давно не їздив(-ла). Чи можна просто попрактикуватися?',
     ['Так, для цього є курс «Відновлення навичок водіння» — приватні заняття з інструктором: категорія B — 950 грн/год., A — 750 грн/год., C — 1 200 грн/год.'], False),
]

PAGES = [
    ('index.html', 'index.html', ''),
    ('vibrati-instruktora-ta-avto.html', 'vibrati-instruktora-ta-avto/index.html', '../'),
    ('navchalna-baza.html', 'navchalna-baza/index.html', '../'),
    ('404.html', '404.html', os.environ.get('BASE_PATH', '/')),
]


def minify_css(text):
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s*([{};,>])\s*', r'\1', text)
    text = text.replace(';}', '}')
    return text.strip()


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / 'assets').mkdir(parents=True)
    for sub in ('css', 'js', 'fonts', 'img'):
        shutil.copytree(SRC / 'assets' / sub, DIST / 'assets' / sub)
    css = DIST / 'assets' / 'css' / 'main.css'
    css.write_text(minify_css(css.read_text(encoding='utf-8')), encoding='utf-8')
    for f in (SRC / 'static').iterdir():
        shutil.copy(f, DIST / f.name)

    env = Environment(loader=FileSystemLoader(SRC / 'templates'), autoescape=select_autoescape(['html']),
                      trim_blocks=True, lstrip_blocks=True)
    ctx = dict(c=CONTACTS, courses=COURSES, instructors=INSTRUCTORS, filters=FILTERS, faq=FAQ,
               site=SITE_URL, n_instructors=len(INSTRUCTORS), json=json,
               faq_schema=[{'@type': 'Question', 'name': q,
                            'acceptedAnswer': {'@type': 'Answer', 'text': ' '.join(a)}} for q, a, _ in FAQ])
    for tpl, out, root in PAGES:
        html = env.get_template(tpl).render(root=root, **ctx)
        target = DIST / out
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding='utf-8')
        print('built', out, f'{len(html)/1024:.1f} KB')


if __name__ == '__main__':
    build()
