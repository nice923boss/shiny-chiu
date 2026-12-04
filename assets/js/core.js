/* Shiny Chiu portfolio: core runtime shared by every section.
   Frame loop, smooth wheel scroll, reveal / split text, parallax, cursor,
   magnetic buttons, preloader, nav + dock, hash router, media helpers, modal. */
(function () {
  'use strict';

  const App = (window.App = window.App || {});
  const doc = document;
  const root = doc.documentElement;

  // ------------------------------------------------------------------ utils
  const $ = (sel, el = doc) => el.querySelector(sel);
  const $$ = (sel, el = doc) => Array.from(el.querySelectorAll(sel));
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ESC[c]);
  const pad = (n) => String(n).padStart(2, '0');
  const ease = {
    outExpo: (t) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t)),
    outCubic: (t) => 1 - Math.pow(1 - t, 3),
    inOutQuart: (t) => (t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2),
  };
  const mq = (q) => window.matchMedia(q);
  const env = {
    file: location.protocol === 'file:',
    fine: mq('(hover: hover) and (pointer: fine)').matches,
    reduced: mq('(prefers-reduced-motion: reduce)').matches,
    get mobile() { return window.innerWidth < 768; },
  };
  // document-relative top, ignoring transforms
  const offsetTop = (el) => {
    let y = 0;
    for (let n = el; n; n = n.offsetParent) y += n.offsetTop;
    return y;
  };
  const fmt = {
    dur(sec) {
      if (!sec) return '';
      const s = Math.round(sec);
      return Math.floor(s / 60) + ':' + pad(s % 60);
    },
    views(n) {
      if (!n) return '';
      if (n >= 1e8) return (n / 1e8).toFixed(1).replace(/\.0$/, '') + ' 億';
      if (n >= 1e4) return (n / 1e4).toFixed(n >= 1e6 ? 0 : 1).replace(/\.0$/, '') + ' 萬';
      return n.toLocaleString('en-US');
    },
  };
  Object.assign(App, { $, $$, clamp, lerp, esc, pad, ease, env, offsetTop, fmt });

  // ------------------------------------------------------------------ events
  const handlers = {};
  App.on = (ev, fn) => (handlers[ev] = handlers[ev] || []).push(fn);
  App.emit = (ev, ...args) => (handlers[ev] || []).forEach((fn) => fn(...args));

  // ------------------------------------------------------------------ data
  const D = (App.data = {
    SITE: window.SITE, LABELS: window.LABELS, WORKS: window.WORKS || [], IMAGES: window.IMAGES || [],
    IMG: {}, WORK: {},
  });
  D.IMAGES.forEach((i) => (D.IMG[i.slug] = i));
  D.WORKS.forEach((w) => (D.WORK[w.key] = w));

  // ------------------------------------------------------------------ frame loop
  const tasks = new Set();
  let lastT = 0;
  App.loop = (fn) => {
    tasks.add(fn);
    return () => tasks.delete(fn);
  };
  function tick(now) {
    const dt = lastT ? Math.min(4, (now - lastT) / 16.667) : 1;
    lastT = now;
    scrollStep(dt, now);
    tasks.forEach((fn) => fn(dt, now));
    requestAnimationFrame(tick);
  }

  // ------------------------------------------------------------------ scroll
  const S = (App.scroll = { y: window.scrollY, v: 0, dir: 1, locked: false, smooth: false });
  App.pointer = { x: -1, y: -1 };
  let cur = S.y, target = S.y, wheeling = false, tween = null, locks = 0;
  const maxScroll = () => root.scrollHeight - window.innerHeight;

  function nativeScroller(t) {
    let el = t && t.closest ? t.closest('[data-native-scroll]') : null;
    while (el) {
      if (el.scrollHeight > el.clientHeight + 1) {
        const oy = getComputedStyle(el).overflowY;
        if (oy === 'auto' || oy === 'scroll') return el;
      }
      el = el.parentElement ? el.parentElement.closest('[data-native-scroll]') : null;
    }
    return null;
  }
  function onWheel(e) {
    if (S.locked || e.ctrlKey || e.defaultPrevented) return;
    let dy = e.deltaY;
    if (Math.abs(e.deltaX) > Math.abs(dy)) return;
    if (nativeScroller(e.target)) return;
    if (e.deltaMode === 1) dy *= 32;
    else if (e.deltaMode === 2) dy *= window.innerHeight * 0.9;
    e.preventDefault();
    if (!wheeling) cur = target = window.scrollY;
    tween = null;
    target = clamp(target + dy, 0, maxScroll());
    wheeling = true;
  }
  function scrollStep(dt, now) {
    if (tween) {
      const p = clamp((now - tween.t0) / tween.dur, 0, 1);
      cur = lerp(tween.from, tween.to(), ease.inOutQuart(p));
      window.scrollTo(0, cur);
      if (p >= 1) {
        const done = tween.done;
        tween = null;
        target = cur;
        done && done();
      }
    } else if (wheeling) {
      cur = lerp(cur, target, 1 - Math.pow(0.88, dt));
      if (Math.abs(target - cur) < 0.4) {
        cur = target;
        wheeling = false;
      }
      window.scrollTo(0, cur);
    }
    const y = window.scrollY;
    const raw = (y - S.y) / dt;
    S.v = lerp(S.v, raw, 0.2);
    if (Math.abs(S.v) < 0.01) S.v = 0;
    if (raw > 0.5) S.dir = 1;
    else if (raw < -0.5) S.dir = -1;
    S.y = y;
  }
  window.addEventListener('scroll', () => {
    if (!wheeling && !tween) cur = target = window.scrollY;
  }, { passive: true });

  App.scrollTo = (dest, opts = {}) => {
    const off = opts.offset || 0;
    const resolve = () => {
      if (typeof dest === 'number') return clamp(dest, 0, maxScroll());
      const el = typeof dest === 'string' ? $(dest) : dest;
      if (!el) return window.scrollY;
      return clamp(el.getBoundingClientRect().top + window.scrollY + off, 0, maxScroll());
    };
    wheeling = false;
    if (opts.immediate || env.reduced) {
      tween = null;
      window.scrollTo(0, resolve());
      cur = target = window.scrollY;
      opts.done && opts.done();
      return;
    }
    const from = window.scrollY;
    const dur = clamp(450 + Math.abs(resolve() - from) * 0.1, 650, 1500);
    tween = { from, to: resolve, t0: performance.now(), dur, done: opts.done };
  };

  App.lock = (on) => {
    locks = Math.max(0, locks + (on ? 1 : -1));
    const locked = locks > 0;
    if (locked === S.locked) return;
    S.locked = locked;
    if (locked) {
      root.style.setProperty('--sbw', window.innerWidth - root.clientWidth + 'px');
      root.classList.add('is-locked');
      wheeling = false;
      tween = null;
    } else {
      root.classList.remove('is-locked');
      root.style.removeProperty('--sbw');
    }
  };

  // ------------------------------------------------------------------ layout
  const layoutFns = new Set();
  let layoutQueued = false;
  App.onLayout = (fn) => (layoutFns.add(fn), fn);
  App.relayout = () => {
    if (layoutQueued) return;
    layoutQueued = true;
    requestAnimationFrame(() => {
      layoutQueued = false;
      layoutFns.forEach((fn) => fn());
    });
  };
  window.addEventListener('resize', App.relayout);
  if ('ResizeObserver' in window) new ResizeObserver(() => App.relayout()).observe(doc.body);

  // ------------------------------------------------------------------ reveal + split text
  function split(el) {
    if (el.__split) return;
    el.__split = 1;
    const text = el.textContent.trim();
    let i = 0;
    const chars = text.split(/(\s+)/).map((word) => (/^\s+$/.test(word) ? ' ' :
      '<span class="w">' + Array.from(word).map((c) =>
        '<span class="ch"><span style="--i:' + i++ + '">' + esc(c) + '</span></span>').join('') + '</span>')).join('');
    el.innerHTML = '<span class="sr">' + esc(text) + '</span><span aria-hidden="true">' + chars + '</span>';
    el.style.setProperty('--n', i);
  }
  let revealIO = null;
  App.split = split;
  App.reveal = (scope = doc) => {
    $$('[data-split]', scope).forEach(split);
    if (!revealIO) {
      revealIO = new IntersectionObserver((entries) => {
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          e.target.classList.add('is-in');
          revealIO.unobserve(e.target);
        });
      }, { rootMargin: '0px 0px -8% 0px', threshold: 0.01 });
    }
    $$('[data-reveal], .split', scope).forEach((el) => {
      if (el.__rv) return;
      el.__rv = 1;
      revealIO.observe(el);
    });
  };

  // ------------------------------------------------------------------ parallax
  let para = [];
  App.parallax = (scope = doc) => {
    $$('[data-speed]', scope).forEach((el) => {
      if (el.__px) return;
      el.__px = { speed: parseFloat(el.dataset.speed) || 0, top: 0, h: 0, last: 0 };
      para.push(el);
    });
    App.relayout();
  };
  App.onLayout(() => {
    para = para.filter((el) => el.isConnected);
    para.forEach((el) => {
      el.__px.top = offsetTop(el);
      el.__px.h = el.offsetHeight;
    });
  });
  App.loop(() => {
    if (env.reduced) return;
    const vh = window.innerHeight, y = S.y;
    for (const el of para) {
      const p = el.__px;
      const center = p.top + p.h / 2 - y - vh / 2;
      if (Math.abs(center) > vh + p.h) continue;
      const ty = -center * p.speed;
      if (Math.abs(ty - p.last) < 0.15) continue;
      p.last = ty;
      el.style.transform = 'translate3d(0,' + ty.toFixed(2) + 'px,0)';
    }
  });

  // ------------------------------------------------------------------ cursor
  function initCursor() {
    if (!env.fine) return;
    const c = $('.cursor');
    if (!c) return;
    const ring = $('.cursor__ring', c), dot = $('.cursor__dot', c), label = $('.cursor__label', c);
    root.classList.add('has-cursor');
    let mx = -100, my = -100, rx = -100, ry = -100, shown = false;
    window.addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return;
      mx = App.pointer.x = e.clientX;
      my = App.pointer.y = e.clientY;
      if (!shown) {
        shown = true;
        rx = mx;
        ry = my;
        c.classList.add('is-on');
      }
      dot.style.transform = 'translate3d(' + mx + 'px,' + my + 'px,0)';
    }, { passive: true });
    root.addEventListener('mouseleave', () => { shown = false; c.classList.remove('is-on'); });
    doc.addEventListener('pointerover', (e) => {
      const t = e.target;
      if (!t.closest) return;
      const lab = t.closest('[data-cursor]');
      const link = t.closest('a, button, [role="button"], label, select, summary');
      c.classList.toggle('is-label', !!lab);
      label.textContent = lab ? lab.dataset.cursor : '';
      c.classList.toggle('is-link', !lab && !!link);
      c.classList.toggle('is-hidden', t.tagName === 'IFRAME' || !!t.closest('input, textarea'));
    });
    window.addEventListener('pointerdown', () => c.classList.add('is-down'));
    window.addEventListener('pointerup', () => c.classList.remove('is-down'));
    App.loop((dt) => {
      const k = 1 - Math.pow(0.8, dt);
      rx = lerp(rx, mx, k);
      ry = lerp(ry, my, k);
      ring.style.transform = 'translate3d(' + rx.toFixed(1) + 'px,' + ry.toFixed(1) + 'px,0)';
    });
  }

  // ------------------------------------------------------------------ magnetic buttons
  function initMagnetic() {
    if (!env.fine || env.reduced) return;
    let cur = null;
    const release = (el) => {
      el.classList.remove('is-mag');
      el.style.transform = '';
      el.__m = null;
    };
    doc.addEventListener('pointermove', (e) => {
      const el = e.target.closest ? e.target.closest('[data-magnetic]') : null;
      if (cur && cur !== el) release(cur);
      cur = el;
      if (!el) return;
      if (!el.__m) {
        const r = el.getBoundingClientRect();
        el.__m = { cx: r.left + r.width / 2, cy: r.top + r.height / 2, sy: window.scrollY };
        el.classList.add('is-mag');
      }
      const m = el.__m;
      const dy = window.scrollY - m.sy;
      const x = (e.clientX - m.cx) * 0.3;
      const y = (e.clientY - (m.cy - dy)) * 0.4;
      el.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0)';
    }, { passive: true });
    root.addEventListener('mouseleave', () => cur && release(cur));
  }

  // ------------------------------------------------------------------ preloader
  const imgReady = (img) => new Promise((res) => {
    if (!img || (img.complete && img.naturalWidth)) return res();
    img.addEventListener('load', res, { once: true });
    img.addEventListener('error', res, { once: true });
  });
  function preload(done) {
    const el = $('#preloader');
    let quick = location.hash.length > 1;
    try {
      quick = quick || !!sessionStorage.getItem('sc-visited');
      sessionStorage.setItem('sc-visited', '1');
    } catch (err) { /* storage blocked: treat as first visit */ }
    if (!el) return done();
    if (quick) el.classList.add('is-quick');
    const minT = quick ? 250 : 900, maxT = quick ? 500 : 1500;
    const waits = [doc.fonts ? doc.fonts.ready : Promise.resolve(), imgReady($('.hero__poster'))];
    let ready = 0;
    waits.forEach((p) => p.then(() => ready++));
    const count = $('.preloader__count span', el), bar = $('.preloader__bar i', el);
    const t0 = performance.now();
    let prog = 0, finished = false, last = t0;
    const stop = App.loop(() => {
      const now = performance.now(), t = now - t0;
      const k = 1 - Math.pow(1 - (quick ? 0.3 : 0.16), (now - last) / 16.7);
      last = now;
      const goal = t >= maxT ? 1 : Math.min(clamp(t / minT, 0, 1), 0.12 + (0.88 * ready) / waits.length);
      prog = lerp(prog, goal, k);
      if (goal === 1 && prog > 0.995) prog = 1;
      count.textContent = Math.round(prog * 100);
      bar.style.transform = 'scaleX(' + prog.toFixed(3) + ')';
      if (prog === 1 && !finished) {
        finished = true;
        stop();
        root.classList.add('is-ready');
        setTimeout(() => el.remove(), quick ? 900 : 1500);
        done();
      }
    });
  }

  // ------------------------------------------------------------------ nav + dock
  function initNav() {
    const nav = $('#nav'), dock = $('#dock');
    let dark = [], secs = [];
    App.onLayout(() => {
      dark = $$('[data-theme="dark"]').map((el) => {
        const t = offsetTop(el);
        return [t, t + el.offsetHeight];
      });
      secs = $$('a', dock).map((a) => {
        const el = doc.getElementById(a.dataset.sec);
        if (!el) return null;
        const t = offsetTop(el);
        return [a, t, t + el.offsetHeight];
      }).filter(Boolean);
    });
    const inDark = (py) => dark.some(([a, b]) => py >= a && py < b);
    const st = {};
    const set = (el, cls, on, k) => {
      if (st[k] === on) return;
      st[k] = on;
      el.classList.toggle(cls, on);
    };
    App.loop(() => {
      const y = S.y, vh = window.innerHeight;
      set(nav, 'is-dark', inDark(y + 34), 'nd');
      set(nav, 'is-scrolled', y > 40, 'ns');
      set(nav, 'is-hidden', y > vh * 1.2 && S.dir > 0 && Math.abs(S.v) > 0.5, 'nh');
      set(dock, 'is-dark', inDark(y + vh - 44), 'dd');
      set(dock, 'is-on', y > vh * 0.55, 'do');
      const mid = y + vh * 0.45;
      let act = null;
      for (const [a, t, b] of secs) if (mid >= t && mid < b) act = a;
      if (act !== st.act) {
        if (st.act) st.act.classList.remove('is-active');
        if (act) act.classList.add('is-active');
        st.act = act;
      }
    });
  }

  // ------------------------------------------------------------------ router
  const routes = [];
  App.route = (re, fn) => routes.push([re, fn]);
  App.hash = () => {
    const raw = location.hash.slice(1);
    try { return decodeURIComponent(raw); } catch (err) { return raw; }
  };
  App.dispatch = (opts = {}) => {
    const h = App.hash();
    if (App.modal.isOpen && !/^work\//.test(h)) {
      App.modal.close({ fromRoute: true });
      opts.afterModal = true;
    }
    for (const [re, fn] of routes) {
      const m = h.match(re);
      if (m) return fn(m, opts);
    }
    if (opts.afterModal) return;
    if (!h || h === 'top') return opts.initial ? null : App.scrollTo(0);
    const el = doc.getElementById(h);
    if (el) App.scrollTo(el, { immediate: opts.initial });
  };
  App.navigate = (hash, { replace = false, silent = false } = {}) => {
    const url = hash ? '#' + hash : location.pathname + location.search;
    if (replace) history.replaceState(null, '', url);
    else history.pushState(null, '', url);
    if (!silent) App.dispatch();
  };
  doc.addEventListener('click', (e) => {
    const a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
    e.preventDefault();
    const hash = a.getAttribute('href').slice(1);
    if (hash === App.hash() && !/^work\//.test(hash)) App.dispatch();
    else App.navigate(hash, { replace: a.hasAttribute('data-replace') });
  });
  // App.skipPop: set before history.back() when the page should stay where it is
  window.addEventListener('popstate', () => {
    if (App.skipPop) {
      App.skipPop = false;
      return;
    }
    App.dispatch({ pop: true });
  });

  // ------------------------------------------------------------------ media helpers
  const imgPath = (slug, w) => 'assets/img/' + slug + '-' + w + '.webp';
  const pos = (f) => (f ? f[0] + '% ' + f[1] + '%' : '50% 50%');
  // YouTube id whose thumbnail and embed may be shown: none for hand works with a
  // celebrity (portrait rights); those keep only the link out to YouTube
  const ytPic = (w) => (w.celeb ? '' : w.yt);
  const M = (App.media = {
    pos,
    ytPic,
    srcset: (i) => i.widths.map((w) => imgPath(i.slug, w) + ' ' + w + 'w').join(', '),
    src: (i, want = 960) => imgPath(i.slug, i.widths.find((w) => w >= want) || i.widths[i.widths.length - 1]),
    ytThumb: (id, t = 'hqdefault') => 'https://i.ytimg.com/vi/' + id + '/' + t + '.jpg',
    img(slug, o = {}) {
      const i = D.IMG[slug];
      if (!i) return '';
      const alt = o.alt != null ? o.alt : i.cap || '';
      return '<img class="' + (o.cls || '') + '" src="' + M.src(i, o.want || 960) + '" srcset="' + M.srcset(i) +
        '" sizes="' + (o.sizes || '50vw') + '" width="' + i.w + '" height="' + i.h + '" alt="' + esc(alt) +
        '" style="object-position:' + pos(i.focus) + ';background-color:' + i.color + '"' +
        (o.eager ? '' : ' loading="lazy"') + ' decoding="async"' + (o.gl ? ' data-gl' : '') + '>';
    },
    // the best still for a work, absolutely filling its (positioned) container
    still(w, o = {}) {
      const alt = w.brand + ' ' + w.title;
      const lz = o.eager ? '' : ' loading="lazy"';
      const sizes = o.sizes || '40vw';
      if (w.poster) {
        return '<img class="fill ' + (o.cls || '') + '" src="' + w.poster + '-960.webp" srcset="' + w.poster + '-480.webp 480w, ' +
          w.poster + '-960.webp 960w" sizes="' + sizes + '" width="' + w.pw + '" height="' + w.ph + '" alt="' + esc(alt) +
          '" style="object-position:' + pos(w.focus) + ';background-color:' + (w.color || '#1d1916') + '"' + lz + ' decoding="async">';
      }
      if (w.images && D.IMG[w.images[0]]) return M.img(w.images[0], { cls: 'fill ' + (o.cls || ''), sizes, alt, eager: o.eager });
      if (ytPic(w)) {
        const t = w.thumb || 'hqdefault';
        const lb = t === 'sddefault' || t === 'hqdefault';
        const set = t === 'maxresdefault' ? ' srcset="' + M.ytThumb(w.yt, 'mqdefault') + ' 320w, ' + M.ytThumb(w.yt, t) + ' 1280w" sizes="' + sizes + '"' : '';
        return '<span class="yt-still' + (lb ? ' lb' : '') + '"><img class="' + (o.cls || '') + '" src="' + M.ytThumb(w.yt, t) + '"' +
          set + ' alt="' + esc(alt) + '"' + lz + ' decoding="async" referrerpolicy="no-referrer"></span>';
      }
      return '';
    },
    hasStill: (w) => !!(w.poster || (w.images && D.IMG[w.images[0]]) || ytPic(w)),
    // {url, lb} of a work's still for floating previews; big = about 960px wide
    shot(w, big) {
      if (w.poster) return { url: w.poster + (big ? '-960' : '-480') + '.webp' };
      if (w.images && D.IMG[w.images[0]]) return { url: M.src(D.IMG[w.images[0]], big ? 960 : 480) };
      if (ytPic(w)) {
        const t = w.thumb || 'hqdefault';
        return { url: M.ytThumb(w.yt, t === 'maxresdefault' && !big ? 'mqdefault' : t), lb: t === 'sddefault' || t === 'hqdefault' };
      }
      return null;
    },
    imgShot: (slug, big) => (D.IMG[slug] ? { url: M.src(D.IMG[slug], big ? 960 : 480), pos: M.centre(D.IMG[slug], 260 / 340) } : null),
    // object-position that puts the focus point in the horizontal middle of a box of aspect ba (cover fit)
    centre(i, ba) {
      if (!i.focus) return '50% 50%';
      const ia = i.w / i.h;
      const fx = i.focus[0] / 100;
      const x = ia > ba ? clamp((fx * ia - ba / 2) / (ia - ba), 0, 1) * 100 : 50;
      return x.toFixed(1) + '% ' + i.focus[1] + '%';
    },
    // first image URL for small floating previews
    thumbUrl(w) {
      if (w.poster) return w.poster + '-480.webp';
      if (w.images && D.IMG[w.images[0]]) return M.src(D.IMG[w.images[0]], 480);
      if (ytPic(w)) return M.ytThumb(w.yt, w.thumb === 'maxresdefault' ? 'mqdefault' : w.thumb || 'hqdefault');
      return '';
    },
  });

  // muted loop videos: hover on desktop, visibility on touch (at most 3 at once)
  const playing = new Set();
  const loopIO = 'IntersectionObserver' in window ? new IntersectionObserver((entries) => {
    entries.forEach((e) => (e.isIntersecting ? startLoop(e.target) : stopLoop(e.target)));
  }, { threshold: 0.6 }) : null;
  function ensureVideo(box) {
    let v = box.__video;
    if (!v) {
      v = doc.createElement('video');
      v.className = 'fill loop-v';
      v.muted = true;
      v.loop = true;
      v.playsInline = true;
      v.setAttribute('playsinline', '');
      v.setAttribute('aria-hidden', 'true');
      v.preload = 'auto';
      v.src = box.__loopSrc;
      v.addEventListener('playing', () => box.classList.add('is-playing'));
      box.appendChild(v);
      box.__video = v;
    }
    return v;
  }
  function startLoop(box) {
    const v = ensureVideo(box);
    playing.add(box);
    if (playing.size > 3) stopLoop(playing.values().next().value);
    const p = v.play();
    if (p && p.catch) p.catch(() => {});
  }
  function stopLoop(box) {
    playing.delete(box);
    box.classList.remove('is-playing');
    if (box.__video) box.__video.pause();
  }
  App.loopOn = (box, src, mode) => {
    if (!src || env.reduced) return;
    box.__loopSrc = src;
    const m = mode || (env.fine ? 'hover' : 'view');
    if (m === 'hover') {
      const host = box.closest('[data-hover-host]') || box;
      host.addEventListener('pointerenter', () => startLoop(box));
      host.addEventListener('pointerleave', () => stopLoop(box));
    } else if (m === 'view' && loopIO) loopIO.observe(box);
    else if (m === 'auto') startLoop(box);
  };
  App.loopStop = stopLoop;

  // YouTube preview after a short hover, for works without a local loop
  App.ytPreviewOn = (box, w) => {
    if (!env.fine || env.file || env.reduced || !ytPic(w)) return;
    const host = box.closest('[data-hover-host]') || box;
    let timer = 0;
    host.addEventListener('pointerenter', () => {
      timer = setTimeout(() => {
        if (box.__yt) return;
        const f = doc.createElement('iframe');
        f.className = 'yt-preview';
        f.src = 'https://www.youtube-nocookie.com/embed/' + w.yt + '?autoplay=1&mute=1&controls=0&playsinline=1&rel=0&modestbranding=1&iv_load_policy=3&disablekb=1&start=' + (w.t || 0);
        f.allow = 'autoplay; encrypted-media';
        f.tabIndex = -1;
        f.setAttribute('aria-hidden', 'true');
        f.addEventListener('load', () => setTimeout(() => box.classList.add('is-playing'), 600));
        box.appendChild(f);
        box.__yt = f;
      }, 700);
    });
    host.addEventListener('pointerleave', () => {
      clearTimeout(timer);
      box.classList.remove('is-playing');
      if (box.__yt) {
        const f = box.__yt;
        box.__yt = null;
        setTimeout(() => f.remove(), 400);
      }
    });
  };

  // ------------------------------------------------------------------ YouTube player
  App.yt = {
    embed: (id, t = 0) => 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0&modestbranding=1&playsinline=1&iv_load_policy=3' + (t ? '&start=' + Math.floor(t) : ''),
    watch: (id, t = 0) => 'https://www.youtube.com/watch?v=' + id + (t ? '&t=' + Math.floor(t) + 's' : ''),
    playlist: (id) => 'https://www.youtube.com/playlist?list=' + id,
    frame(id, t, title, thumb) {
      if (env.file) {
        return '<div class="player__fallback"><img src="' + M.ytThumb(id, thumb || 'hqdefault') + '" alt="" referrerpolicy="no-referrer">' +
          '<div class="player__fallback-ui"><a class="btn btn--light" href="' + App.yt.watch(id, t) + '" target="_blank" rel="noopener">在 YouTube 觀看 ↗</a>' +
          '<p>本機檔案模式無法嵌入 YouTube；用本機伺服器或上線後即可直接播放。</p></div></div>';
      }
      return '<iframe src="' + App.yt.embed(id, t) + '" title="' + esc(title || 'YouTube') + '" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>';
    },
  };

  // ------------------------------------------------------------------ modal
  const modal = $('#modal');
  const panel = modal ? $('.modal__panel', modal) : null;
  let lastFocus = null;
  App.modal = {
    isOpen: false,
    panel,
    open(html, o = {}) {
      clearTimeout(this._t);
      panel.innerHTML = html;
      modal.className = 'modal ' + (o.cls || '');
      modal.setAttribute('aria-label', o.label || '內容');
      modal.hidden = false;
      panel.scrollTop = 0;
      void modal.offsetWidth;
      modal.classList.add('is-open');
      if (!this.isOpen) {
        lastFocus = doc.activeElement;
        App.lock(true);
      }
      this.isOpen = true;
      this.onClose = o.onClose || null;
      setTimeout(() => $('.modal__close', modal).focus({ preventScroll: true }), 60);
    },
    close(opts = {}) {
      if (!this.isOpen) return;
      this.isOpen = false;
      modal.classList.remove('is-open');
      const cb = this.onClose;
      this.onClose = null;
      this._t = setTimeout(() => {
        modal.hidden = true;
        panel.innerHTML = '';
      }, 600);
      App.lock(false);
      if (cb) cb(opts);
      if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
    },
  };
  if (modal) {
    modal.addEventListener('click', (e) => {
      if (e.target.closest('[data-close]')) App.modal.close();
    });
  }
  doc.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && App.modal.isOpen && !App.lightboxOpen) App.modal.close();
  });

  App.openVideo = (id, o = {}) => {
    const title = o.title || 'Showreel';
    App.modal.open(
      '<div class="player">' + App.yt.frame(id, o.t || 0, title, o.thumb) + '</div>' +
      '<div class="player__meta"><p class="player__title">' + esc(title) + '</p>' +
      '<a class="link-arrow" href="' + App.yt.watch(id, o.t) + '" target="_blank" rel="noopener">在 YouTube 開啟<span>↗</span></a></div>',
      { cls: 'modal--player', label: title });
  };

  // ------------------------------------------------------------------ small helpers
  let toastT = 0;
  App.toast = (msg) => {
    const t = $('#toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('is-on');
    clearTimeout(toastT);
    toastT = setTimeout(() => t.classList.remove('is-on'), 2200);
  };
  App.copy = (text, msg) => {
    const ok = () => App.toast(msg || '已複製');
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(ok, () => App.toast('無法自動複製，請手動選取'));
    } else {
      const ta = doc.createElement('textarea');
      ta.value = text;
      ta.style.cssText = 'position:fixed;opacity:0';
      doc.body.appendChild(ta);
      ta.select();
      const done = doc.execCommand('copy');
      ta.remove();
      done ? ok() : App.toast('無法自動複製，請手動選取');
    }
  };
  App.countUp = (el, to, dur = 1600) => {
    if (env.reduced) {
      el.textContent = to;
      return;
    }
    const t0 = performance.now();
    const stop = App.loop((dt, now) => {
      const p = clamp((now - t0) / dur, 0, 1);
      el.textContent = Math.round(to * ease.outExpo(p));
      if (p >= 1) stop();
    });
  };
  // run fn once when el first scrolls into view
  App.onceVisible = (el, fn, margin = '0px 0px -10% 0px') => {
    const io = new IntersectionObserver((entries) => {
      if (!entries.some((e) => e.isIntersecting)) return;
      io.disconnect();
      fn();
    }, { rootMargin: margin });
    io.observe(el);
  };

  // ------------------------------------------------------------------ boot
  App.modules = [];
  App.start = () => {
    if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
    if (env.fine && !env.reduced) {
      S.smooth = true;
      window.addEventListener('wheel', onWheel, { passive: false });
    }
    window.addEventListener('touchstart', () => { tween = null; }, { passive: true });
    root.classList.toggle('is-file', env.file);
    root.classList.toggle('is-fine', env.fine);
    root.classList.toggle('is-reduced', env.reduced);
    App.modules.forEach((m) => {
      try {
        m();
      } catch (err) {
        console.error('[module failed]', err);
      }
    });
    initCursor();
    initMagnetic();
    initNav();
    App.parallax();
    App.relayout();
    requestAnimationFrame(tick);
    preload(() => {
      App.reveal();
      App.emit('ready');
      App.dispatch({ initial: true });
    });
  };
})();
