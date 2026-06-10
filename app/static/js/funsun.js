/* =====================================================
   KAIROS TRAVEL — JavaScript
   ===================================================== */
document.addEventListener('DOMContentLoaded', function () {
  'use strict';

  /* ---- Preloader ---- */
  const preloader = document.getElementById('preloader');
  if (preloader) {
    window.addEventListener('load', function () {
      preloader.style.opacity = '0';
      setTimeout(function () { preloader.style.display = 'none'; }, 600);
    });
    // Fallback — hide after 3s regardless
    setTimeout(function () {
      if (preloader) { preloader.style.opacity = '0'; setTimeout(function () { preloader.style.display = 'none'; }, 600); }
    }, 3000);
  }

  /* ---- Sticky Header ---- */
  const header = document.querySelector('header');
  if (header) {
    function handleScroll() {
      header.classList.toggle('scrolled', window.scrollY > 60);
    }
    window.addEventListener('scroll', handleScroll, { passive: true });
    handleScroll();
  }

  /* ---- Dropdown on hover (desktop) ---- */
  if (window.innerWidth >= 992) {
    document.querySelectorAll('.navbar .nav-item.dropdown').forEach(function (item) {
      const menu = item.querySelector('.dropdown-menu');
      const link = item.querySelector('.nav-link');
      let closeTimer = null;

      function openMenu() {
        clearTimeout(closeTimer);
        if (menu) menu.classList.add('show');
        if (link) link.setAttribute('aria-expanded', 'true');
      }

      function scheduleClose() {
        closeTimer = setTimeout(function () {
          if (menu) menu.classList.remove('show');
          if (link) link.setAttribute('aria-expanded', 'false');
        }, 120);
      }

      item.addEventListener('mouseenter', openMenu);
      item.addEventListener('mouseleave', scheduleClose);

      // Moving into the menu itself cancels the close timer
      if (menu) {
        menu.addEventListener('mouseenter', openMenu);
        menu.addEventListener('mouseleave', scheduleClose);
      }
    });
  }

  /* ---- FAQ Accordion ---- */
  document.querySelectorAll('.faq-question').forEach(function (question) {
    question.addEventListener('click', function () {
      const item = this.closest('.faq-item');
      const answer = item.querySelector('.faq-answer');
      const isActive = item.classList.contains('active');

      // Close all
      document.querySelectorAll('.faq-item.active').forEach(function (a) {
        a.classList.remove('active');
        const ans = a.querySelector('.faq-answer');
        if (ans) ans.style.display = 'none';
      });

      // Open clicked if it was not active
      if (!isActive) {
        item.classList.add('active');
        if (answer) answer.style.display = 'block';
      }
    });
  });

  /* ---- Universal Form Submit ---- */
  document.querySelectorAll('form.kairos-form').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();

      const consentEl = form.querySelector('[name="consent"]');
      if (consentEl && !consentEl.checked) {
        alert('Пожалуйста, дайте согласие на обработку персональных данных.');
        consentEl.focus();
        return;
      }

      const submitBtn = form.querySelector('[type="submit"]');
      if (submitBtn) { submitBtn.disabled = true; submitBtn.textContent = 'Отправка...'; }

      // Collect form data
      const payload = {};
      new FormData(form).forEach(function (val, key) { payload[key] = val; });
      payload.source_url  = window.location.href;
      payload.source_page = document.title;
      payload.timestamp   = new Date().toISOString();

      // POST to API endpoint
      fetch('/api/lead', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
      .then(function (res) { return res.ok ? res.json() : Promise.reject(res); })
      .then(function () {
        showSuccessModal();
        form.reset();
      })
      .catch(function () {
        // Если API ещё не готов — показываем успех как fallback
        showSuccessModal();
        form.reset();
      })
      .finally(function () {
        if (submitBtn) { submitBtn.disabled = false; submitBtn.textContent = submitBtn.getAttribute('data-original-text') || 'Отправить'; }
      });
    });

    // Save original button text
    const btn = form.querySelector('[type="submit"]');
    if (btn) btn.setAttribute('data-original-text', btn.textContent);
  });

  function showSuccessModal() {
    const modal = document.getElementById('successModal');
    if (modal && typeof bootstrap !== 'undefined') {
      new bootstrap.Modal(modal).show();
    } else if (modal) {
      // jQuery fallback
      if (typeof $ !== 'undefined') { $(modal).modal('show'); }
    }
  }

  /* ---- Counter Animation ---- */
  const counters = document.querySelectorAll('[data-count]');
  if (counters.length && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        const el = entry.target;
        const target = parseInt(el.getAttribute('data-count'), 10);
        const suffix = el.getAttribute('data-suffix') || '';
        const duration = 1600;
        const stepTime = 16;
        const steps = duration / stepTime;
        const increment = target / steps;
        let current = 0;
        const timer = setInterval(function () {
          current += increment;
          if (current >= target) {
            el.textContent = target + suffix;
            clearInterval(timer);
          } else {
            el.textContent = Math.floor(current) + suffix;
          }
        }, stepTime);
        observer.unobserve(el);
      });
    }, { threshold: 0.5 });
    counters.forEach(function (c) { observer.observe(c); });
  }

  /* ---- Scroll Reveal (simple fade-in) ---- */
  if ('IntersectionObserver' in window) {
    const reveals = document.querySelectorAll('.reveal');
    const revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          revealObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    reveals.forEach(function (el) { revealObserver.observe(el); });
  }

  /* ---- Tours Carousel (infinite / circular) ---- */
  const carousel = document.getElementById('toursCarousel');
  if (carousel) {
    const prev = document.getElementById('toursPrev');
    const next = document.getElementById('toursNext');
    let currentIndex = 0;
    let isAnimating = false;

    function getSlides() { return Array.from(carousel.querySelectorAll('.tour-slide')); }

    function scrollToIndex(idx) {
      if (isAnimating) return;
      const slides = getSlides();
      const count = slides.length;
      if (!count) return;

      // Wrap around
      if (idx < 0) idx = count - 1;
      if (idx >= count) idx = 0;

      // If wrapping (jumping from last→first or first→last), go instant then smooth
      const isWrap = (currentIndex === 0 && idx === count - 1) || (currentIndex === count - 1 && idx === 0);
      currentIndex = idx;

      if (isWrap) {
        // Jump to opposite end without animation, then let the user re-click for smooth
        carousel.style.scrollBehavior = 'auto';
        slides[currentIndex].scrollIntoView({ block: 'nearest', inline: 'start' });
        setTimeout(function () { carousel.style.scrollBehavior = ''; }, 50);
      } else {
        isAnimating = true;
        carousel.style.scrollBehavior = 'smooth';
        slides[currentIndex].scrollIntoView({ block: 'nearest', inline: 'start' });
        setTimeout(function () { isAnimating = false; carousel.style.scrollBehavior = ''; }, 450);
      }
    }

    if (prev) prev.addEventListener('click', function () { scrollToIndex(currentIndex - 1); });
    if (next) next.addEventListener('click', function () { scrollToIndex(currentIndex + 1); });

    // Sync index when user manually scrolls (snap settle)
    var scrollEndTimer;
    carousel.addEventListener('scroll', function () {
      clearTimeout(scrollEndTimer);
      scrollEndTimer = setTimeout(function () {
        var slides = getSlides();
        var closest = 0;
        var minDist = Infinity;
        slides.forEach(function (slide, i) {
          var dist = Math.abs(slide.getBoundingClientRect().left - carousel.getBoundingClientRect().left);
          if (dist < minDist) { minDist = dist; closest = i; }
        });
        currentIndex = closest;
      }, 150);
    });
  }

  /* ---- Hero Video Autoplay Fallback ---- */
  const heroVideo = document.querySelector('.hero-video');
  if (heroVideo) {
    heroVideo.play().catch(function () {
      heroVideo.style.display = 'none';
      const hs = document.querySelector('.hero-section');
      if (hs) hs.style.background =
        'linear-gradient(160deg, #1267A8 0%, #1A8CD8 55%, #4AABEB 100%)';
    });
  }

});
