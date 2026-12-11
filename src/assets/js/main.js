/* Автоград — interactions. Vanilla JS, no dependencies. */
(function () {
  'use strict';
  var doc = document.documentElement;
  doc.classList.remove('no-js');
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var ENDPOINT = doc.getAttribute('data-endpoint') || 'send_feedback.php';
  window.dataLayer = window.dataLayer || [];

  /* ------------------------------------------------ toast */
  var toastEl;
  function toast(msg) {
    if (!toastEl) {
      toastEl = document.createElement('div');
      toastEl.className = 'toast';
      toastEl.setAttribute('role', 'status');
      toastEl.setAttribute('aria-live', 'polite');
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add('is-shown');
    clearTimeout(toastEl._t);
    toastEl._t = setTimeout(function () { toastEl.classList.remove('is-shown'); }, 2600);
  }

  /* ------------------------------------------------ header */
  var header = $('.header');
  var actionbar = $('.actionbar');
  var lastY = 0;
  function onScroll() {
    var y = window.scrollY;
    if (header) header.classList.toggle('is-scrolled', y > 8);
    if (actionbar) actionbar.classList.toggle('is-visible', y > 420);
    lastY = y;
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ------------------------------------------------ mobile menu */
  var burger = $('.burger');
  var drawer = $('#drawer');
  function setMenu(open) {
    if (!burger || !drawer) return;
    burger.setAttribute('aria-expanded', String(open));
    burger.setAttribute('aria-label', open ? 'Закрити меню' : 'Відкрити меню');
    drawer.classList.toggle('is-open', open);
    drawer.toggleAttribute('inert', !open);
    document.body.classList.toggle('menu-open', open);
    if (open) { var f = $('a,button', drawer); if (f) f.focus({ preventScroll: true }); }
  }
  if (burger && drawer) {
    drawer.setAttribute('inert', '');
    burger.addEventListener('click', function () { setMenu(burger.getAttribute('aria-expanded') !== 'true'); });
    drawer.addEventListener('click', function (e) { if (e.target.closest('a, [data-open-form]')) setMenu(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && drawer.classList.contains('is-open')) { setMenu(false); burger.focus(); } });
    window.matchMedia('(min-width: 1024px)').addEventListener('change', function (m) { if (m.matches) setMenu(false); });
  }

  /* ------------------------------------------------ scrollspy (home) */
  var spyLinks = $$('.nav__link[data-spy]');
  if (spyLinks.length && 'IntersectionObserver' in window) {
    var map = {};
    spyLinks.forEach(function (a) { var id = a.getAttribute('data-spy'); var s = document.getElementById(id); if (s) map[id] = a; });
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var a = map[en.target.id]; if (!a) return;
        if (en.isIntersecting) { spyLinks.forEach(function (l) { l.classList.remove('is-active'); }); a.classList.add('is-active'); }
        else a.classList.remove('is-active');
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(map).forEach(function (id) { spy.observe(document.getElementById(id)); });
  }

  /* ------------------------------------------------ reveal on scroll */
  var revealEls = $$('.reveal, .reveal-stagger');
  if (!reduceMotion && 'IntersectionObserver' in window) {
    var ro = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); ro.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    revealEls.forEach(function (el) { ro.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ------------------------------------------------ phone mask: +380 (XX) XXX-XX-XX */
  // Returns the 9 subscriber digits after +380, whatever the user typed or pasted:
  // "067 123 45 67", "+380671234567", "80671234567" or digits typed after the "+380 " prefix.
  function digitsOf(v) {
    var d = (v || '').replace(/^\s*\+?\s*380/, '').replace(/\D/g, '');
    if (d.indexOf('380') === 0 && d.length > 9) d = d.slice(3);
    else if (d.indexOf('80') === 0 && d.length > 9) d = d.slice(2);
    if (d.charAt(0) === '0') d = d.slice(1);
    return d.slice(0, 9);
  }
  function formatPhone(d) {
    var out = '+380';
    if (!d.length) return out + ' ';
    out += ' (' + d.slice(0, 2);
    if (d.length >= 2) out += ')';
    if (d.length > 2) out += ' ' + d.slice(2, 5);
    if (d.length > 5) out += '-' + d.slice(5, 7);
    if (d.length > 7) out += '-' + d.slice(7, 9);
    return out;
  }
  function bindPhone(input) {
    input.addEventListener('focus', function () { if (!input.value) input.value = '+380 '; });
    input.addEventListener('blur', function () { if (digitsOf(input.value).length === 0) input.value = ''; });
    input.addEventListener('input', function () {
      var d = digitsOf(input.value);
      input.value = formatPhone(d);
      input.classList.toggle('is-valid', d.length === 9);
      if (d.length === 9) input.classList.remove('is-invalid');
    });
    input.addEventListener('keydown', function (e) {
      // let Backspace remove the digit instead of a formatting char
      if (e.key === 'Backspace' && input.selectionStart === input.value.length) {
        var d = digitsOf(input.value);
        if (d.length) { e.preventDefault(); input.value = formatPhone(d.slice(0, -1)); input.classList.remove('is-valid'); }
      }
    });
  }
  $$('input[type="tel"]').forEach(bindPhone);

  /* ------------------------------------------------ lead forms */
  function setError(form, html) {
    var box = $('.form__error', form);
    if (!box) return;
    if (html) { box.innerHTML = html; box.classList.add('is-shown'); }
    else { box.innerHTML = ''; box.classList.remove('is-shown'); }
  }
  function submitLead(form) {
    var nameEl = form.elements.name, phoneEl = form.elements.phone;
    var name = (nameEl.value || '').trim();
    var d = digitsOf(phoneEl.value);
    setError(form, '');
    nameEl.classList.remove('is-invalid'); phoneEl.classList.remove('is-invalid');
    if (name.length < 2) { nameEl.classList.add('is-invalid'); setError(form, 'Вкажіть, будь ласка, ваше ім’я.'); nameEl.focus(); return; }
    if (d.length !== 9) { phoneEl.classList.add('is-invalid'); setError(form, 'Вкажіть номер телефону повністю: +380 (XX) XXX-XX-XX.'); phoneEl.focus(); return; }

    var courseEl = form.querySelector('[name="course"]:checked') || form.querySelector('select[name="course"]');
    var course = courseEl ? courseEl.value : '';
    var instructor = form.elements.instructor ? form.elements.instructor.value : '';
    var payload = {
      name: name,
      phone: '+380' + d,
      course: course,
      instructor: instructor,
      page: location.pathname,
      form: form.getAttribute('data-form') || 'form'
    };
    var body = Object.keys(payload).map(function (k) { return encodeURIComponent(k) + '=' + encodeURIComponent(payload[k]); }).join('&');
    var btn = form.querySelector('[type="submit"]');
    var label = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner" aria-hidden="true"></span> Надсилаємо…';

    var done = function (ok) {
      btn.disabled = false; btn.innerHTML = label;
      if (ok) {
        var wrap = form.closest('[data-form-wrap]');
        if (wrap) {
          wrap.classList.add('is-sent');
          var s = $('.form-success', wrap);
          if (s) { s.classList.add('is-shown'); s.setAttribute('tabindex', '-1'); s.focus({ preventScroll: true }); }
        }
        form.reset();
        $$('.is-valid', form).forEach(function (el) { el.classList.remove('is-valid'); });
        window.dataLayer.push({ event: 'lead_form_submit', form_location: payload.form, course: course, instructor: instructor });
      } else {
        setError(form, 'Не вдалося надіслати заявку. Спробуйте ще раз або зателефонуйте: <a href="tel:+380962719074">(096) 271-90-74</a>, чи напишіть у <a href="viber://chat?number=%2B380962719074">Viber</a>.');
      }
    };
    var xhr = new XMLHttpRequest();
    xhr.open('POST', ENDPOINT, true);
    xhr.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded; charset=UTF-8');
    xhr.timeout = 15000;
    xhr.onload = function () { done(xhr.status >= 200 && xhr.status < 300); };
    xhr.onerror = xhr.ontimeout = function () { done(false); };
    xhr.send(body);
  }
  $$('form[data-lead]').forEach(function (form) {
    form.setAttribute('novalidate', '');
    form.addEventListener('submit', function (e) { e.preventDefault(); submitLead(form); });
  });
  $$('[data-form-reset]').forEach(function (b) {
    b.addEventListener('click', function () {
      var wrap = b.closest('[data-form-wrap]');
      wrap.classList.remove('is-sent');
      $('.form-success', wrap).classList.remove('is-shown');
    });
  });

  /* ------------------------------------------------ enrolment modal */
  var modal = $('#enrol-modal');
  function openForm(opts) {
    if (!modal) return;
    opts = opts || {};
    var wrap = $('[data-form-wrap]', modal);
    wrap.classList.remove('is-sent');
    $('.form-success', wrap).classList.remove('is-shown');
    var form = $('form', modal);
    setError(form, '');
    var sel = form.elements.course;
    if (opts.course) { for (var i = 0; i < sel.options.length; i++) if (sel.options[i].value === opts.course) sel.selectedIndex = i; }
    form.elements.instructor.value = opts.instructor || '';
    form.setAttribute('data-form', opts.source || 'modal');
    var ctx = $('.modal__context', modal);
    if (opts.instructor) { $('span', ctx).textContent = 'Інструктор: ' + opts.instructor; ctx.classList.add('is-shown'); }
    else ctx.classList.remove('is-shown');
    if (typeof modal.showModal === 'function') modal.showModal(); else modal.setAttribute('open', '');
    setTimeout(function () { form.elements.name.focus(); }, 60);
    window.dataLayer.push({ event: 'lead_form_open', form_location: opts.source || 'modal' });
  }
  window.openPopup = function () { openForm(); }; // backwards compatibility with old markup
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-open-form]');
    if (!t) return;
    e.preventDefault();
    openForm({ course: t.getAttribute('data-course'), instructor: t.getAttribute('data-instructor'), source: t.getAttribute('data-source') });
  });
  $$('dialog').forEach(function (d) {
    d.addEventListener('click', function (e) {
      if (e.target === d) d.close();
    });
    $$('[data-close]', d).forEach(function (b) { b.addEventListener('click', function () { d.close(); }); });
  });

  /* ------------------------------------------------ copy promo code */
  $$('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var text = b.getAttribute('data-copy');
      var ok = function () { toast('Промокод «' + text + '» скопійовано'); };
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(ok, function () { fallbackCopy(text); ok(); });
      else { fallbackCopy(text); ok(); }
    });
  });
  function fallbackCopy(t) {
    var ta = document.createElement('textarea');
    ta.value = t; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); } catch (err) { /* noop */ }
    document.body.removeChild(ta);
  }

  /* ------------------------------------------------ lazy map */
  $$('[data-map]').forEach(function (m) {
    var btn = $('button', m);
    if (!btn) return;
    btn.addEventListener('click', function () {
      var f = document.createElement('iframe');
      f.src = m.getAttribute('data-map');
      f.title = 'Карта локацій автошколи «Автоград»';
      f.loading = 'lazy';
      f.referrerPolicy = 'no-referrer-when-downgrade';
      f.allowFullscreen = true;
      m.appendChild(f);
      var fac = $('.map__facade', m); if (fac) fac.remove();
    });
  });

  /* ------------------------------------------------ horizontal slider buttons */
  $$('[data-slider]').forEach(function (root) {
    var track = $('.slider__track', root.closest('section') || root);
    var prev = $('[data-prev]', root), next = $('[data-next]', root);
    if (!track || !prev || !next) return;
    var step = function () { var c = track.firstElementChild; return c ? c.getBoundingClientRect().width + 16 : 300; };
    var update = function () {
      prev.disabled = track.scrollLeft < 8;
      next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 8;
    };
    prev.addEventListener('click', function () { track.scrollBy({ left: -step(), behavior: reduceMotion ? 'auto' : 'smooth' }); });
    next.addEventListener('click', function () { track.scrollBy({ left: step(), behavior: reduceMotion ? 'auto' : 'smooth' }); });
    track.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
    update();
  });

  /* ------------------------------------------------ instructor card photo switch */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('.icard__switch button');
    if (!b) return;
    var card = b.closest('.icard');
    card.setAttribute('data-view', b.getAttribute('data-view'));
    $$('button', b.parentNode).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
  });

  /* ------------------------------------------------ instructors filter */
  var grid = $('#igrid');
  if (grid) {
    var cards = $$('.icard', grid);
    var chips = $$('.fchip');
    var search = $('#isearch');
    var meta = $('#imeta');
    var empty = $('#iempty');
    var active = 'all';
    var plural = function (n) {
      var m10 = n % 10, m100 = n % 100;
      if (m10 === 1 && m100 !== 11) return 'інструктор';
      if (m10 >= 2 && m10 <= 4 && (m100 < 10 || m100 >= 20)) return 'інструктори';
      return 'інструкторів';
    };
    var apply = function () {
      var q = (search && search.value || '').trim().toLowerCase();
      var shown = 0;
      cards.forEach(function (c) {
        var tags = c.getAttribute('data-tags') || '';
        var hay = c.getAttribute('data-search') || '';
        var ok = (active === 'all' || tags.split(' ').indexOf(active) > -1) && (!q || hay.indexOf(q) > -1);
        c.hidden = !ok;
        if (ok) shown++;
      });
      if (meta) meta.textContent = 'Показано ' + shown + ' ' + plural(shown);
      if (empty) empty.classList.toggle('is-shown', shown === 0);
    };
    chips.forEach(function (ch) {
      ch.addEventListener('click', function () {
        active = ch.getAttribute('data-filter');
        chips.forEach(function (x) { x.setAttribute('aria-pressed', String(x === ch)); });
        apply();
        var top = grid.getBoundingClientRect().top + window.scrollY - 180;
        if (window.scrollY > top) window.scrollTo({ top: top, behavior: reduceMotion ? 'auto' : 'smooth' });
      });
    });
    if (search) search.addEventListener('input', apply);
    var reset = $('#ireset');
    if (reset) reset.addEventListener('click', function () { search.value = ''; chips[0].click(); });
    // deep-link: ?filter=auto
    var p = new URLSearchParams(location.search).get('filter');
    var pre = p && chips.filter(function (c) { return c.getAttribute('data-filter') === p; })[0];
    if (pre) pre.click(); else apply();
  }

  /* ------------------------------------------------ lightbox */
  var lb = $('#lightbox');
  if (lb) {
    var lbImg = $('img', lb), lbCap = $('figcaption', lb), lbCount = $('.lightbox__count', lb);
    var group = [], idx = 0;
    var show = function (i) {
      idx = (i + group.length) % group.length;
      var it = group[idx];
      lbImg.src = it.getAttribute('data-full');
      lbImg.alt = it.getAttribute('data-caption') || '';
      lbCap.textContent = it.getAttribute('data-caption') || '';
      lbCount.textContent = group.length > 1 ? (idx + 1) + ' / ' + group.length : '';
      $$('.lightbox__prev, .lightbox__next', lb).forEach(function (b) { b.hidden = group.length < 2; });
    };
    document.addEventListener('click', function (e) {
      var t = e.target.closest('[data-full]');
      if (!t) return;
      e.preventDefault();
      var g = t.getAttribute('data-group');
      group = g ? $$('[data-full][data-group="' + g + '"]') : [t];
      show(group.indexOf(t));
      lb.showModal();
    });
    $('.lightbox__prev', lb).addEventListener('click', function () { show(idx - 1); });
    $('.lightbox__next', lb).addEventListener('click', function () { show(idx + 1); });
    lb.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') show(idx - 1);
      if (e.key === 'ArrowRight') show(idx + 1);
    });
    lb.addEventListener('close', function () { lbImg.removeAttribute('src'); });
    var sx = null;
    lb.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) {
      if (sx === null) return;
      var dx = e.changedTouches[0].clientX - sx;
      if (Math.abs(dx) > 50 && group.length > 1) show(idx + (dx < 0 ? 1 : -1));
      sx = null;
    });
  }

  /* ------------------------------------------------ FAQ: one open at a time */
  $$('.faq-list').forEach(function (list) {
    $$('details', list).forEach(function (d) {
      d.addEventListener('toggle', function () {
        if (d.open) $$('details', list).forEach(function (o) { if (o !== d) o.open = false; });
      });
    });
  });

  /* ------------------------------------------------ year */
  $$('[data-year]').forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();
