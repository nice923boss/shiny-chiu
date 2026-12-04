/* Print gallery (tabbed masonry with column drift) and the shared image lightbox. */
(function () {
  'use strict';

  const App = window.App;
  const { $, $$, esc, pad, clamp, env } = App;
  const M = App.media;
  const { SITE, LABELS: L, IMAGES, IMG, WORK } = App.data;
  const ORDER = Object.keys(L.sets);
  const capTitle = (cap) => String(cap || '').split('｜').pop();

  // ------------------------------------------------------------------ lightbox
  const lb = $('#lightbox');
  const im = $('.lightbox__stage img', lb);
  const elCap = $('.lightbox__cap', lb), elIdx = $('.lightbox__idx', lb), elWork = $('.lightbox__work', lb);
  let list = [], at = 0, origin = null, originAt = 0, hideT = 0;
  const EASE = 'cubic-bezier(.16,1,.3,1)';

  function fit(d) {
    const vw = window.innerWidth, vh = window.innerHeight, m = env.mobile;
    const maxW = vw - (m ? 24 : 180), maxH = vh - (m ? 150 : 170);
    const s = Math.min(maxW / d.w, maxH / d.h, 1.6);
    const w = Math.round(d.w * s), h = Math.round(d.h * s);
    return { w, h, left: Math.round((vw - w) / 2), top: Math.round((vh - h) / 2 - (m ? 24 : 12)) };
  }
  function place(d) {
    const f = fit(d);
    Object.assign(im.style, { width: f.w + 'px', height: f.h + 'px', left: f.left + 'px', top: f.top + 'px' });
    return f;
  }
  // transform that puts the stage image over el (cropped like el, via clip-path)
  function flipFrom(el, f) {
    const r = el.getBoundingClientRect();
    if (!r.width || r.bottom < 0 || r.top > window.innerHeight) return null;
    const s = Math.max(r.width / f.w, r.height / f.h);
    const ix = Math.max(0, (f.w - r.width / s) / 2), iy = Math.max(0, (f.h - r.height / s) / 2);
    const dx = r.left + r.width / 2 - (f.left + f.w / 2), dy = r.top + r.height / 2 - (f.top + f.h / 2);
    const rad = (parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0) / s;
    return {
      transform: 'translate(' + dx.toFixed(1) + 'px,' + dy.toFixed(1) + 'px) scale(' + s.toFixed(4) + ')',
      clipPath: 'inset(' + iy.toFixed(1) + 'px ' + ix.toFixed(1) + 'px round ' + rad.toFixed(1) + 'px)',
    };
  }
  const REST = { transform: 'translate(0px,0px) scale(1)', clipPath: 'inset(0px 0px round 0px)' };

  function hires(d) {
    const want = window.innerWidth * Math.min(2, window.devicePixelRatio || 1) > 1700 ? 2400 : 1600;
    const url = M.src(d, want);
    if (im.getAttribute('src') === url) return;
    const pre = new Image();
    pre.src = url;
    (pre.decode ? pre.decode() : Promise.resolve()).then(() => {
      if (list[at] === d.slug) im.src = url;
    }, () => {});
  }
  function ui(d) {
    elCap.textContent = d.cap || '';
    elIdx.textContent = pad(at + 1) + ' / ' + pad(list.length);
    const w = d.key && WORK[d.key];
    const inWork = App.modal.isOpen && location.hash === '#work/' + d.key;
    elWork.hidden = !w || inWork;
    if (w) {
      elWork.href = '#work/' + w.key;
      elWork.textContent = (w.live ? '看影片：' : '看作品：') + w.brand + ' →';
    }
    lb.classList.toggle('is-single', list.length < 2);
  }
  function show(dir) {
    const d = IMG[list[at]];
    if (!d) return;
    im.alt = d.cap || '';
    im.src = M.src(d, 960);
    im.style.objectPosition = M.pos(d.focus);
    place(d);
    ui(d);
    if (!env.reduced && im.animate) {
      im.animate([{ opacity: 0, transform: 'translate(' + dir * 60 + 'px,0) scale(.96)' }, { opacity: 1, transform: 'none' }],
        { duration: 620, easing: EASE });
    }
    hires(d);
  }
  function step(dir) {
    if (list.length < 2) return;
    at = (at + dir + list.length) % list.length;
    show(dir);
  }

  function open(slugs, idx, from) {
    list = slugs.filter((s) => IMG[s]);
    if (!list.length) return;
    at = clamp(idx || 0, 0, list.length - 1);
    origin = from || null;
    originAt = at;
    const d = IMG[list[at]];
    clearTimeout(hideT);
    lb.hidden = false;
    im.alt = d.cap || '';
    im.src = (from && from.currentSrc) || M.src(d, 960);
    im.style.objectPosition = M.pos(d.focus);
    const f = place(d);
    ui(d);
    void lb.offsetWidth;
    lb.classList.add('is-open');
    if (!App.lightboxOpen) App.lock(true);
    App.lightboxOpen = true;
    const k = from && !env.reduced && im.animate ? flipFrom(from, f) : null;
    if (k) im.animate([k, REST], { duration: 820, easing: EASE });
    else if (im.animate && !env.reduced) im.animate([{ opacity: 0, transform: 'scale(.94)' }, { opacity: 1, transform: 'none' }], { duration: 500, easing: EASE });
    hires(d);
    setTimeout(() => $('.modal__close', lb).focus({ preventScroll: true }), 60);
  }
  function close() {
    if (!App.lightboxOpen) return;
    App.lightboxOpen = false;
    lb.classList.remove('is-open');
    const d = IMG[list[at]];
    const k = origin && at === originAt && origin.isConnected && !env.reduced && im.animate && d ? flipFrom(origin, fit(d)) : null;
    if (k) im.animate([REST, k], { duration: 640, easing: EASE, fill: 'forwards' });
    else if (im.animate && !env.reduced) im.animate([{ opacity: 1 }, { opacity: 0, transform: 'scale(.96)' }], { duration: 380, easing: EASE, fill: 'forwards' });
    App.lock(false);
    const back = origin && origin.closest('button, a');
    hideT = setTimeout(() => {
      lb.hidden = true;
      im.getAnimations && im.getAnimations().forEach((a) => a.cancel());
      im.removeAttribute('src');
    }, k ? 660 : 420);
    if (back) back.focus({ preventScroll: true });
    origin = null;
  }
  App.lightbox = { open, close };

  lb.addEventListener('click', (e) => {
    if (e.target.closest('[data-close]')) close();
    else if (e.target.closest('.lightbox__nav--prev')) step(-1);
    else if (e.target.closest('.lightbox__nav--next')) step(1);
  });
  elWork.addEventListener('click', () => close());
  document.addEventListener('keydown', (e) => {
    if (!App.lightboxOpen) return;
    if (e.key === 'Escape') close();
    else if (e.key === 'ArrowLeft') step(-1);
    else if (e.key === 'ArrowRight') step(1);
    else return;
    e.preventDefault();
    e.stopPropagation();
  }, true);
  let sx = 0, sy = 0, st = 0;
  lb.addEventListener('pointerdown', (e) => {
    sx = e.clientX;
    sy = e.clientY;
    st = performance.now();
  });
  lb.addEventListener('pointerup', (e) => {
    const dx = e.clientX - sx, dy = e.clientY - sy;
    if (performance.now() - st < 600 && Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) step(dx < 0 ? 1 : -1);
  });
  window.addEventListener('resize', () => {
    if (App.lightboxOpen && IMG[list[at]]) place(IMG[list[at]]);
  });

  // ------------------------------------------------------------------ gallery
  App.modules.push(function gallery() {
    const tabs = $('#galTabs'), note = $('#galNote'), grid = $('#galGrid');
    const sets = ORDER.filter((s) => IMAGES.some((i) => i.set === s));
    const bySet = { all: sets.reduce((a, s) => a.concat(IMAGES.filter((i) => i.set === s)), []) };
    sets.forEach((s) => (bySet[s] = IMAGES.filter((i) => i.set === s)));
    const ids = sets.concat('all');
    const label = (s) => (s === 'all' ? '全部' : L.sets[s]);
    let cur = '', cols = 0, items = [], swapT = 0;

    tabs.innerHTML = ids.map((s) =>
      '<button type="button" class="tab" role="tab" id="gtab-' + s + '" data-set="' + s + '" aria-selected="false" aria-controls="galGrid" tabindex="-1">' +
      esc(label(s)) + '<sup>' + bySet[s].length + '</sup></button>').join('');
    grid.setAttribute('role', 'tabpanel');

    const colCount = () => (window.innerWidth >= 1200 ? 4 : window.innerWidth >= 768 ? 3 : 2);
    function itemHTML(d, i) {
      const w = d.key && WORK[d.key];
      return '<figure class="gitem" data-reveal style="--d:' + (i % 8) * 0.06 + 's">' +
        '<button type="button" class="gitem__btn" data-i="' + i + '" data-cursor="放大" aria-label="放大：' + esc(d.cap) + '">' +
        '<span class="gitem__box" style="aspect-ratio:' + d.w + ' / ' + d.h + ';background-color:' + d.color + '">' +
        M.img(d.slug, { cls: 'fill', sizes: '(max-width: 767px) 50vw, (max-width: 1199px) 33vw, 25vw', gl: true }) + '</span></button>' +
        '<figcaption><span>' + esc(cur === 'all' ? d.cap : capTitle(d.cap)) + '</span>' +
        (w && w.live ? '<a href="#work/' + w.key + '" class="gitem__work" aria-label="看作品：' + esc(w.brand) + '">▶ 影片</a>' : '') +
        '</figcaption></figure>';
    }
    function layout() {
      cols = colCount();
      const h = new Array(cols).fill(0), buckets = Array.from({ length: cols }, () => []);
      items.forEach((d, i) => {
        let c = 0;
        for (let k = 1; k < cols; k++) if (h[k] < h[c] - 0.02) c = k;
        buckets[c].push(itemHTML(d, i));
        h[c] += d.h / d.w + 0.12;
      });
      grid.style.setProperty('--cols', cols);
      grid.innerHTML = buckets.map((b, i) => '<div class="gcol" data-col="' + i + '">' + b.join('') + '</div>').join('');
      App.reveal(grid);
      App.gl.scan(grid);
      App.relayout();
    }
    function select(s, o = {}) {
      if (!bySet[s]) s = 'portrait';
      if (s === cur && !o.force) return;
      const first = !cur;
      cur = s;
      $$('.tab', tabs).forEach((t) => {
        const on = t.dataset.set === s;
        t.classList.toggle('is-on', on);
        t.setAttribute('aria-selected', on);
        t.tabIndex = on ? 0 : -1;
        if (on && !first) t.scrollIntoView({ block: 'nearest', inline: 'center', behavior: env.reduced ? 'auto' : 'smooth' });
      });
      grid.setAttribute('aria-labelledby', 'gtab-' + s);
      note.textContent = (SITE.setNotes && SITE.setNotes[s]) || '';
      items = bySet[s];
      clearTimeout(swapT);
      if (first || env.reduced) return layout();
      grid.classList.add('is-out');
      swapT = setTimeout(() => {
        layout();
        grid.classList.remove('is-out');
      }, 320);
    }

    tabs.addEventListener('click', (e) => {
      const t = e.target.closest('[data-set]');
      if (!t) return;
      select(t.dataset.set);
      history.replaceState(null, '', '#gallery=' + t.dataset.set);
    });
    tabs.addEventListener('keydown', (e) => {
      if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
      const i = ids.indexOf(cur) + (e.key === 'ArrowRight' ? 1 : -1);
      const s = ids[(i + ids.length) % ids.length];
      select(s);
      $('#gtab-' + s).focus();
      e.preventDefault();
    });
    grid.addEventListener('click', (e) => {
      const b = e.target.closest('.gitem__btn');
      if (b) App.lightbox.open(items.map((d) => d.slug), parseInt(b.dataset.i, 10), $('img', b));
    });

    // columns drift at different rates while the grid crosses the viewport
    const AMP = [26, 96, 48, 120];
    let drift = [];
    App.onLayout(() => {
      if (colCount() !== cols && cur) layout();
      drift = $$('.gcol', grid).map((el, i) => [el, cols > 2 ? AMP[i] : i ? 56 : 0, null]);
    });
    App.loop(() => {
      if (env.reduced || !drift.length) return;
      const r = grid.getBoundingClientRect(), vh = window.innerHeight;
      if (r.bottom < -200 || r.top > vh + 200) return;
      const p = clamp((vh - r.top) / (vh + r.height), 0, 1);
      for (const g of drift) {
        const y = ((0.5 - p) * g[1]).toFixed(1);
        if (y === g[2]) continue;
        g[2] = y;
        g[0].style.transform = 'translate3d(0,' + y + 'px,0)';
      }
    });

    App.route(/^gallery=(\w+)$/, (m, opts) => {
      select(m[1]);
      App.scrollTo('#gallery', { offset: -20, immediate: opts.initial });
    });
    const h = App.hash().match(/^gallery=(\w+)$/);
    select(h ? h[1] : 'portrait');
  });
})();
