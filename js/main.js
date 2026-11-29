/* ============================================================
   Symmetric Machining Ltd. — interaction layer
   No dependencies. Progressive enhancement only.
   ============================================================ */
(function () {
  'use strict';

  var doc = document;
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Header state ---------- */
  var header = doc.querySelector('.site-header');
  if (header) {
    var onScroll = function () {
      header.classList.toggle('is-scrolled', window.scrollY > 12);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* ---------- Mobile navigation ---------- */
  var toggle = doc.querySelector('.nav-toggle');
  if (toggle) {
    var nav = doc.querySelector('.nav');
    toggle.addEventListener('click', function () {
      var open = doc.body.classList.toggle('nav-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) {
        doc.body.classList.remove('nav-open');
        toggle.setAttribute('aria-expanded', 'false');
      }
    });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && doc.body.classList.contains('nav-open')) {
        doc.body.classList.remove('nav-open');
        toggle.setAttribute('aria-expanded', 'false');
        toggle.focus();
      }
    });
  }

  /* ---------- Scroll reveal ---------- */
  var revealables = doc.querySelectorAll('[data-reveal]');
  if (revealables.length) {
    if (reduceMotion || !('IntersectionObserver' in window)) {
      revealables.forEach(function (el) { el.classList.add('is-visible'); });
    } else {
      var revealIO = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            revealIO.unobserve(entry.target);
          }
        });
      }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
      revealables.forEach(function (el) { revealIO.observe(el); });
    }
  }

  /* ---------- Counters ---------- */
  var counters = doc.querySelectorAll('[data-count]');
  if (counters.length) {
    var run = function (el) {
      var target = parseFloat(el.getAttribute('data-count'));
      var duration = 1300;
      if (reduceMotion) { el.textContent = el.getAttribute('data-count-final') || target; return; }
      var start = performance.now();
      var step = function (now) {
        var p = Math.min((now - start) / duration, 1);
        var eased = 1 - Math.pow(1 - p, 3);
        el.textContent = Math.round(target * eased).toString();
        if (p < 1) requestAnimationFrame(step);
        else el.textContent = el.getAttribute('data-count-final') || target;
      };
      requestAnimationFrame(step);
    };
    if (!('IntersectionObserver' in window)) {
      counters.forEach(run);
    } else {
      var countIO = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) { run(entry.target); countIO.unobserve(entry.target); }
        });
      }, { threshold: 0.5 });
      counters.forEach(function (el) { countIO.observe(el); });
    }
  }

  /* ---------- Active nav link ---------- */
  var navLinks = Array.prototype.slice.call(doc.querySelectorAll('.nav a[href^="#"]'));
  if (navLinks.length && 'IntersectionObserver' in window) {
    var map = {};
    navLinks.forEach(function (a) {
      var target = doc.querySelector(a.getAttribute('href'));
      if (target) { map[target.id] = a; }
    });
    var sectionIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        var link = map[entry.target.id];
        if (!link) return;
        if (entry.isIntersecting) {
          navLinks.forEach(function (l) { l.classList.remove('is-active'); });
          link.classList.add('is-active');
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(map).forEach(function (id) {
      var el = doc.getElementById(id);
      if (el) sectionIO.observe(el);
    });
  }

  /* ---------- Inquiry form -> mailto ---------- */
  var form = doc.querySelector('[data-inquiry-form]');
  if (form) {
    var status = form.querySelector('[data-form-status]');
    var mailTo = form.getAttribute('data-mailto') || '';
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var data = new FormData(form);
      var subject = 'Website inquiry — ' + (data.get('company') || data.get('name') || 'new job');
      var body = [
        'Name: ' + (data.get('name') || ''),
        'Company: ' + (data.get('company') || ''),
        'Email: ' + (data.get('email') || ''),
        'Phone: ' + (data.get('phone') || ''),
        'Service needed: ' + (data.get('service') || ''),
        '',
        'Details:',
        data.get('message') || '',
        '',
        '— Sent from symmetricmachining.ca'
      ].join('\n');
      var url = 'mailto:' + mailTo +
        '?subject=' + encodeURIComponent(subject) +
        '&body=' + encodeURIComponent(body);
      if (status) {
        status.textContent = 'Opening your email client\u2026 you can also reach us directly at ' + mailTo;
      }
      window.location.href = url;
    });
  }

  /* ---------- Gallery: filtering ---------- */
  var filters = doc.querySelector('[data-filters]');
  var grid = doc.querySelector('[data-gallery]');
  if (filters && grid) {
    var cards = Array.prototype.slice.call(grid.querySelectorAll('[data-category]'));
    filters.addEventListener('click', function (e) {
      var btn = e.target.closest('[data-filter]');
      if (!btn) return;
      var value = btn.getAttribute('data-filter');
      filters.querySelectorAll('.filter').forEach(function (f) {
        f.classList.toggle('is-active', f === btn);
        f.setAttribute('aria-pressed', f === btn ? 'true' : 'false');
      });
      cards.forEach(function (card) {
        var cats = (card.getAttribute('data-category') || '').split(/\s+/);
        var show = value === 'all' || cats.indexOf(value) !== -1;
        card.hidden = !show;
        card.classList.remove('is-entering');
        if (show && !reduceMotion) {
          // restart entry animation
          void card.offsetWidth;
          card.classList.add('is-entering');
        }
      });
      var count = doc.querySelector('[data-visible-count]');
      if (count) {
        count.textContent = cards.filter(function (c) { return !c.hidden; }).length;
      }
    });
  }

  /* ---------- Gallery: lightbox ---------- */
  var lightbox = doc.querySelector('[data-lightbox]');
  if (lightbox && grid) {
    var items = Array.prototype.slice.call(grid.querySelectorAll('[data-work]'));
    var lbTitle = lightbox.querySelector('[data-lb="title"]');
    var lbCat = lightbox.querySelector('[data-lb="category"]');
    var lbDesc = lightbox.querySelector('[data-lb="desc"]');
    var lbImg = lightbox.querySelector('[data-lb="image"]');
    var lbSpecs = lightbox.querySelector('[data-lb="specs"]');
    var lbCounter = lightbox.querySelector('[data-lb="counter"]');
    var lastFocus = null;
    var index = 0;

    var visibleItems = function () {
      return items.filter(function (i) { return !i.hidden; });
    };

    var render = function () {
      var list = visibleItems();
      if (!list.length) return;
      index = (index + list.length) % list.length;
      var el = list[index];
      lbImg.src = el.getAttribute('data-full') || el.querySelector('img').getAttribute('src');
      lbImg.alt = el.getAttribute('data-title') + ' — sample machining work';
      lbTitle.textContent = el.getAttribute('data-title');
      lbCat.textContent = el.getAttribute('data-cat-label');
      lbDesc.textContent = el.getAttribute('data-desc');
      lbCounter.textContent = (index + 1) + ' / ' + list.length;

      var specs = [];
      ['material', 'process', 'tolerance', 'volume'].forEach(function (key) {
        var v = el.getAttribute('data-' + key);
        if (v) specs.push('<dt>' + key + '</dt><dd>' + v + '</dd>');
      });
      lbSpecs.innerHTML = specs.join('');
    };

    var open = function (el) {
      var list = visibleItems();
      index = list.indexOf(el);
      if (index < 0) index = 0;
      lastFocus = document.activeElement;
      render();
      lightbox.classList.add('is-open');
      lightbox.setAttribute('aria-hidden', 'false');
      doc.documentElement.style.overflow = 'hidden';
      lightbox.querySelector('.lightbox__close').focus();
    };

    var close = function () {
      lightbox.classList.remove('is-open');
      lightbox.setAttribute('aria-hidden', 'true');
      doc.documentElement.style.overflow = '';
      if (lastFocus) lastFocus.focus();
    };

    var step = function (delta) { index += delta; render(); };

    grid.addEventListener('click', function (e) {
      var card = e.target.closest('[data-work]');
      if (card) open(card);
    });

    lightbox.addEventListener('click', function (e) {
      if (e.target === lightbox) close();
      if (e.target.closest('[data-lb="close"]')) close();
      if (e.target.closest('[data-lb="prev"]')) step(-1);
      if (e.target.closest('[data-lb="next"]')) step(1);
    });

    doc.addEventListener('keydown', function (e) {
      if (!lightbox.classList.contains('is-open')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowLeft') step(-1);
      if (e.key === 'ArrowRight') step(1);
      if (e.key === 'Tab') {
        // simple focus containment
        var focusables = lightbox.querySelectorAll('button, a[href]');
        var first = focusables[0], last = focusables[focusables.length - 1];
        if (e.shiftKey && doc.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && doc.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });

    // swipe on touch
    var startX = 0;
    lightbox.addEventListener('touchstart', function (e) { startX = e.changedTouches[0].clientX; }, { passive: true });
    lightbox.addEventListener('touchend', function (e) {
      var dx = e.changedTouches[0].clientX - startX;
      if (Math.abs(dx) > 60) step(dx < 0 ? 1 : -1);
    }, { passive: true });
  }

  /* ---------- Privacy-friendly video facade ---------- */
  /* Only a poster and a button are on the page initially: no YouTube request, and no
     YouTube cookies, until a visitor deliberately presses play. */
  var embeds = doc.querySelectorAll('[data-youtube]');
  Array.prototype.forEach.call(embeds, function (embed) {
    var stage = embed.querySelector('.embed__stage');
    var button = embed.querySelector('[data-embed-play]');
    if (!stage || !button) return;

    button.addEventListener('click', function () {
      var id = (embed.getAttribute('data-youtube') || '').trim();
      if (!id) return;

      var frame = doc.createElement('iframe');
      frame.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) +
        '?autoplay=1&rel=0&modestbranding=1';
      frame.title = embed.getAttribute('data-title') || 'Video';
      frame.setAttribute('allow', 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share');
      frame.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin');
      frame.setAttribute('allowfullscreen', '');

      while (stage.firstChild) stage.removeChild(stage.firstChild);
      stage.appendChild(frame);
      embed.classList.add('is-playing');
      frame.focus && frame.focus();
    });
  });
  /* ---------- Footer year ---------- */
  var year = doc.querySelector('[data-year]');
  if (year) year.textContent = new Date().getFullYear();
})();
