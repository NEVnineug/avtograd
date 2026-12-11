"""Convert original avtograd.lviv.ua images into optimized responsive WebP files.

Usage: python3 scripts/optimize_images.py <raw_dir>
Writes into src/assets/img/.
"""
import sys, os
from PIL import Image, ImageOps

RAW = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), '..', 'src', 'assets', 'img')
os.makedirs(OUT, exist_ok=True)

def save(src, name, widths, q=78, crop=None):
    im = Image.open(os.path.join(RAW, src))
    im = ImageOps.exif_transpose(im).convert('RGB')
    if crop:
        im = im.crop(crop)
    for w in widths:
        if w > im.width:
            w = im.width
        h = round(im.height * w / im.width)
        im.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, f'{name}-{w}.webp'), 'WEBP', quality=q, method=6)
    print(name, im.size)

# Instructors: (slug, portrait file, [car files])
INSTR = [
    ('sinyak', 'p_Синяк.webp', ['c_Синяк_машина.webp']),
    ('dyplin', 'n8.jpg', ['dyplin-car.jpg']),
    ('pashyn', 'p_Пашин.webp', ['c_Пашин_машина.webp', 'c_Мото.webp']),
    ('kramar', 'p_Крамар.webp', ['c_Крамар_машина.webp']),
    ('yasniy', 'p_Ясній.webp', ['c_Ясній_машина.webp']),
    ('ivanochko', 'p_Іваночко.webp', ['c_Іваночко_машина.webp']),
    ('serebryakov', 'p_Серебряков.webp', ['c_Серебряков_машина.webp']),
    ('sychov', 'p_Сичов.webp', ['c_Сичов_машина.webp']),
    ('sukharev', 'p_Сухарєв.webp', ['c_Сухарєв_машина.webp']),
    ('tymchyshyn', 'p_Тимчишин1.webp', ['c_Тимчишин_машина.webp']),
    ('kozachenko', 'p_Козаченко.webp', ['c_Козаченко_машина.webp']),
    ('kravchuk', 'p_Кравчук.webp', ['c_Кравчук_машина.webp']),
    ('griner', 'p_Грінер.webp', ['c_Грінер_машина.webp']),
    ('gonchar', 'p_Гончар.webp', ['c_Гончар_електромашина.webp', 'c_Гончар_машина.webp']),
    ('marenych', 'p_Маренич.webp', ['c_Маренич_машина.webp']),
    ('bezega', 'p_Безега1.webp', ['c_Безега_машина.webp']),
    ('illenzeer', 'p_Іллєнзеєр.webp', ['c_Іллєнзеєр_машина.webp']),
    ('yuriy-v', 'yuriy-v.png', ['fiat.jpg']),
]

def portrait(src, slug):
    im = ImageOps.exif_transpose(Image.open(os.path.join(RAW, src))).convert('RGB')
    # normalise to 2:3 portrait, centred crop
    tw, th = 2, 3
    if im.width / im.height > tw / th:
        nw = round(im.height * tw / th); x = (im.width - nw) // 2
        im = im.crop((x, 0, x + nw, im.height))
    else:
        nh = round(im.width * th / tw); y = max(0, (im.height - nh) // 4)
        im = im.crop((0, y, im.width, y + nh))
    for w in (360, 640):
        im.resize((w, round(w * 1.5)), Image.LANCZOS).save(os.path.join(OUT, f'instr-{slug}-{w}.webp'), 'WEBP', quality=76, method=6)

def car(src, name):
    im = ImageOps.exif_transpose(Image.open(os.path.join(RAW, src))).convert('RGB')
    tw, th = 3, 2
    if im.width / im.height > tw / th:
        nw = round(im.height * tw / th); x = (im.width - nw) // 2
        im = im.crop((x, 0, x + nw, im.height))
    else:
        nh = round(im.width * th / tw); y = (im.height - nh) // 2
        im = im.crop((0, y, im.width, y + nh))
    for w in (480, 960):
        im.resize((w, round(w * 2 / 3)), Image.LANCZOS).save(os.path.join(OUT, f'{name}-{w}.webp'), 'WEBP', quality=74, method=6)

for slug, p, cars in INSTR:
    portrait(p, slug)
    for i, c in enumerate(cars):
        car(c, f'car-{slug}' + ('' if i == 0 else f'-{i+1}'))

# Photos
save('team.webp', 'team', [800, 1200], q=80)
save('fleet.webp', 'fleet', [800, 1200], q=80)
save('n45.jpg', 'autodrome', [800, 1280], q=78)
save('c108.jpg', 'class-pdr', [640, 1280])
save('c109.jpg', 'class-pdr-2', [640, 1280])
save('i7709.jpg', 'class-computer', [640, 1280, 1800])
save('i7692.jpg', 'class-hall', [640, 1280, 1800])
save('i7706.jpg', 'class-auto', [640, 1280, 1800])
save('cert6.jpg', 'license', [420, 1000], q=72)
save('cert5.jpg', 'certificate', [420, 1000], q=72)
for c in ('a', 'b', 'c'):
    im = Image.open(os.path.join(RAW, f'cat_{c}.png')).convert('RGBA')
    im.save(os.path.join(OUT, f'cat-{c}.webp'), 'WEBP', quality=85, method=6)

# Logo: colour version for light backgrounds + inverted silhouette for dark ones
logo = Image.open(os.path.join(RAW, 'logo-2.png')).convert('RGBA')
bbox = logo.getbbox(); logo = logo.crop(bbox)
for w in (200, 400):
    l = logo.resize((w, round(logo.height * w / logo.width)), Image.LANCZOS)
    l.save(os.path.join(OUT, f'logo-{w}.webp'), 'WEBP', quality=90, method=6)
    l.save(os.path.join(OUT, f'logo-{w}.png'), optimize=True)
px = logo.load()
inv = logo.copy(); ip = inv.load()
for y in range(inv.height):
    for x in range(inv.width):
        r, g, b, a = px[x, y]
        if a and max(r, g, b) < 140 and abs(r - g) < 40:
            ip[x, y] = (255, 255, 255, a)
        elif a and r > 200 and g > 200 and b > 200:
            ip[x, y] = (r, g, b, 0)  # drop white fill of the car body on dark bg
w = 400
inv.resize((w, round(inv.height * w / inv.width)), Image.LANCZOS).save(os.path.join(OUT, 'logo-light-400.webp'), 'WEBP', quality=90, method=6)
print('logo', logo.size)
for f in ('fav32.png', 'fav180.png', 'fav192.png'):
    Image.open(os.path.join(RAW, f)).save(os.path.join(OUT, f.replace('fav', 'favicon-')), optimize=True)
