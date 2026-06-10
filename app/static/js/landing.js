(function () {
  'use strict';

  gsap.registerPlugin(ScrollTrigger);

  /* ══════════════════════════════════════════════════════════════
     НАСТРОЙКИ (МЕНЯТЬ ЗДЕСЬ)
  ══════════════════════════════════════════════════════════════ */

  // Время (сек) на котором видео останавливается для каждой сцены
  const sceneTimes = [
    0.0,  // Сцена 1
    3.2,  // Сцена 2
    5.7,  // Сцена 3
    9.8   // Сцена 4
  ];

  // High-res фото для остановок ('' = не показывать)
  const highResPhotos = [
    'assets/images/scene1-highres.png',
    'assets/images/scene2-highres.png',
    'assets/images/scene3-highres.png',
    'assets/images/scene4-highres.png'
  ];

  const TOTAL_SCENES = sceneTimes.length;

  /* ══════════════════════════════════════════════════════════════
     ЭЛЕМЕНТЫ
  ══════════════════════════════════════════════════════════════ */
  const video       = document.getElementById('hero-video');
  const scenes      = document.querySelectorAll('.scene');
  const dots        = document.querySelectorAll('.chapter-dot');
  const progressFill= document.getElementById('hero-progress-fill');
  const headerBtn   = document.querySelector('.lnd-header-btn');
  const scrollHint  = document.querySelector('.scroll-hint');
  const header      = document.querySelector('.lnd-header');

  /* ══════════════════════════════════════════════════════════════
     HIGH-RES OVERLAY
  ══════════════════════════════════════════════════════════════ */
  const photoOverlay = document.createElement('div');
  photoOverlay.className = 'high-res-overlay';
  Object.assign(photoOverlay.style, {
    position: 'absolute', top: 0, left: 0, width: '100%', height: '100%',
    backgroundSize: 'cover', backgroundPosition: 'center',
    opacity: 0, pointerEvents: 'none',
    transition: 'opacity 0.15s ease', zIndex: 1
  });
  if (video) video.parentNode.insertBefore(photoOverlay, video.nextSibling);

  function showHighResPhoto(index) {
    const url = highResPhotos[index];
    if (url) {
      photoOverlay.style.backgroundImage = `url('${url}')`;
      photoOverlay.style.opacity = 1;
    }
  }

  /* ══════════════════════════════════════════════════════════════
     СОСТОЯНИЕ
  ══════════════════════════════════════════════════════════════ */
  let currentScene    = 0;
  let isTransitioning = false;
  let heroActive      = true;   // false после выхода из hero-секции
  let st              = null;   // ссылка на ScrollTrigger instance

  /* ══════════════════════════════════════════════════════════════
     UI
  ══════════════════════════════════════════════════════════════ */
  function updateUI() {
    const p = currentScene / (TOTAL_SCENES - 1);
    scenes.forEach((s, i) => s.classList.toggle('active', i === currentScene));
    dots.forEach((d, i) => d.classList.toggle('active', i === currentScene));
    if (progressFill) progressFill.style.width = (p * 100) + '%';
    if (headerBtn)    headerBtn.classList.toggle('visible', currentScene === TOTAL_SCENES - 1);
    if (scrollHint)   scrollHint.classList.toggle('visible', currentScene === 0);
  }

  /* ══════════════════════════════════════════════════════════════
     ПЕРЕХОДЫ МЕЖДУ СЦЕНАМИ
  ══════════════════════════════════════════════════════════════ */
  function goToScene(index) {
    const prev = currentScene;
    currentScene = index;
    isTransitioning = true;
    updateUI();

    photoOverlay.style.opacity = 0;
    video.pause();

    if (index > prev) {
      // Вперёд: сначала seek к началу сцены, потом play
      function onReadyToPlay() {
        video.removeEventListener('seeked', onReadyToPlay);
        video.play().catch(function () {
          // Autoplay заблокирован — показываем фото сразу
          showHighResPhoto(index);
          isTransitioning = false;
        });
      }
      video.addEventListener('seeked', onReadyToPlay);
      video.currentTime = sceneTimes[prev];
    } else {
      // Назад: seek к нужной сцене, показать фото по готовности
      function onSeekedBack() {
        video.removeEventListener('seeked', onSeekedBack);
        showHighResPhoto(index);
        isTransitioning = false;
      }
      video.addEventListener('seeked', onSeekedBack);
      video.currentTime = sceneTimes[index];
    }
  }

  function exitHero() {
    heroActive = false;
    if (st) { st.kill(true); st = null; }
    // setTimeout даёт GSAP время убрать spacer перед расчётом позиции
    setTimeout(function () {
      const postHero = document.querySelector('.post-hero');
      if (postHero) window.scrollTo({ top: postHero.offsetTop, behavior: 'smooth' });
    }, 100);
  }

  /* ══════════════════════════════════════════════════════════════
     СТОРОЖ ВИДЕО — останавливает когда достигнута нужная секунда
  ══════════════════════════════════════════════════════════════ */
  function checkVideoTime() {
    if (!video.paused && video.currentTime >= sceneTimes[currentScene]) {
      video.pause();
      showHighResPhoto(currentScene);
      isTransitioning = false;
    }
    requestAnimationFrame(checkVideoTime);
  }

  // Страховка: если видео дошло до конца раньше целевого времени
  video.addEventListener('ended', function () {
    if (isTransitioning) {
      showHighResPhoto(currentScene);
      isTransitioning = false;
    }
  });

  /* ══════════════════════════════════════════════════════════════
     ПЕРЕХВАТ WHEEL / TOUCH
  ══════════════════════════════════════════════════════════════ */
  function handleDirection(dir) {
    if (!heroActive) return;
    if (isTransitioning) return;

    const next = currentScene + dir;
    if (next < 0) return;
    if (next >= TOTAL_SCENES) {
      exitHero();
      return;
    }
    goToScene(next);
  }

  // Desktop — wheel
  window.addEventListener('wheel', function (e) {
    if (!heroActive) return;
    e.preventDefault();                  // блокируем нативный скролл
    if (isTransitioning) return;         // поглощаем, но не действуем

    if (e.deltaY > 0) handleDirection(1);
    else if (e.deltaY < 0) handleDirection(-1);
  }, { passive: false });

  // Mobile — touch
  let touchStartY = 0;
  window.addEventListener('touchstart', function (e) {
    touchStartY = e.touches[0].clientY;
  }, { passive: true });

  window.addEventListener('touchend', function (e) {
    if (!heroActive) return;
    const dy = touchStartY - e.changedTouches[0].clientY;
    if (Math.abs(dy) > 40) handleDirection(dy > 0 ? 1 : -1);
  }, { passive: true });

  /* ══════════════════════════════════════════════════════════════
     GSAP — только пиннинг секции
  ══════════════════════════════════════════════════════════════ */
  function initGSAP() {
    video.pause();
    showHighResPhoto(0);

    st = ScrollTrigger.create({
      trigger: '.hero-sequence',
      start: 'top top',
      end: '+=200%',
      pin: true,
      scrub: false,
      onUpdate: function (self) {
        if (header) header.classList.toggle('scrolled', self.progress > 0);
      }
    });

    checkVideoTime();
  }

  /* ══════════════════════════════════════════════════════════════
     СТАРТ
  ══════════════════════════════════════════════════════════════ */
  const pl = document.getElementById('lnd-preloader');
  if (pl) {
    pl.style.opacity = '0';
    setTimeout(() => { pl.style.display = 'none'; }, 700);
  }

  if (video) {
    if (video.readyState >= 1) initGSAP();
    else video.addEventListener('loadedmetadata', initGSAP);
  }

})();
