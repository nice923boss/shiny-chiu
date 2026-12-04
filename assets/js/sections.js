/* Sections: hero, intents, showreel, featured, brand marquee, roles, hands. */
(function () {
  'use strict';

  const App = window.App;
  const { $, $$, clamp, lerp, esc, pad, env, ease, fmt, offsetTop } = App;
  const M = App.media;
  const { SITE, LABELS: L, WORKS, IMG, WORK } = App.data;

  const typeText = (w) => w.types.map((t) => L.types[t]).join('・');
  const roleText = (w) => w.roles.map((r) => L.roles[r]).join('・');
  const metaText = (w) => [w.year || '', typeText(w), roleText(w)].filter(Boolean).join(' · ');
  App.text = { typeText, roleText, metaText };

  // floating image preview that trails the cursor (intents, celebs)
  function makePeek(el) {
    const st = { x: 0, y: 0, tx: 0, ty: 0, rot: 0, on: false, list: [], i: 0, timer: 0 };
    let stop = null;
    const show = (shots) => {
      el.innerHTML = shots.filter(Boolean).map((s, i) =>
        '<span class="peek__i' + (s.lb ? ' lb' : '') + (i === 0 ? ' is-on' : '') + '"><img src="' + s.url + '" alt="" decoding="async"' + (s.pos ? ' style="object-position:' + s.pos + '"' : '') + '></span>').join('');
      st.list = $$('.peek__i', el);
      st.i = 0;
      clearInterval(st.timer);
      if (st.list.length > 1) {
        st.timer = setInterval(() => {
          st.list[st.i].classList.remove('is-on');
          st.i = (st.i + 1) % st.list.length;
          st.list[st.i].classList.add('is-on');
        }, 900);
      }
      if (!st.on) {
        st.on = true;
        st.x = st.tx = App.pointer.x;
        st.y = st.ty = App.pointer.y;
      }
      el.classList.add('is-on');
      if (!stop) stop = App.loop(step);
    };
    const hide = () => {
      st.on = false;
      clearInterval(st.timer);
      el.classList.remove('is-on');
    };
    function step(dt) {
      st.tx = App.pointer.x;
      st.ty = App.pointer.y;
      const k = 1 - Math.pow(0.86, dt);
      const dx = st.tx - st.x;
      st.x = lerp(st.x, st.tx, k);
      st.y = lerp(st.y, st.ty, k);
      st.rot = lerp(st.rot, clamp(dx * 0.06, -10, 10), 0.12);
      el.classList.toggle('is-flip', st.x > innerWidth - 340);
      el.style.transform = 'translate3d(' + st.x.toFixed(1) + 'px,' + st.y.toFixed(1) + 'px,0) rotate(' + st.rot.toFixed(2) + 'deg)';
      if (!st.on && Math.abs(dx) < 0.5) {
        stop();
        stop = null;
      }
    }
    return { show, hide };
  }
  App.makePeek = makePeek;

  // ================================================================== HERO
  App.modules.push(function hero() {
    const sec = $('#top');
    const frame = $('.hero__frame', sec), media = $('.hero__media', sec), content = $('.hero__content', sec);
    const l1 = $('.hero__line--1', sec), l2 = $('.hero__line--2', sec), cue = $('.hero__cue', sec);
    const video = $('.hero__video', sec), motion = $('.hero__motion', sec), stats = $('#heroStats');
    const st = SITE.stats;

    stats.innerHTML = [
      [st.works, '件作品紀錄'],
      [st.brands, '個合作品牌'],
      [st.celebs, '位藝人手部替身'],
      [st.yearFrom + '–' + st.yearTo, '作品年份'],
    ].map(([n, label], i) => '<li style="--i:' + i + '"><b data-count="' + (typeof n === 'number' ? n : '') + '">' + n + '</b><span>' + label + '</span></li>').join('');

    const play = () => {
      const p = video.play();
      if (p && p.catch) p.catch(() => (motion.hidden = false));
    };
    video.addEventListener('playing', () => {
      media.classList.add('is-video');
      motion.textContent = '暫停動態';
    });
    video.addEventListener('pause', () => (motion.textContent = '播放動態'));
    motion.addEventListener('click', () => {
      if (!video.src) video.src = window.innerWidth < 768 ? video.dataset.srcM : video.dataset.src;
      video.paused ? play() : video.pause();
    });

    App.on('ready', () => {
      sec.classList.add('is-in');
      $$('[data-count]', stats).forEach((b, i) => {
        const n = parseInt(b.dataset.count, 10);
        if (n) setTimeout(() => App.countUp(b, n, 1800), 500 + i * 120);
      });
      if (env.reduced) {
        motion.hidden = false;
        return;
      }
      video.src = window.innerWidth < 768 ? video.dataset.srcM : video.dataset.src;
      play();
    });

    let h = 0, vh = 0, mx = 0, my = 0, last = -1, wasIn = true;
    App.onLayout(() => {
      h = sec.offsetHeight;
      vh = window.innerHeight;
    });
    App.loop(() => {
      const y = App.scroll.y;
      const inView = y < h;
      if (inView !== wasIn) {
        wasIn = inView;
        if (!env.reduced && video.src) inView ? play() : video.pause();
      }
      if (!inView) return;
      if (env.fine && !env.reduced && App.pointer.x >= 0) {
        mx = lerp(mx, (App.pointer.x / window.innerWidth - 0.5) * -18, 0.06);
        my = lerp(my, (App.pointer.y / vh - 0.5) * -12, 0.06);
      }
      const p = clamp(y / Math.max(1, h - vh), 0, 1);
      if (Math.abs(p - last) < 0.0005 && !env.fine) return;
      last = p;
      if (env.reduced) return;
      const e = ease.outCubic(p);
      frame.style.clipPath = 'inset(' + (e * 8).toFixed(2) + 'vh ' + (e * 6).toFixed(2) + 'vw round ' + (e * 18).toFixed(1) + 'px)';
      media.style.transform = 'translate3d(' + mx.toFixed(1) + 'px,' + my.toFixed(1) + 'px,0) scale(' + (1.06 + 0.1 * e).toFixed(4) + ')';
      l1.style.transform = 'translate3d(' + (-8 * e).toFixed(2) + 'vw,0,0)';
      l2.style.transform = 'translate3d(' + (8 * e).toFixed(2) + 'vw,0,0)';
      content.style.opacity = (1 - p * 1.5).toFixed(3);
      content.style.transform = 'translate3d(0,' + (-6 * e).toFixed(2) + 'vh,0)';
      stats.style.opacity = (1 - p * 2).toFixed(3);
      cue.style.opacity = (1 - p * 6).toFixed(3);
    });
  });

  // ================================================================== INTENTS
  const INTENT_HREF = {
    ad: 'works?type=tvc,film',
    hand: 'hands',
    print: 'gallery=portrait',
    screen: 'works?type=mv,drama',
    special: 'roles=sport',
  };
  const firstOfSet = (set) => (App.data.IMAGES.find((i) => i.set === set) || {}).slug;
  function intentShots(it, big) {
    let shots = [];
    if (it.id === 'hand') shots = ['h-mono', 'h-emerald', 'h-diamond-2', 'h-oil'].map((s) => M.imgShot(s, big));
    else if (it.id === 'print') shots = ['p-cape-1', 'p-rouge-1', firstOfSet('editorial'), firstOfSet('qipao'), firstOfSet('bridal')].map((s) => M.imgShot(s, big));
    else if (it.id === 'special') shots = ['s-yoga-red', 's-golf-swing', 'q-headpiece', 'c-rouge'].map((s) => M.imgShot(s, big));
    // ad / screen: curated stills of her (work posters often show co-stars or products)
    else if (it.id === 'ad') shots = ['x-uniqlo', 'x-rinnai', 'x-cabin-1', 'x-beauty', 'x-blouse'].map((s) => M.imgShot(s, big));
    else if (it.id === 'screen') shots = ['x-drama-2', 'c-night', 'x-drama-1', 'c-blonde', 'c-poster'].map((s) => M.imgShot(s, big));
    else shots = it.picks.map((k) => WORK[k] && M.shot(WORK[k], big));
    return shots.filter(Boolean);
  }

  App.modules.push(function intents() {
    const list = $('#intentList');
    list.innerHTML = L.intents.map((it, i) => {
      const thumbs = intentShots(it, false).slice(0, 3).map((s) =>
        '<span class="intent__thumb' + (s.lb ? ' lb' : '') + '"><img src="' + s.url + '" alt="" loading="lazy" decoding="async"' + (s.pos ? ' style="object-position:' + s.pos + '"' : '') + '></span>').join('');
      return '<li class="intent" data-reveal style="--d:' + i + '">' +
        '<a class="intent__a" href="#' + INTENT_HREF[it.id] + '" data-intent="' + it.id + '" data-cursor="前往">' +
        '<span class="intent__no">' + pad(i + 1) + '</span>' +
        '<span class="intent__name"><span class="intent__en">' + esc(it.en) + '</span><span class="intent__zh">' + esc(it.label) + '</span></span>' +
        '<span class="intent__desc">' + esc(it.desc) + '</span>' +
        '<span class="intent__count"><b>' + it.count + '</b><small>件可線上觀看</small></span>' +
        '<span class="intent__arrow" aria-hidden="true">→</span>' +
        '<span class="intent__thumbs" aria-hidden="true">' + thumbs + '</span>' +
        '<span class="intent__fill" aria-hidden="true"></span>' +
        '</a></li>';
    }).join('');

    $('#quickLinks').innerHTML =
      '<span class="quick__label">或直接前往</span>' +
      '<button type="button" class="quick__a" data-reel-open data-magnetic><i>▶</i>Showreel</button>' +
      '<a class="quick__a" href="comp.html" target="_blank" rel="noopener" data-magnetic>Comp Card<i>↗</i></a>' +
      '<a class="quick__a" href="#about" data-magnetic>個人資料</a>' +
      '<a class="quick__a" href="#contact" data-magnetic>聯絡合作</a>';

    if (!env.fine) return;
    const peek = makePeek($('#intentPeek'));
    const shots = {};
    L.intents.forEach((it) => (shots[it.id] = intentShots(it, true)));
    let cur = null;
    list.addEventListener('pointerover', (e) => {
      const a = e.target.closest('.intent__a');
      if (!a || a.dataset.intent === cur) return;
      cur = a.dataset.intent;
      peek.show(shots[cur]);
    });
    list.addEventListener('pointerleave', () => {
      cur = null;
      peek.hide();
    });
  });

  // ================================================================== SHOWREEL
  App.modules.push(function reel() {
    const order = ['eva_skyshop', 'movefree', 'uniqlo', 'hot', 'px_hotpot', 'judicial', 'mv_michael'].map((k) => WORK[k]).filter((w) => w && (w.hd || w.loop));
    const stage = $('#reelStage'), frame = $('.reel__frame', stage);
    const vids = $$('.reel__v', stage), bar = $('.reel__bar i', stage);
    const brand = $('.reel__brand', stage), title = $('.reel__title', stage), cap = $('.reel__caption', stage);
    const SEG = 4500;
    let idx = 0, act = 0, t0 = 0, inView = false, started = false;

    const srcOf = (w) => w.hd || w.loop;
    const setCaption = (w) => {
      cap.classList.remove('is-in');
      setTimeout(() => {
        brand.textContent = w.brand;
        title.textContent = w.title;
        cap.classList.add('is-in');
      }, 260);
    };
    vids.forEach((v, i) => {
      if (order[i]) v.poster = order[i].poster ? order[i].poster + '-960.webp' : '';
    });
    const prime = (v, w) => {
      if (v.dataset.k === w.key) return;
      v.dataset.k = w.key;
      v.src = srcOf(w);
      v.preload = 'auto';
      v.load();
    };
    function begin() {
      started = true;
      prime(vids[0], order[0]);
      vids[0].play().catch(() => {});
      setCaption(order[0]);
      prime(vids[1], order[1 % order.length]);
      t0 = performance.now();
    }
    function next() {
      idx = (idx + 1) % order.length;
      const nv = vids[1 - act], ov = vids[act];
      prime(nv, order[idx]);
      try { nv.currentTime = 0; } catch (err) { /* not loaded yet */ }
      nv.play().catch(() => {});
      nv.classList.add('is-on');
      ov.classList.remove('is-on');
      act = 1 - act;
      setCaption(order[idx]);
      setTimeout(() => {
        ov.pause();
        prime(ov, order[(idx + 1) % order.length]);
      }, 900);
      t0 = performance.now();
    }

    if (env.reduced) {
      setCaption(order[0]);
      stage.classList.add('is-static');
    } else {
      new IntersectionObserver((es) => {
        inView = es[0].isIntersecting;
        if (inView && !started) begin();
        else if (inView) {
          vids[act].play().catch(() => {});
          t0 = performance.now() - (parseFloat(bar.dataset.p || 0) * SEG);
        } else vids.forEach((v) => v.pause());
      }, { threshold: 0.25 }).observe(stage);
    }

    App.loop((dt, now) => {
      const r = stage.getBoundingClientRect();
      const vh = window.innerHeight;
      if (r.bottom < 0 || r.top > vh) return;
      if (!env.reduced) {
        const e = ease.outCubic(clamp((vh - r.top) / (vh * 0.85), 0, 1));
        frame.style.transform = 'scale(' + (0.84 + 0.16 * e).toFixed(4) + ')';
        frame.style.borderRadius = (28 * (1 - e)).toFixed(1) + 'px';
      }
      if (!inView || !started) return;
      const p = clamp((now - t0) / SEG, 0, 1);
      bar.dataset.p = p;
      bar.style.transform = 'scaleX(' + p.toFixed(4) + ')';
      if (p >= 1) next();
    });

    // other reels + playlists
    const reels = SITE.reels.map((r) =>
      '<button type="button" class="reel-chip" data-yt="' + r.yt + '" data-title="' + esc(r.label) + '">' +
      '<span class="reel-chip__thumb"><img src="' + M.ytThumb(r.yt, 'mqdefault') + '" alt="" loading="lazy"></span>' +
      '<span class="reel-chip__txt"><b>' + esc(r.label) + '</b><small>' + fmt.dur(r.dur) + '</small></span></button>').join('');
    const pls = Object.values(SITE.playlists).map((p) =>
      '<a class="reel-pl" href="' + App.yt.playlist(p.id) + '" target="_blank" rel="noopener">' + esc(p.label) + '<span>YouTube 播放清單 ↗</span></a>').join('');
    $('#reelMore').innerHTML = '<div class="reel__chips">' + reels + '</div><div class="reel__pls">' + pls + '</div>';
    $('#reelMore').addEventListener('click', (e) => {
      const b = e.target.closest('[data-yt]');
      if (b) App.openVideo(b.dataset.yt, { title: b.dataset.title, thumb: 'hqdefault' });
    });
  });

  // ================================================================== FEATURED
  App.modules.push(function featured() {
    const sec = $('#featured'), track = $('#featTrack'), vp = $('#featViewport');
    const list = WORKS.filter((w) => w.feat).sort((a, b) => a.feat - b.feat);
    App.featList = list.map((w) => w.key);
    $('#featTotal').textContent = pad(list.length);

    track.innerHTML = list.map((w, i) => {
      const tall = i % 2 === 1;
      const views = w.views >= 1e5 ? '<p class="fcard__views">YouTube ' + fmt.views(w.views) + '次觀看</p>' : '';
      const celeb = w.celeb ? '<span class="fcard__celeb">' + esc(w.celeb) + ' 手部替身</span>' : '';
      return '<a class="fcard ' + (tall ? 'fcard--tall' : 'fcard--wide') + '" href="#work/' + w.key + '" data-hover-host data-cursor="觀看" style="--i:' + i + '">' +
        '<div class="fcard__media"><div class="fcard__inner">' + M.still(w, { sizes: tall ? '30vw' : '50vw' }) + '</div>' + celeb + '</div>' +
        '<div class="fcard__info"><span class="fcard__no">' + pad(i + 1) + '</span>' +
        '<div><p class="fcard__brand">' + esc(w.brand) + '</p><h3 class="fcard__title">' + esc(w.title) + '</h3>' +
        '<p class="fcard__meta">' + esc(metaText(w)) + '</p>' + views + '</div></div></a>';
    }).join('') + '<a class="fcard fcard--end" href="#works"><span class="fcard__end-k">Archive</span><span class="fcard__end-t">看全部 ' + SITE.stats.works + ' 件作品</span><span class="fcard__end-a">→</span></a>';

    const cards = $$('.fcard', track);
    cards.forEach((c, i) => {
      const w = list[i];
      if (!w) return;
      const box = $('.fcard__inner', c);
      if (w.loop) App.loopOn(box, w.loop);
      else App.ytPreviewOn(box, w);
    });

    const now = $('#featNow'), bar = $('#featBar');
    let pinned = false, dist = 0, top = 0, x = 0, skew = 0, lastIdx = -1;
    let geo = [];
    const FACTOR = 0.62;
    App.onLayout(() => {
      pinned = env.fine && window.innerWidth >= 900 && !env.reduced;
      sec.classList.toggle('is-pinned', pinned);
      if (pinned) {
        const tw = track.scrollWidth, vw = vp.clientWidth;
        dist = Math.max(0, tw - vw);
        sec.style.height = Math.round(dist * FACTOR + window.innerHeight) + 'px';
        top = offsetTop(sec);
        geo = cards.map((c) => [c.offsetLeft, c.offsetWidth, $('.fcard__inner', c)]).filter((g) => g[2]);
      } else {
        sec.style.height = '';
        track.style.transform = '';
      }
    });
    const setIdx = (i) => {
      if (i === lastIdx) return;
      lastIdx = i;
      now.textContent = pad(Math.min(list.length, i + 1));
    };
    vp.addEventListener('scroll', () => {
      if (pinned) return;
      const max = vp.scrollWidth - vp.clientWidth;
      const p = max > 0 ? vp.scrollLeft / max : 0;
      bar.style.transform = 'scaleX(' + p.toFixed(4) + ')';
      setIdx(Math.round(p * (list.length - 1)));
    }, { passive: true });

    App.loop((dt) => {
      if (!pinned) return;
      const y = App.scroll.y, vh = window.innerHeight;
      if (y + vh < top - 200 || y > top + dist * FACTOR + vh + 200) return;
      const p = clamp((y - top) / Math.max(1, dist * FACTOR), 0, 1);
      x = lerp(x, -p * dist, 1 - Math.pow(0.86, dt));
      skew = lerp(skew, clamp(App.scroll.v * -0.045, -5, 5), 0.1);
      track.style.transform = 'translate3d(' + x.toFixed(2) + 'px,0,0) skewX(' + skew.toFixed(3) + 'deg)';
      bar.style.transform = 'scaleX(' + p.toFixed(4) + ')';
      setIdx(Math.round(p * (list.length - 1)));
      const vw = vp.clientWidth;
      for (const [left, w, inner] of geo) {
        const c = left + x + w / 2 - vw / 2;
        if (Math.abs(c) > vw * 1.2) continue;
        const s = clamp(c * -0.06, -w * 0.075, w * 0.075);
        inner.style.transform = 'translate3d(' + s.toFixed(1) + 'px,0,0) scale(1.18)';
      }
    });
  });

  // ================================================================== BRAND MARQUEE
  App.modules.push(function marquee() {
    const seen = new Map();
    WORKS.slice().sort((a, b) => (a.feat || 999) - (b.feat || 999) || (b.views || 0) - (a.views || 0))
      .forEach((w) => { if (!seen.has(w.brand)) seen.set(w.brand, w); });
    const brands = Array.from(seen.keys());
    $('#brandCount').textContent = SITE.stats.brands;
    const rows = $$('.marquee__row');
    const halves = [brands.filter((_, i) => i % 2 === 0), brands.filter((_, i) => i % 2 === 1)];
    const st = rows.map((row, r) => {
      const inner = $('.marquee__inner', row);
      const items = halves[r].map((b) => '<a href="#works?q=' + encodeURIComponent(b) + '">' + esc(b) + '</a><i aria-hidden="true">✦</i>').join('');
      inner.innerHTML = '<div class="marquee__set">' + items + '</div><div class="marquee__set" aria-hidden="true">' + items + '</div>';
      $$('.marquee__set:last-child a', inner).forEach((a) => (a.tabIndex = -1));
      return { inner, dir: parseFloat(row.dataset.dir) || 1, x: 0, w: 0, hover: false };
    });
    st.forEach((s) => {
      s.inner.addEventListener('pointerenter', () => (s.hover = true));
      s.inner.addEventListener('pointerleave', () => (s.hover = false));
    });
    App.onLayout(() => st.forEach((s) => (s.w = s.inner.firstElementChild.offsetWidth)));
    let inView = false, speed = 1;
    new IntersectionObserver((es) => (inView = es[0].isIntersecting)).observe($('#brands'));
    App.loop((dt) => {
      if (!inView || env.reduced) return;
      speed = lerp(speed, 1 + Math.min(14, Math.abs(App.scroll.v) * 0.25), 0.08);
      st.forEach((s) => {
        if (!s.w) return;
        const sp = (s.hover ? 0.15 : 1) * speed * 0.7 * dt * s.dir * App.scroll.dir;
        s.x = (((s.x - sp) % s.w) - s.w) % s.w;
        s.inner.style.transform = 'translate3d(' + s.x.toFixed(2) + 'px,0,0)';
      });
    });
  });

  // ================================================================== ROLES
  const ROLE_EN = {
    mom: 'Wife & Mother', ol: 'Urban Professional', cabin: 'Flight Attendant', pro: 'Specialist',
    sport: 'Sport & Motion', period: 'Period', special: 'Character',
  };
  const ROLE_SET = { mom: 'still', ol: 'still', cabin: 'still', pro: 'still', sport: 'sport', period: 'qipao', special: 'character' };

  App.modules.push(function roles() {
    const ids = Object.keys(L.roles);
    const byRole = {};
    ids.forEach((id) => (byRole[id] = WORKS.filter((w) => w.roles.includes(id))
      .sort((a, b) => (a.feat || 999) - (b.feat || 999) || (b.views || 0) - (a.views || 0))));

    $('#roleIndex').innerHTML = '<ol>' + ids.map((id, i) =>
      '<li><a href="#roles=' + id + '" data-role="' + id + '"><span class="ri__no">' + pad(i + 1) + '</span>' +
      '<span class="ri__zh">' + esc(L.roles[id]) + '</span><span class="ri__n">' + byRole[id].length + '</span></a></li>').join('') + '</ol>';

    $('#rolePanels').innerHTML = ids.map((id, i) => {
      const works = byRole[id];
      const imgs = (SITE.roleImages[id] || []).filter((s) => IMG[s]).slice(0, 2);
      const figs = imgs.map((s, k) =>
        '<figure class="role__fig role__fig--' + (k ? 'b' : 'a') + (IMG[s].w > IMG[s].h ? ' is-land' : '') + '" data-speed="' + (k ? '-0.05' : '0.05') + '" data-reveal>' +
        M.img(s, { cls: 'fill', gl: true, sizes: k ? '20vw' : '34vw' }) + '</figure>').join('');
      const seen = new Set();
      const chips = works.filter((w) => !seen.has(w.brand) && seen.add(w.brand)).slice(0, 8).map((w) =>
        '<li><a href="#work/' + w.key + '"' + (w.live ? ' class="is-live"' : '') + '>' + esc(w.brand) + '</a></li>').join('');
      const set = ROLE_SET[id];
      const setCount = App.data.IMAGES.filter((im) => im.set === set).length;
      return '<article class="role' + (imgs.length < 2 ? ' role--single' : '') + '" id="role-' + id + '" data-role="' + id + '">' +
        '<div class="role__media">' + figs + '</div>' +
        '<div class="role__body" data-reveal>' +
        '<p class="role__no">' + pad(i + 1) + ' / ' + pad(ids.length) + '</p>' +
        '<h3 class="role__name"><span class="role__en">' + ROLE_EN[id] + '</span><span class="role__zh">' + esc(L.roles[id]) + '</span></h3>' +
        '<p class="role__count"><b>' + works.length + '</b> 件作品</p>' +
        '<ul class="role__brands">' + chips + '</ul>' +
        '<div class="role__links"><a class="btn btn--ink" href="#works?role=' + id + '" data-magnetic>看 ' + works.length + ' 件作品<span class="btn__arrow">→</span></a>' +
        '<a class="link-arrow" href="#gallery=' + set + '">' + esc(L.sets[set]) + '（' + setCount + '）<span>→</span></a></div>' +
        '</div></article>';
    }).join('');
    App.parallax($('#rolePanels'));
    App.gl.scan($('#rolePanels'));

    const links = $$('#roleIndex a');
    const panels = $$('.role');
    let tops = [], act = -1;
    App.onLayout(() => (tops = panels.map((p) => offsetTop(p))));
    App.loop(() => {
      const mid = App.scroll.y + window.innerHeight * 0.5;
      let i = -1;
      tops.forEach((t, k) => { if (mid >= t) i = k; });
      if (i === act) return;
      if (act >= 0) links[act].classList.remove('is-active');
      if (i >= 0) links[i].classList.add('is-active');
      act = i;
    });

    App.route(/^roles=(\w+)$/, (m, opts) => {
      const el = $('#role-' + m[1]);
      App.scrollTo(el || '#roles', { offset: el ? -90 : 0, immediate: opts.initial });
    });
  });

  // ================================================================== HANDS
  App.modules.push(function hands() {
    const handCount = SITE.stats.byType.hand;
    const handImgs = App.data.IMAGES.filter((i) => i.set === 'hand');
    const celebs = SITE.celebs;

    $('#handsLead').innerHTML =
      '<figure class="hands__fig" data-reveal data-speed="0.04">' + M.img(SITE.picks.handLead, { cls: 'fill', gl: true, sizes: '45vw' }) + '</figure>' +
      '<div class="hands__facts">' +
      '<div class="hands__stats"><p><b data-count="' + handCount + '">' + handCount + '</b><span>件手部作品</span></p>' +
      '<p><b data-count="' + celebs.length + '">' + celebs.length + '</b><span>位藝人手部替身</span></p></div>' +
      '<p class="hands__k">曾擔任手部替身的藝人</p>' +
      '<ul class="celebs">' + celebs.map((c) => {
        const href = c.works.length === 1 ? '#work/' + c.works[0] : '#works?q=' + encodeURIComponent(c.name);
        return '<li><a href="' + href + '" data-celeb="' + esc(c.name) + '">' + esc(c.name) + '<sup>' + c.works.length + '</sup></a></li>';
      }).join('') + '</ul>' +
      '<p class="hands__note">滑過名字預覽作品，點擊查看。</p></div>';

    const TILES = [
      ['img', 'h-emerald', 'tall'], ['loop', 'rinnai', 'wide'], ['img', 'h-sg-1', ''], ['img', 'h-oil', ''],
      ['loop', 'esteelauder', 'big'], ['img', 'h-diamond-2', 'tall'], ['img', 'h-jy-ear', ''], ['loop', 'katina', 'wide'],
      ['img', 'h-nivea-portrait', 'tall'], ['img', 'h-lbion', ''], ['loop', 'media_petal', ''], ['img', 'h-711-tea-1', ''],
      ['loop', 'biore_cleanse', 'wide'], ['img', 'h-bosch-1', ''],
    ].filter(([k, id]) => (k === 'img' ? IMG[id] : WORK[id] && WORK[id].loop));
    const slugs = TILES.filter((t) => t[0] === 'img').map((t) => t[1]);

    $('#handsBento').innerHTML = TILES.map(([kind, id, size], i) => {
      const cls = 'tile tile--' + kind + (size ? ' tile--' + size : '');
      if (kind === 'img') {
        return '<button type="button" class="' + cls + '" data-lb="' + slugs.indexOf(id) + '" data-reveal data-cursor="放大" style="--i:' + i + '">' +
          M.img(id, { cls: 'fill', gl: true, sizes: size === 'big' ? '50vw' : '25vw' }) + '</button>';
      }
      const w = WORK[id];
      return '<a class="' + cls + '" href="#work/' + w.key + '" data-reveal data-cursor="觀看" style="--i:' + i + '">' +
        '<span class="tile__box">' + M.still(w, { sizes: '40vw' }) + '</span>' +
        '<span class="tile__cap"><b>' + esc(w.brand) + '</b>' + (w.celeb ? '<small>' + esc(w.celeb) + ' 手部替身</small>' : '<small>' + esc(w.title) + '</small>') + '</span></a>';
    }).join('');
    $$('#handsBento .tile--loop').forEach((a) => {
      const w = WORK[a.getAttribute('href').split('/')[1]];
      App.loopOn($('.tile__box', a), w.loop, 'view');
    });
    App.gl.scan($('#hands'));
    App.parallax($('#hands'));
    $('#handsBento').addEventListener('click', (e) => {
      const b = e.target.closest('[data-lb]');
      if (b) App.lightbox.open(slugs, parseInt(b.dataset.lb, 10), $('img', b));
    });

    $('#handsCta').innerHTML =
      '<a class="btn btn--light" href="#gallery=hand" data-magnetic>看全部手模平面（' + handImgs.length + '）<span class="btn__arrow">→</span></a>' +
      '<a class="btn btn--ghost-light" href="#works?type=hand" data-magnetic>篩選手部作品（' + handCount + '）<span class="btn__arrow">→</span></a>' +
      '<a class="link-arrow link-arrow--light" href="' + App.yt.playlist(SITE.playlists.hand.id) + '" target="_blank" rel="noopener">' + esc(SITE.playlists.hand.label) + '<span>↗</span></a>';

    const statEls = $$('#handsLead [data-count]');
    App.onceVisible($('#handsLead'), () => statEls.forEach((b) => App.countUp(b, parseInt(b.dataset.count, 10), 1400)));

    if (!env.fine) return;
    const peek = makePeek($('#celebPeek'));
    const shotOf = {};
    celebs.forEach((c) => {
      shotOf[c.name] = c.works.map((k) => WORK[k] && M.shot(WORK[k], true)).filter(Boolean);
    });
    const ul = $('#handsLead .celebs');
    let cur = null;
    ul.addEventListener('pointerover', (e) => {
      const a = e.target.closest('[data-celeb]');
      if (!a || a.dataset.celeb === cur) return;
      cur = a.dataset.celeb;
      if (shotOf[cur].length) peek.show(shotOf[cur]);
      else peek.hide();
    });
    ul.addEventListener('pointerleave', () => {
      cur = null;
      peek.hide();
    });
  });
})();
