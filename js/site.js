(function () {
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Light only runs through artwork that is on screen.
  var seen = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      e.target.classList.toggle('live', e.isIntersecting);
    });
  });
  document.querySelectorAll('.num, .arch').forEach(function (n) { seen.observe(n); });

  // Recordings play while visible. Visitors who prefer less motion see the last frame.
  if (!still) {
    var clips = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { var p = e.target.play(); if (p) p.catch(function () {}); } else e.target.pause(); });
    }, { threshold: .25 });
    document.querySelectorAll('video.loop').forEach(function (v) { clips.observe(v); });
  }

  // "Run it here" swaps the recording for the simulator itself. Small screens get it in its own page.
  document.querySelectorAll('.app .try').forEach(function (a) {
    a.addEventListener('click', function (e) {
      if (innerWidth < 900 || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      var f = document.createElement('iframe'); f.src = a.href; f.title = 'Photonflux simulator';
      var wait = document.createElement('p'); wait.className = 'wait'; wait.setAttribute('role', 'status'); wait.textContent = 'Starting the simulator';
      a.parentNode.replaceChildren(f, wait);
      // Run does nothing until the first circuit is in, so stay covered a moment past load
      f.addEventListener('load', function () { setTimeout(function () { wait.remove(); f.focus({ preventScroll: true }); }, 3000); });
    });
  });

  var hero = document.querySelector('.hero');
  if (!hero) return;
  var slides = [].slice.call(hero.querySelectorAll('.slide'));
  var cap = hero.querySelector('.hero-cap'), dots = hero.querySelector('.dots');
  var at = 0, timer = null, playing = !still, HOLD = 6000;

  function show(i) {
    i = (i + slides.length) % slides.length;
    if (i === at) return;
    slides.forEach(function (s, k) {
      s.classList.toggle('was', k === at);
      s.classList.toggle('on', k === i);
      s.inert = k !== i;
    });
    at = i;
    var d = slides[i].dataset;
    cap.href = d.href;
    cap.querySelector('strong').textContent = d.title;
    cap.querySelector('span').textContent = d.text;
    marks.forEach(function (b, k) { b.setAttribute('aria-current', k === i ? 'true' : 'false'); });
  }
  function run() {
    clearInterval(timer);
    if (playing) timer = setInterval(function () { if (!document.hidden) show(at + 1); }, HOLD);
    toggle.textContent = playing ? 'Pause' : 'Play';
  }

  var toggle = document.createElement('button');
  toggle.type = 'button'; toggle.className = 'toggle';
  toggle.addEventListener('click', function () { playing = !playing; run(); });
  dots.appendChild(toggle);
  var marks = slides.map(function (s, k) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'dot';
    b.setAttribute('aria-label', 'Show ' + s.dataset.title);
    b.setAttribute('aria-current', k === 0 ? 'true' : 'false');
    b.addEventListener('click', function () { show(k); run(); });
    dots.appendChild(b); return b;
  });
  slides.forEach(function (s, k) { s.inert = k !== 0; });
  dots.hidden = false;

  var x0 = null, box = hero.querySelector('.slides');
  box.addEventListener('pointerdown', function (e) { x0 = e.clientX; });
  box.addEventListener('pointerup', function (e) {
    if (x0 === null) return;
    var dx = e.clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) { show(at + (dx < 0 ? 1 : -1)); run(); }
    else location.href = cap.href;
  });
  run();
})();
