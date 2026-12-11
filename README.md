# Автошкола «Автоград» — новий сайт

Редизайн сайту [avtograd.lviv.ua](https://avtograd.lviv.ua/). Статичний сайт на HTML, CSS і JavaScript без залежностей. Збирається з шаблонів Jinja2.

## Структура

```
build.py                  збірка: дані (ціни, інструктори, FAQ, контакти) + рендер шаблонів у dist/
scripts/optimize_images.py  конвертація оригінальних фото у WebP адаптивних розмірів
src/templates/            шаблони сторінок (base, головна, інструктори, навчальна база, 404)
src/assets/css/main.css   дизайн-система та стилі
src/assets/js/main.js     інтерактив: форми, маска телефону, модалка, фільтри, лайтбокс, меню
src/assets/img|fonts      оптимізовані зображення і шрифти (Unbounded, Onest)
src/static/               robots.txt, sitemap.xml
dist/                     готовий сайт для завантаження на хостинг
```

## Збірка

```bash
pip install jinja2
```

```bash
python3 build.py
```

Контент (ціни, інструктори, FAQ, телефони) редагується в `build.py`, тексти секцій — у `src/templates/`.

## Розгортання

Вміст `dist/` завантажується в корінь сайту. Адреси сторінок не змінились (`/vibrati-instruktora-ta-avto/`, `/navchalna-baza/`), тому SEO-позиції збережуться.

### Заявки

Усі форми надсилають `POST` на наявний обробник `send_feedback.php` (`application/x-www-form-urlencoded`), так само як старий сайт:

| поле | приклад |
|---|---|
| `name` | Олена |
| `phone` | +380671234567 |
| `course` | Категорія B / Категорія A / Категорія C / Відновлення навичок водіння |
| `instructor` | ім’я обраного інструктора (якщо запис зі сторінки інструкторів) |
| `page`, `form` | сторінка й форма, з якої надіслано заявку |

Старий обробник читає лише `name` і `phone`. Щоб менеджер бачив категорію та інструктора, додайте в `send_feedback.php` поля `course` та `instructor`.

Обробник має повертати HTTP 200. Інакше користувач побачить повідомлення з телефоном і Viber.

### Аналітика

Google Tag Manager `GTM-5L9NZFZS` збережено. Сайт додає в `dataLayer` події `lead_form_open` та `lead_form_submit` (з полями `form_location`, `course`, `instructor`). На них можна налаштувати цілі в GA4 або Meta.

### Рекомендовано на сервері

Увімкніть gzip/brotli і довгий кеш для `/assets/` (шрифти, зображення, CSS, JS).
