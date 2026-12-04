/* Works archive (filters kept in the URL hash) and the work detail modal. */
(function () {
  'use strict';

  const App = window.App;
  const { $, $$, esc, pad, env, fmt } = App;
  const M = App.media;
  const { SITE, LABELS: L, WORKS, IMG, WORK } = App.data;
  const PAGE = 24;

  // ------------------------------------------------------------------ state
  const blank = () => ({ type: [], ind: '', role: '', year: '', q: '', video: false, view: 'grid', sort: 'pick' });
  let S = blank();
  let shown = 0, result = [];

  const lower = (s) => String(s || '').toLowerCase();
  const HAY = {};
  WORKS.forEach((w) => {
    HAY[w.key] = lower([w.brand, w.title, w.celeb, w.cast, w.year, w.note,
      w.types.map((t) => L.types[t]).join(' '), L.ind[w.ind], w.roles.map((r) => L.roles[r]).join(' ')].join(' '));
  });

  function match(w, s, skip) {
    if (skip !== 'type' && s.type.length && !w.types.some((t) => s.type.includes(t))) return false;
    if (skip !== 'ind' && s.ind && w.ind !== s.ind) return false;
    if (skip !== 'role' && s.role && !w.roles.includes(s.role)) return false;
    if (skip !== 'year' && s.year && (s.year === 'none' ? !!w.year : String(w.year) !== s.year)) return false;
    if (skip !== 'video' && s.video && !w.live) return false;
    if (s.q) {
      const words = lower(s.q).split(/\s+/).filter(Boolean);
      if (!words.every((q) => HAY[w.key].includes(q))) return false;
    }
    return true;
  }
  const byNew = (a, b) => (b.year || 0) - (a.year || 0) || (a.feat || 999) - (b.feat || 999) || (b.live - a.live) || (b.views || 0) - (a.views || 0);
  const byViews = (a, b) => (b.views || 0) - (a.views || 0) || byNew(a, b);
  // default: works with a picture first, so the grid opens on stills rather than text cards
  const byPick = (a, b) => M.hasStill(b) - M.hasStill(a) || byNew(a, b);
  const SORTS = { pick: byPick, new: byNew, views: byViews };

  function toQuery(s) {
    const p = [];
    if (s.type.length) p.push('type=' + s.type.join(','));
    if (s.ind) p.push('ind=' + s.ind);
    if (s.role) p.push('role=' + s.role);
    if (s.year) p.push('year=' + s.year);
    if (s.q) p.push('q=' + encodeURIComponent(s.q));
    if (s.video) p.push('video=1');
    if (s.view !== 'grid') p.push('view=' + s.view);
    if (s.sort !== 'pick') p.push('sort=' + s.sort);
    return p.length ? 'works?' + p.join('&') : 'works';
  }
  function fromQuery(q) {
    const s = blank();
    new URLSearchParams(q || '').forEach((v, k) => {
      if (k === 'type') s.type = v.split(',').filter((t) => L.types[t]);
      else if (k === 'ind' && L.ind[v]) s.ind = v;
      else if (k === 'role' && L.roles[v]) s.role = v;
      else if (k === 'year') s.year = v;
      else if (k === 'q') s.q = v.trim();
      else if (k === 'video') s.video = v === '1';
      else if (k === 'view' && (v === 'list' || v === 'grid')) s.view = v;
      else if (k === 'sort' && Object.prototype.hasOwnProperty.call(SORTS, v)) s.sort = v;
    });
    return s;
  }

  // ------------------------------------------------------------------ cards
  const typeText = (w) => w.types.map((t) => L.types[t]).join('・');
  function card(w, i) {
    const has = M.hasStill(w);
    const media = has ? M.still(w, { sizes: '(max-width: 767px) 50vw, 25vw' }) :
      '<span class="ph"><span class="ph__k">' + esc(typeText(w)) + '</span><span class="ph__b">' + esc(w.brand) + '</span></span>';
    const tags = [];
    if (w.roles.length) tags.push(w.roles.map((r) => L.roles[r]).join('・'));
    if (w.celeb) tags.push(w.celeb + ' 手部替身');
    if (w.cast) tags.push('合作 ' + w.cast);
    return '<a class="wcard" href="#work/' + w.key + '" data-hover-host data-reveal style="--i:' + (i % PAGE) + '">' +
      '<span class="wcard__media">' + media + (w.live ? '<span class="wcard__play" aria-label="可線上觀看">▶</span>' : '') +
      (w.dur ? '<span class="wcard__dur">' + fmt.dur(w.dur) + '</span>' : '') + '</span>' +
      '<span class="wcard__body"><span class="wcard__meta"><span>' + (w.year || '年份未標') + '</span><span>' + esc(typeText(w)) + '</span></span>' +
      '<span class="wcard__brand">' + esc(w.brand) + '</span><span class="wcard__title">' + esc(w.title) + '</span>' +
      (tags.length ? '<span class="wcard__tags">' + esc(tags.join(' · ')) + '</span>' : '') + '</span></a>';
  }
  function row(w, i) {
    return '<a class="wrow" href="#work/' + w.key + '" data-reveal style="--i:' + (i % PAGE) + '">' +
      '<span class="wrow__year">' + (w.year || '—') + '</span>' +
      '<span class="wrow__brand">' + esc(w.brand) + '</span>' +
      '<span class="wrow__title">' + esc(w.title) + (w.celeb ? '<small>' + esc(w.celeb) + ' 手部替身</small>' : '') + '</span>' +
      '<span class="wrow__type">' + esc(typeText(w)) + '</span>' +
      '<span class="wrow__role">' + esc(w.roles.map((r) => L.roles[r]).join('・')) + '</span>' +
      '<span class="wrow__play">' + (w.live ? '▶ 觀看' : '') + '</span></a>';
  }
  function bindMedia(scope) {
    $$('.wcard', scope).forEach((a) => {
      if (a.__b) return;
      a.__b = 1;
      const w = WORK[a.getAttribute('href').slice(6)];
      const box = $('.wcard__media', a);
      if (w.loop) App.loopOn(box, w.loop);
      else if (w.live) App.ytPreviewOn(box, w);
    });
  }

  // ------------------------------------------------------------------ library
  App.modules.push(function library() {
    const elF = $('#filters'), elBar = $('#libBar'), grid = $('#libGrid'), more = $('#libMore');
    const years = Array.from(new Set(WORKS.map((w) => w.year).filter(Boolean))).sort((a, b) => b - a);
    const noYear = WORKS.filter((w) => !w.year).length;

    elF.innerHTML =
      '<div class="filters__types" role="group" aria-label="作品類型" data-native-scroll id="fType"></div>' +
      '<div class="filters__row">' +
      '<label class="field"><span>產業</span><select id="fInd"></select></label>' +
      '<label class="field"><span>角色</span><select id="fRole"></select></label>' +
      '<label class="field"><span>年份</span><select id="fYear"></select></label>' +
      '<label class="field field--search"><span>搜尋</span><input id="fQ" type="search" placeholder="品牌、作品、藝人…" autocomplete="off"></label>' +
      '<label class="toggle"><input type="checkbox" id="fVideo"><span class="toggle__ui"></span><span>只看可線上觀看</span></label>' +
      '</div>';
    const fType = $('#fType'), fInd = $('#fInd'), fRole = $('#fRole'), fYear = $('#fYear'), fQ = $('#fQ'), fVideo = $('#fVideo');

    function counts(dim, keyOf) {
      const c = {};
      WORKS.forEach((w) => {
        if (!match(w, S, dim)) return;
        [].concat(keyOf(w)).forEach((k) => (c[k] = (c[k] || 0) + 1));
      });
      return c;
    }
    function opts(sel, all, entries, value) {
      sel.innerHTML = '<option value="">' + all + '</option>' + entries.map(([v, label, n]) =>
        '<option value="' + v + '"' + (n ? '' : ' disabled') + '>' + esc(label) + '（' + (n || 0) + '）</option>').join('');
      sel.value = value;
      sel.closest('.field').classList.toggle('is-set', !!value);
    }
    function renderFilters() {
      const ct = counts('type', (w) => w.types);
      const allN = WORKS.filter((w) => match(w, S, 'type')).length;
      fType.innerHTML = '<button type="button" class="chip' + (S.type.length ? '' : ' is-on') + '" data-type="">全部<sup>' + allN + '</sup></button>' +
        Object.keys(L.types).map((t) => '<button type="button" class="chip' + (S.type.includes(t) ? ' is-on' : '') + '" data-type="' + t + '" aria-pressed="' + S.type.includes(t) + '"' +
          (ct[t] ? '' : ' disabled') + '>' + esc(L.types[t]) + '<sup>' + (ct[t] || 0) + '</sup></button>').join('');
      const ci = counts('ind', (w) => w.ind);
      opts(fInd, '全部產業', Object.keys(L.ind).map((k) => [k, L.ind[k], ci[k]]), S.ind);
      const cr = counts('role', (w) => w.roles);
      opts(fRole, '全部角色', Object.keys(L.roles).map((k) => [k, L.roles[k], cr[k]]), S.role);
      const cy = counts('year', (w) => w.year || 'none');
      opts(fYear, '全部年份', years.map((y) => [String(y), String(y), cy[y]]).concat(noYear ? [['none', '未標年份', cy.none]] : []), S.year);
      if (document.activeElement !== fQ) fQ.value = S.q;
      fVideo.checked = S.video;
    }

    function renderBar() {
      const live = result.filter((w) => w.live).length;
      const act = [];
      S.type.forEach((t) => act.push(['type', t, L.types[t]]));
      if (S.ind) act.push(['ind', S.ind, L.ind[S.ind]]);
      if (S.role) act.push(['role', S.role, L.roles[S.role]]);
      if (S.year) act.push(['year', S.year, S.year === 'none' ? '未標年份' : S.year + ' 年']);
      if (S.q) act.push(['q', S.q, '「' + S.q + '」']);
      if (S.video) act.push(['video', '1', '可線上觀看']);
      elBar.innerHTML =
        '<p class="lib-bar__n"><b>' + result.length + '</b> 件作品<span>其中 ' + live + ' 件可線上觀看</span></p>' +
        '<div class="lib-bar__act">' + act.map(([k, v, label]) =>
          '<button type="button" class="tag" data-rm="' + k + '" data-v="' + esc(v) + '" aria-label="移除篩選 ' + esc(label) + '">' + esc(label) + '<i>×</i></button>').join('') +
        (act.length ? '<button type="button" class="lib-bar__reset" data-reset>清除全部</button>' : '') + '</div>' +
        '<div class="lib-bar__tools">' +
        '<div class="seg" role="group" aria-label="排序"><button type="button" data-sort="pick" class="' + (S.sort === 'pick' ? 'is-on' : '') + '">精選</button>' +
        '<button type="button" data-sort="new" class="' + (S.sort === 'new' ? 'is-on' : '') + '">最新</button>' +
        '<button type="button" data-sort="views" class="' + (S.sort === 'views' ? 'is-on' : '') + '">觀看數</button></div>' +
        '<div class="seg" role="group" aria-label="檢視方式"><button type="button" data-view="grid" class="' + (S.view === 'grid' ? 'is-on' : '') + '" aria-label="卡片檢視">▦</button>' +
        '<button type="button" data-view="list" class="' + (S.view === 'list' ? 'is-on' : '') + '" aria-label="清單檢視">☰</button></div></div>';
    }

    function renderGrid(reset) {
      if (reset) {
        shown = 0;
        grid.innerHTML = '';
        grid.className = 'library__grid is-' + S.view;
        if (S.view === 'list') grid.innerHTML = '<div class="wrow wrow--head" aria-hidden="true"><span>年份</span><span>品牌</span><span>作品</span><span>類型</span><span>角色</span><span></span></div>';
      }
      if (!result.length) {
        grid.innerHTML = '<div class="library__empty"><p>沒有符合條件的作品。</p><button type="button" class="btn btn--ink" data-reset>清除篩選</button></div>';
        more.innerHTML = '';
        return;
      }
      const next = result.slice(shown, shown + PAGE);
      grid.insertAdjacentHTML('beforeend', next.map((w, i) => (S.view === 'list' ? row : card)(w, shown + i)).join(''));
      shown += next.length;
      bindMedia(grid);
      App.reveal(grid);
      const left = result.length - shown;
      more.innerHTML = left > 0 ? '<button type="button" class="btn btn--ghost" data-more>顯示更多<small>還有 ' + left + ' 件</small></button>' : '';
      App.relayout();
    }

    function apply(o = {}) {
      result = WORKS.filter((w) => match(w, S)).sort(SORTS[S.sort]);
      App.workList = result.map((w) => w.key);
      renderFilters();
      renderBar();
      renderGrid(true);
      if (o.hash !== false) {
        const h = toQuery(S);
        if (App.hash() !== h && !App.modal.isOpen) history.replaceState(null, '', '#' + h);
      }
    }
    const set = (patch) => {
      S = Object.assign({}, S, patch);
      apply();
    };

    elF.addEventListener('click', (e) => {
      const b = e.target.closest('[data-type]');
      if (!b) return;
      const t = b.dataset.type;
      if (!t) return set({ type: [] });
      set({ type: S.type.includes(t) ? S.type.filter((x) => x !== t) : S.type.concat(t) });
    });
    fInd.addEventListener('change', () => set({ ind: fInd.value }));
    fRole.addEventListener('change', () => set({ role: fRole.value }));
    fYear.addEventListener('change', () => set({ year: fYear.value }));
    fVideo.addEventListener('change', () => set({ video: fVideo.checked }));
    let qt = 0;
    fQ.addEventListener('input', () => {
      clearTimeout(qt);
      qt = setTimeout(() => set({ q: fQ.value.trim() }), 220);
    });
    fQ.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        clearTimeout(qt);
        set({ q: fQ.value.trim() });
        fQ.blur();
      }
    });
    const section = $('#works');
    section.addEventListener('click', (e) => {
      const t = e.target;
      const rm = t.closest('[data-rm]');
      if (rm) {
        const k = rm.dataset.rm, v = rm.dataset.v;
        if (k === 'type') return set({ type: S.type.filter((x) => x !== v) });
        return set({ [k]: k === 'video' ? false : '' });
      }
      if (t.closest('[data-reset]')) {
        fQ.value = '';
        return set(Object.assign(blank(), { view: S.view, sort: S.sort }));
      }
      const so = t.closest('[data-sort]');
      if (so) return set({ sort: so.dataset.sort });
      const vw = t.closest('[data-view]');
      if (vw) return set({ view: vw.dataset.view });
      if (t.closest('[data-more]')) renderGrid(false);
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver((es) => {
        if (es[0].isIntersecting && shown < result.length && shown >= PAGE && shown < PAGE * 4) renderGrid(false);
      }, { rootMargin: '0px 0px 400px 0px' }).observe(more);
    }

    App.route(/^works(?:\?(.*))?$/, (m, opts) => {
      if (m[1] != null) {
        S = Object.assign(fromQuery(m[1]), m[1].includes('view=') ? {} : { view: S.view });
        apply({ hash: false });
      }
      App.scrollTo('#works', { offset: -20, immediate: opts.initial });
    });
    apply({ hash: false });
  });

  // ------------------------------------------------------------------ work modal
  let pushed = false;
  function listFor(key) {
    if (App.workList && App.workList.includes(key)) return App.workList;
    if (App.featList && App.featList.includes(key)) return App.featList;
    return WORKS.slice().sort(byNew).map((w) => w.key);
  }
  function player(w, yt) {
    if (yt) return App.yt.frame(yt, yt === w.yt ? w.t : 0, w.brand + ' ' + w.title, yt === w.yt ? w.thumb : 'hqdefault');
    const v = w.hd || w.loop;
    if (v) {
      return '<video src="' + v + '" muted autoplay loop playsinline' + (w.poster ? ' poster="' + w.poster + '-960.webp"' : '') + '></video>' +
        '<p class="player__tag">' + (w.yt && !yt ? '手部片段（無聲），完整影片請在 YouTube 觀看' : '片段預覽（無聲）') + '</p>';
    }
    if (w.images && IMG[w.images[0]]) return '<div class="player__img">' + M.img(w.images[0], { sizes: '70vw', eager: true }) + '</div>';
    return '<div class="player__ph"><span>' + esc(App.text.typeText(w)) + '</span><b>' + esc(w.brand) + '</b><small>' + (w.yt ? '完整影片請在 YouTube 觀看' : '此作品目前沒有公開影片') + '</small></div>';
  }
  function body(w) {
    const facts = [];
    if (w.roles.length) facts.push(['角色', w.roles.map((r) => L.roles[r]).join('・')]);
    if (w.celeb) facts.push(['手部替身', w.celeb]);
    if (w.cast) facts.push(['合作演員', w.cast]);
    facts.push(['產業', L.ind[w.ind] || '']);
    if (w.dur) facts.push(['片長', fmt.dur(w.dur)]);
    if (w.views) facts.push(['觀看', 'YouTube 觀看 ' + fmt.views(w.views) + ' 次（' + SITE.stats.asOf + '）']);
    if (w.note) facts.push(['備註', w.note]);
    const versions = w.more && M.ytPic(w) ? '<div class="wm__versions" role="group" aria-label="影片版本">' +
      '<button type="button" class="chip is-on" data-v="' + w.yt + '">主要版本</button>' +
      w.more.map(([label, id]) => '<button type="button" class="chip" data-v="' + id + '">' + esc(label) + '</button>').join('') + '</div>' : '';
    const links = [];
    if (w.yt) links.push('<a class="btn btn--ghost" href="' + App.yt.watch(w.yt, w.t) + '" target="_blank" rel="noopener">在 YouTube 開啟<span class="btn__arrow">↗</span></a>');
    // celebrity works are not embedded, so their other cuts become links too
    if (w.yt && !M.ytPic(w)) (w.more || []).forEach(([label, id]) => links.push('<a class="btn btn--ghost" href="' + App.yt.watch(id, 0) +
      '" target="_blank" rel="noopener">' + esc(label) + '（YouTube）<span class="btn__arrow">↗</span></a>'));
    (w.alt || []).forEach(([label, url]) => links.push('<a class="btn btn--ghost" href="' + esc(url) + '" target="_blank" rel="noopener">' + esc(label) + '<span class="btn__arrow">↗</span></a>'));
    links.push('<button type="button" class="btn btn--ghost" data-copy>複製作品連結</button>');
    const imgs = (w.images || []).filter((s) => IMG[s]);
    const gal = imgs.length ? '<div class="wm__imgs"><p class="wm__k">相關平面</p><div>' + imgs.map((s, i) =>
      '<button type="button" data-img="' + i + '">' + M.img(s, { sizes: '160px' }) + '</button>').join('') + '</div></div>' : '';
    return '<div class="wm__body">' +
      '<p class="wm__meta">' + [w.year || '年份未標', App.text.typeText(w)].map(esc).join('<i></i>') + '</p>' +
      '<h2 class="wm__brand">' + esc(w.brand) + '</h2>' +
      '<p class="wm__title">' + esc(w.title) + '</p>' + versions +
      '<dl class="wm__facts">' + facts.map(([k, v]) => '<div><dt>' + k + '</dt><dd>' + esc(v) + '</dd></div>').join('') + '</dl>' +
      gal + '<div class="wm__links">' + links.join('') + '</div></div>';
  }
  function openWork(key) {
    const w = WORK[key];
    if (!w) {
      App.toast('找不到這件作品');
      return false;
    }
    const list = listFor(key);
    const i = list.indexOf(key);
    const prev = WORK[list[(i - 1 + list.length) % list.length]], next = WORK[list[(i + 1) % list.length]];
    const nav = list.length > 1 ? '<nav class="wm__nav" aria-label="上一件、下一件">' +
      '<a href="#work/' + prev.key + '" data-replace data-step="-1"><span>← 上一件</span><b>' + esc(prev.brand) + '</b></a>' +
      '<span class="wm__pos">' + pad(i + 1) + ' / ' + pad(list.length) + '</span>' +
      '<a href="#work/' + next.key + '" data-replace data-step="1"><span>下一件 →</span><b>' + esc(next.brand) + '</b></a></nav>' : '';
    App.modal.open('<article class="wm"><div class="wm__player player">' + player(w, M.ytPic(w)) + '</div>' + body(w) + nav + '</article>', {
      cls: 'modal--work',
      label: w.brand + ' ' + w.title,
      onClose: (o) => {
        if (o.fromRoute) return;
        if (pushed) {
          pushed = false;
          App.skipPop = true;
          history.back();
        } else {
          history.replaceState(null, '', location.pathname + location.search);
        }
      },
    });
    const panel = App.modal.panel;
    panel.onclick = (e) => {
      const v = e.target.closest('[data-v]');
      if (v) {
        $$('[data-v]', panel).forEach((b) => b.classList.toggle('is-on', b === v));
        $('.wm__player', panel).innerHTML = player(w, v.dataset.v);
        return;
      }
      const im = e.target.closest('[data-img]');
      if (im) return App.lightbox.open(w.images.filter((s) => IMG[s]), parseInt(im.dataset.img, 10), $('img', im));
      if (e.target.closest('[data-copy]')) App.copy(location.href, '已複製作品連結');
    };
    return true;
  }
  App.openWork = openWork;

  App.modules.push(function workRoute() {
    App.route(/^work\/(.+)$/, (m, opts) => {
      if (!App.modal.isOpen || !App.modal.panel.querySelector('.wm')) pushed = !opts.initial && !opts.pop;
      openWork(m[1]);
    });
    document.addEventListener('keydown', (e) => {
      if (!App.modal.isOpen || App.lightboxOpen || e.target.closest('input, textarea, select')) return;
      if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
      const a = $('.wm__nav [data-step="' + (e.key === 'ArrowLeft' ? -1 : 1) + '"]', App.modal.panel);
      if (a) a.click();
    });
  });
})();
