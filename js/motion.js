/* Everything here is extra. Without it, or with reduced motion, the pages are complete and still. */
(function () {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var root = document.documentElement;
  root.classList.add('motion');
  var $ = function (s, el) { return [].slice.call((el || document).querySelectorAll(s)); };
  var clamp = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };
  var lerp = function (a, b, t) { return a + (b - a) * t; };
  var span = function (p, a, b) { var t = clamp((p - a) / (b - a)); return t * t * (3 - 2 * t); };

  /* One scroll loop for every scroll-driven piece */
  var jobs = [], queued = false;
  function frame() { queued = false; jobs.forEach(function (j) { j(); }); }
  function ask() { if (!queued) { queued = true; requestAnimationFrame(frame); } }
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', ask);
  addEventListener('load', ask);

  /* Do something once, the first time an element shows up */
  function once(list, fn, margin) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); fn(e.target); } });
    }, { rootMargin: margin || '0px 0px -12% 0px' });
    list.forEach(function (n) { io.observe(n); });
  }

  /* ---------- waveguides behind the headline ---------- */
  var first = document.querySelector('.statement.first');
  if (first) field(first);
  function field(box) {
    var cv = document.createElement('canvas'), c = cv.getContext('2d');
    cv.className = 'field'; cv.setAttribute('aria-hidden', 'true'); box.prepend(cv);
    var COL = ['#ff4a1c', '#ffba1a', '#f75fa0', '#8a5bff', '#2727c7', '#00b7a8'];
    var W, H, R, words = [], lines = [], rings = [], on = false, last = 0, slow = 0, frozen = false, over = false, t0 = performance.now();
    var lead = { x: 0, y: 0, tx: 0, ty: 0, r: 0, glow: [], side: [] };
    rings.push(lead);

    function size() {
      var d = Math.min(devicePixelRatio || 1, 2);
      W = box.clientWidth; H = box.clientHeight;
      cv.width = W * d; cv.height = H * d; c.setTransform(d, 0, 0, d, 0, 0); c.lineCap = 'round'; c.lineJoin = 'round';
      R = Math.max(46, Math.min(W * .075, 110));
      var gap = W < 700 ? 13 : 15, n = Math.ceil(H / gap);
      lines = [];
      for (var i = 0; i < n; i++) {
        var p = [];
        for (var k = 0; k < 1 + W / 1000; k++) p.push({ x: Math.random() * W * 1.2, v: 110 + Math.random() * 190, l: 40 + Math.random() * 110, c: COL[(Math.random() * COL.length) | 0] });
        lines.push({ y: gap * (i + .5), p: p });
      }
      rings.forEach(function (g) { g.side = []; });
      var o = box.getBoundingClientRect();
      words = $('h1,p:not(.hint)', box).map(function (n) {
        var g = document.createRange(); g.selectNodeContents(n); var b = g.getBoundingClientRect();
        return { x: b.left - o.left, y: b.top - o.top, w: b.width, h: b.height, a: n.tagName === 'H1' ? .6 : .92 };
      });
      if (!lead.x) { lead.x = W * .8; lead.y = H * .4; }
    }

    /* Height of line i at x. Each ring pushes it aside the way a cylinder parts a flow. */
    function at(i, x) {
      var y = lines[i].y;
      for (var k = 0; k < rings.length; k++) {
        var g = rings[k], dx = (x - g.x) / g.r, f = 1 / (1 + dx * dx);
        if (f < .02) continue;
        var d = lines[i].y - g.y, a = Math.abs(d), push = (Math.sqrt(d * d + 4.6 * g.r * g.r * f * f) - a) / 2;
        y += push * g.side[i];
      }
      return y;
    }
    function trace(i, a, b) {
      c.moveTo(a, at(i, a));
      for (var x = Math.ceil(a / 9) * 9; x < b; x += 9) if (x > a) c.lineTo(x, at(i, x));
      c.lineTo(b, at(i, b));
    }

    function draw(now) {
      if (!on || frozen) return;
      if (last && now - last > 45) slow++; else slow = Math.max(0, slow - .5);
      if (slow > 25 && t0 + 2500 < now) { frozen = true; var h = box.querySelector('.hint'); if (h) h.remove(); return; }   // too much for this machine: keep the last picture
      var dt = Math.max(0, Math.min(.05, (now - last) / 1000)), t = Math.max(0, now - t0) / 1000; last = now;
      var open = 1 - Math.pow(1 - clamp(t / 1.5), 4);                 // guides run in from the left
      if (!over) { lead.tx = W * (.76 + .15 * Math.sin(t * .31)); lead.ty = H * (.5 + .3 * Math.sin(t * .47 + 1)); }
      lead.x += (lead.tx - lead.x) * Math.min(1, dt * 5); lead.y += (lead.ty - lead.y) * Math.min(1, dt * 5);
      rings.forEach(function (g) {
        g.r += ((g === lead ? R : R * .72) - g.r) * Math.min(1, dt * 4);
        for (var i = 0; i < lines.length; i++) {
          var want = lines[i].y < g.y ? -1 : 1;
          g.side[i] = g.side[i] === undefined ? want : g.side[i] + (want - g.side[i]) * Math.min(1, dt * 9);
        }
      });
      c.clearRect(0, 0, W, H);
      c.strokeStyle = '#e3e3e8'; c.lineWidth = 1.5; c.beginPath();
      for (var i = 0; i < lines.length; i++) trace(i, 0, W * open);
      c.stroke();

      c.lineWidth = 3.5;
      lines.forEach(function (l, i) {
        l.p.forEach(function (p) {
          p.x += p.v * dt;
          if (p.x - p.l > W) { p.x = -Math.random() * 200; p.c = COL[(Math.random() * COL.length) | 0]; }
          var a = Math.max(0, p.x - p.l), b = Math.min(W * open, p.x);
          if (b <= a) return;
          c.strokeStyle = p.c; c.beginPath(); trace(i, a, b); c.stroke();
          rings.forEach(function (g) {                                // light close to a ring drops into it
            if (Math.abs(p.x - g.x) < 6 && Math.abs(l.y - g.y) < g.r * 1.3) { g.glow.push({ c: p.c, s: 1, a: l.y < g.y ? -1.57 : 1.57, k: g.glow.length % 4 }); if (g.glow.length > 9) g.glow.shift(); }
          });
        });
      });

      c.save(); c.shadowColor = '#fff'; c.shadowBlur = 40;                // quiet the light behind the words
      words.forEach(function (w) { c.fillStyle = 'rgba(255,255,255,' + w.a + ')'; c.fillRect(w.x - 6, w.y, w.w + 12, w.h); });
      c.restore();

      rings.forEach(function (g) {
        c.strokeStyle = '#d4d4da'; c.lineWidth = 1.5;
        for (var k = 0; k < 4; k++) { c.beginPath(); c.arc(g.x, g.y, g.r * (.9 - k * .15), 0, 7); c.stroke(); }
        g.glow = g.glow.filter(function (o) { return o.s > .02; });
        g.glow.forEach(function (o) {
          o.a += dt * 5.2; o.s -= dt * .3;
          c.globalAlpha = Math.min(1, o.s * 1.6); c.strokeStyle = o.c; c.lineWidth = 5;
          c.beginPath(); c.arc(g.x, g.y, g.r * (.9 - o.k * .15), o.a - 1.1, o.a); c.stroke(); c.globalAlpha = 1;
        });
      });
      requestAnimationFrame(draw);
    }

    box.addEventListener('pointermove', function (e) {
      if (e.pointerType === 'touch') return;
      var b = cv.getBoundingClientRect(); over = true; lead.tx = e.clientX - b.left; lead.ty = e.clientY - b.top;
    });
    box.addEventListener('pointerleave', function () { over = false; });
    box.addEventListener('click', function (e) {
      if (e.target.closest('a')) return;
      var b = cv.getBoundingClientRect();
      rings.push({ x: e.clientX - b.left, y: e.clientY - b.top, r: 1, glow: [], side: [] });
      if (rings.length > 6) rings.splice(1, 1);
    });
    if (matchMedia('(hover:hover)').matches) {
      var hint = document.createElement('p'); hint.className = 'hint'; hint.textContent = 'Click to drop a ring'; box.appendChild(hint);
    }
    if (document.fonts) document.fonts.ready.then(size);
    new ResizeObserver(function () { if (!frozen) size(); }).observe(box); size();
    new IntersectionObserver(function (es) {
      var was = on; on = es[0].isIntersecting;
      if (on && !was) { last = performance.now(); requestAnimationFrame(draw); }
    }).observe(box);
  }

  /* ---------- M1000: one shot from package to reticle ---------- */
  $('.cine').forEach(function (box) {
    box.classList.add('play');
    var stage = box.querySelector('.cine-stage'), art = box.querySelector('.cine-art'), steps = $('.cine-text li', box);
    var part = {}, tags = $('.tag', box), plan = box.querySelector('.cine-plan'), ret = box.querySelector('.cine-ret');
    //            layer: [x, y, width in the render, how far down it sits when assembled]
    var LAY = { substrate: [31, 732, 693, 0], interposer: [0, 511, 762, 246], chiplets: [128, 183, 504, 527], lid: [36, 0, 685, 790] };
    Object.keys(LAY).forEach(function (k) { part[k] = box.querySelector('.l-' + k); });
    function show(el, o) { el.style.opacity = o; el.style.visibility = o > .004 ? 'visible' : 'hidden'; }

    jobs.push(function () {
      var b = box.getBoundingClientRect(), len = b.height - stage.offsetHeight;
      if (b.bottom < -200 || b.top > innerHeight + 200) return;
      var p = clamp((stage.getBoundingClientRect().top - b.top) / len), W = art.clientWidth, H = art.clientHeight, small = W < 700;
      var e = span(p, .03, .22), fly = span(p, .34, .47), swap = span(p, .4, .47), turn = span(p, .47, .64), zoom = span(p, .74, .9);

      // render space (762 x 1079) to screen
      var k1 = Math.min(H * .95 / 1079, W * (small ? .82 : .66) / 762), k0 = Math.min(W * .92 / 762, H * .9 / 460), k = lerp(k0, k1, e);
      var gx = lerp((W - 762 * k0) / 2, small ? (W - 762 * k1) / 2 : W * .02, e), gy = H / 2 - lerp(890, 540, e) * k;
      Object.keys(LAY).forEach(function (n) {
        var l = LAY[n], up = n === 'substrate' ? 420 : n === 'interposer' ? 0 : -520;
        part[n].style.width = l[2] + 'px';
        part[n].style.transform = 'translate(' + (gx + l[0] * k) + 'px,' + (gy + (l[1] + l[3] * (1 - e) + up * fly) * k) + 'px) scale(' + k + ')';
        show(part[n], n === 'interposer' ? 1 - swap : 1 - fly);
      });
      tags.forEach(function (t) {
        var y = +t.dataset.y;
        t.style.transform = 'translate(' + (gx + 780 * k) + 'px,' + (gy + y * k) + 'px) translateY(-50%)';
        show(t, small ? 0 : span(p, .16, .23) * (1 - span(p, .33, .38)));
      });

      // plan (820 x 878): lies on the interposer, turns to face the camera, then zooms into the second reticle
      var f = Math.min(W / 820, H / 878) * .97, fx = (W - 820 * f) / 2, fy = (H - 878 * f) / 2;
      var q = Math.min(W / 580, H / 900) * .97, z = 420 * q / 190;
      var iso = [216 / 760 * k, -106 / 760 * k, 290 / 654 * k, 74 / 654 * k];
      iso.push(gx + 140 * k - 30 * iso[0] - 112 * iso[2], gy + 642 * k - 30 * iso[1] - 112 * iso[3]);
      var m = [f, 0, 0, f, fx, fy].map(function (v, i) { return lerp(iso[i], v, turn); });
      var tx = 220, ty = 112, s = f;
      if (zoom > 0) {
        s = f * Math.pow(z / f, zoom);
        var cx = lerp(fx + (tx + 95) * f, W / 2, zoom), cy = lerp(fy + (ty + 163.5) * f, (H - 900 * q) / 2 + 451 * q, zoom);
        m = [s, 0, 0, s, cx - (tx + 95) * s, cy - (ty + 163.5) * s];
      }
      plan.style.transform = 'matrix(' + m.join() + ')';
      show(plan, swap * (1 - span(p, .86, .92)));
      var qs = s * 190 / 420;
      ret.style.transform = 'matrix(' + [qs, 0, 0, qs, m[4] + tx * s - 80 * qs, m[5] + ty * s - 90 * qs].join() + ')';
      show(ret, span(p, .81, .88));

      var at = p < .12 ? 0 : p < .42 ? 1 : p < .8 ? 2 : 3;
      steps.forEach(function (li, i) { li.classList.toggle('on', i === at); li.inert = i !== at; });
    });
  });

  /* ---------- chip layouts: metal layers settle onto each other ---------- */
  $('.metal').forEach(function (box) {
    var img = $('img', box);
    jobs.push(function () {
      var b = box.getBoundingClientRect();
      if (b.bottom < -300 || b.top > innerHeight + 300) return;
      var p = 1 - span((b.top + b.height / 2) / innerHeight, .42, .98), gap = b.width * .052;
      box.style.setProperty('--u', (1 - p).toFixed(4));
      img.forEach(function (n, i) { n.style.transform = 'translateY(' + (b.height * .1 * (1 - p)).toFixed(1) + 'px) translateZ(' + ((i - 1.5) * gap * (1 - p)).toFixed(1) + 'px)'; });
    });
  });

  /* ---------- papers fan out of a pile ---------- */
  $('.stack').forEach(function (box) {
    jobs.push(function () {
      var b = box.getBoundingClientRect();
      if (b.bottom < -100 || b.top > innerHeight + 100) return;
      box.style.setProperty('--p', (1 - span(b.top / innerHeight, .3, .92)).toFixed(4));
    });
  });

  /* ---------- the simulator window stands up as it arrives ---------- */
  $('.app').forEach(function (box) {
    jobs.push(function () {
      var top = box.parentNode.getBoundingClientRect().top + box.offsetTop - box.parentNode.offsetTop;
      if (top > innerHeight * 1.3 || top < -innerHeight * 1.5) return;
      var u = span(top / innerHeight, .18, .95);
      box.style.transform = u ? 'perspective(1800px) rotateX(' + (u * 34).toFixed(2) + 'deg) scale(' + (1 - u * .1).toFixed(4) + ')' : '';
    });
  });

  /* ---------- art bands ---------- */
  function band(sel, fn) {                                             // fn gets 0 as the band enters at the bottom, 1 as it leaves at the top
    $(sel).forEach(function (box) {
      jobs.push(function () {
        var b = box.getBoundingClientRect();
        if (b.bottom < -100 || b.top > innerHeight + 100) return;
        fn(box, clamp((innerHeight - b.top) / (innerHeight + b.height)), b);
      });
    });
  }
  band('.print', function (box, p, b) {                                // four inks slide into register
    var u = 1 - span(p, .08, .55), to = [[0, 0, 0, 1], [.27, -.43, 1, -.2], [-.22, .49, -1, .3], [.13, .54, -.2, -1]];
    $('img', box).forEach(function (n, i) { var o = to[i], w = b.width / 100; n.style.transform = 'translate(' + ((o[0] + o[2] * 3.6 * u) * w).toFixed(1) + 'px,' + ((o[1] * .4 + o[3] * 1.4 * u) * w).toFixed(1) + 'px)'; });
  });
  band('.rays', function (box, p) {                                    // the two centers drift apart and the rays multiply
    var W = 1440, H = 550, s = 6.75, a = 40 + 330 * p, d = '';
    [W / 2 - a, W / 2 + a].forEach(function (x) {
      for (var i = 1, n = Math.hypot(W / 2 + a, H) / s + 1; i < n; i++) { var r = i * s; d += 'M' + (x - r).toFixed(2) + ' ' + H + 'a' + r + ' ' + r + ' 0 1 0 ' + 2 * r + ' 0a' + r + ' ' + r + ' 0 1 0 ' + -2 * r + ' 0'; }
    });
    box.querySelector('path').setAttribute('d', d);
  });
  band('.eye', function (box, p, b) {                                  // the scope sweeps
    var n = box.firstElementChild; n.style.transform = 'translateX(' + ((b.width - n.offsetWidth) * p).toFixed(1) + 'px)';
  });
  $('.weave').forEach(function (box) {                                 // a new pattern on every visit, and tiles that lift, turn and click into place
    var cv = document.createElement('canvas'), c = cv.getContext('2d'), art = new Image(), pic = document.createElement('canvas');
    var T, D, cols, rows = 3, tiles = [], on = false, timer, busy = false, under = -1, TURN = 520;
    for (var i = 0; i < 24; i++) tiles.push({ n: Math.random() < .5 ? 0 : 1, t: 0 });
    function size() {                                                  // one canvas, tiles a whole and even number of device pixels: no seams
      D = devicePixelRatio || 1; cols = innerWidth <= 760 ? 4 : 8;
      T = 2 * Math.ceil(box.clientWidth * D / cols / 2);
      cv.width = T * cols; cv.height = T * rows; cv.style.width = cv.width / D + 'px'; cv.style.height = cv.height / D + 'px';
      pic.width = pic.height = T; pic.getContext('2d').drawImage(art, 0, 0, T, T);
      draw(performance.now());
    }
    function put(i, turn, k) {
      c.setTransform(1, 0, 0, 1, (i % cols + .5) * T, (Math.floor(i / cols) + .5) * T);
      c.rotate(turn * Math.PI / 2); c.scale(k, k); c.drawImage(pic, -T / 2, -T / 2);
    }
    function draw(now) {
      var moving = [];
      c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#ffba1a'; c.fillRect(0, 0, cv.width, cv.height);
      for (var i = 0; i < cols * rows; i++) {
        var o = tiles[i], p = o.t ? (now - o.t) / TURN : 1;
        if (p < 1) moving.push([i, Math.max(0, p)]); else { o.t = 0; put(i, o.n, 1); }
      }
      moving.forEach(function (m) { put(m[0], tiles[m[0]].n - 1 + m[1] * m[1] * (3 - 2 * m[1]), 1 - .14 * Math.sin(Math.PI * m[1])); });
      busy = moving.length > 0;
      if (busy) requestAnimationFrame(draw);
    }
    function spin(i) {
      var o = tiles[i]; if (!o || o.t) return;
      o.n = o.n % 4 + 1; o.t = performance.now();
      if (!busy) { busy = true; requestAnimationFrame(draw); }
    }
    function hit(e) { var b = cv.getBoundingClientRect(); return Math.floor((e.clientX - b.left) * D / T) + cols * Math.floor((e.clientY - b.top) * D / T); }
    art.onload = function () {
      box.textContent = ''; box.appendChild(cv); size();
      new ResizeObserver(size).observe(box);
      box.addEventListener('pointermove', function (e) { if (e.pointerType !== 'mouse') return; var i = hit(e); if (i !== under) { under = i; spin(i); } });
      box.addEventListener('pointerleave', function () { under = -1; });
      box.addEventListener('click', function (e) { spin(hit(e)); });
      new IntersectionObserver(function (es) {
        on = es[0].isIntersecting; clearInterval(timer);
        if (on) timer = setInterval(function () { spin((Math.random() * cols * rows) | 0); }, 1600);
      }).observe(box);
    };
    art.src = '/images/work/band-tile.svg';
  });

  /* ---------- small things ---------- */
  var inside = document.referrer.indexOf(location.origin) === 0;       // arriving by page transition: the numeral is already there
  $('.num').forEach(function (n) { if (!n.closest('.slide') && !(inside && n.getBoundingClientRect().top < innerHeight)) n.classList.add('undrawn'); });
  once($('.num.undrawn'), function (n) { n.classList.remove('undrawn'); n.classList.add('drawing'); });

  $('.spectrum path').forEach(function (p) { p.setAttribute('pathLength', 1); });
  $('.spectrum').forEach(function (n) { n.classList.add('undrawn'); });
  once($('.spectrum'), function (n) { n.classList.remove('undrawn'); n.classList.add('drawing'); });

  once($('.product dd'), function (n) {                                // 114 Tbps counts up; ranges and signs are left alone
    var full = n.textContent, m = /^([\d,]*\.?\d+)(?=$|[^\d–+]*$)/.exec(full);
    if (!m) return;
    var end = +m[1].replace(/,/g, ''), dp = (m[1].split('.')[1] || '').length, t0 = performance.now();
    n.style.minWidth = n.offsetWidth + 'px';
    (function tick(now) {
      var t = clamp((now - t0) / 1100), v = end * (1 - Math.pow(1 - t, 4));
      n.textContent = t < 1 ? v.toLocaleString('en-US', { minimumFractionDigits: dp, maximumFractionDigits: dp }) + full.slice(m[1].length) : full;
      if (t < 1) requestAnimationFrame(tick);
    })(t0);
  });

  var mail = document.querySelector('.foot .mail');
  if (mail && matchMedia('(hover:hover)').matches) {                    // letters gain weight near the cursor
    var word = mail.textContent; mail.setAttribute('aria-label', word); mail.textContent = '';
    var letters = word.split('').map(function (ch) { var s = document.createElement('span'); s.textContent = ch; s.setAttribute('aria-hidden', 'true'); mail.appendChild(s); return s; });
    var foot = mail.closest('.foot');
    foot.addEventListener('pointermove', function (e) {
      var mid = letters.map(function (s) { var b = s.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; });
      letters.forEach(function (s, i) {
        var d = Math.hypot(mid[i][0] - e.clientX, (mid[i][1] - e.clientY) * .8);
        s.style.fontWeight = Math.round(400 + 400 * Math.exp(-d * d / 16000));
      });
    });
    foot.addEventListener('pointerleave', function () { letters.forEach(function (s) { s.style.fontWeight = ''; }); });
  }
  ask();
})();
