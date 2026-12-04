/* Profile, timeline, contact, footer, global handlers, then boot. */
(function () {
  'use strict';

  const App = window.App;
  const { $, $$, esc, env } = App;
  const M = App.media;
  const { SITE, LABELS: L, WORKS, IMG } = App.data;
  const P = SITE.profile || {};
  const ext = (href, text, cls) => '<a class="' + (cls || 'link-arrow') + '" href="' + esc(href) + '" target="_blank" rel="noopener">' + text + '<span>↗</span></a>';
  const chips = (arr) => '<ul class="chips">' + (arr || []).map((t) => '<li>' + esc(t) + '</li>').join('') + '</ul>';

  // ------------------------------------------------------------------ about
  App.modules.push(function about() {
    const el = $('#aboutGrid');
    const figs = (SITE.picks.profile || []).filter((s) => IMG[s]);
    const speeds = [-0.05, 0.07, 0.02];
    const media = figs.map((s, i) =>
      '<figure class="about__fig about__fig--' + 'abc'[i] + '" data-speed="' + speeds[i] + '" data-reveal>' +
      M.img(s, { cls: 'fill', sizes: '(max-width: 899px) 60vw, 26vw', gl: true }) + '</figure>').join('');

    const spec = [['身高', P.height && P.height + ' cm']];
    if (P.showBody) {
      spec.push(['體重', P.weight && P.weight + ' kg'], ['三圍', P.bust && P.bust + ' / ' + P.waist + ' / ' + P.hips + '（吋）'], ['鞋碼', P.shoe]);
    }
    spec.push(['眼睛', P.eyes], ['髮色', P.hair], ['居住', P.base], ['交通', P.drive]);
    const pos = SITE.positioning || {};
    const posCols = [['適合類型', pos.types], ['鏡頭特質', pos.camera], ['可飾演', pos.castAs], ['擅長場景', pos.scenes]].filter((c) => c[1] && c[1].length);

    el.innerHTML =
      '<div class="about__media">' + media + '</div>' +
      '<div class="about__body">' +
      '<header class="sec-head"><p class="eyebrow"><span>08</span>Profile</p>' +
      '<h2 class="sec-title"><span class="split" data-split>個人資料</span></h2></header>' +
      '<p class="about__self" data-reveal>' + (SITE.selfLine || []).map((t) => '<span>' + esc(t) + '</span>').join('') + '</p>' +
      '<div class="about__bio" data-reveal>' + (SITE.bio || []).map((t) => '<p>' + esc(t) + '</p>').join('') + '</div>' +
      '<dl class="spec" data-reveal>' + spec.filter((r) => r[1]).map(([k, v]) =>
        '<div><dt>' + k + '</dt><dd>' + esc(v) + '</dd></div>').join('') + '</dl>' +
      '<div class="about__blocks">' +
      '<section class="ablock" data-reveal><h3>證照</h3>' + chips(P.certs) + (P.certNote ? '<p class="ablock__note">' + esc(P.certNote) + '</p>' : '') + '</section>' +
      '<section class="ablock" data-reveal><h3>學歷</h3><p>' + esc(P.education || '') + '</p></section>' +
      '<section class="ablock" data-reveal><h3>專長</h3>' + chips(SITE.skills) + '</section>' +
      '<section class="ablock" data-reveal><h3>興趣</h3>' + chips(P.hobbies) + '</section>' +
      '</div>' +
      (posCols.length ? '<div class="pos" data-reveal>' + posCols.map(([k, arr]) =>
        '<div class="pos__col"><h3>' + k + '</h3><ul>' + arr.map((t) => '<li>' + esc(t) + '</li>').join('') + '</ul></div>').join('') + '</div>' : '') +
      (SITE.quote ? '<blockquote class="about__quote" data-reveal><p>' + esc(SITE.quote) + '</p></blockquote>' : '') +
      '<div class="about__links" data-reveal>' +
      '<a class="btn btn--ink" href="comp.html" target="_blank" rel="noopener" data-magnetic>Comp Card<span class="btn__arrow">↗</span></a>' +
      (SITE.drive ? ext(SITE.drive, '雲端資料夾（高解析照片）') : '') +
      '<a class="link-arrow" href="#contact">聯絡合作<span>→</span></a></div>' +
      '</div>';
    App.parallax(el);
  });

  // ------------------------------------------------------------------ timeline
  App.modules.push(function timeline() {
    const el = $('#tl');
    const by = {};
    WORKS.forEach((w) => w.year && (by[w.year] = by[w.year] || []).push(w));
    const ms = {};
    (SITE.timeline || []).forEach((t) => (ms[t.year] = (ms[t.year] ? ms[t.year] + '；' : '') + t.text));
    const years = Object.keys(by).map(Number).sort((a, b) => b - a);
    const max = Math.max.apply(null, years.map((y) => by[y].length));
    const rank = (a, b) => (a.feat || 999) - (b.feat || 999) || (b.live - a.live) || (b.views || 0) - (a.views || 0);
    const noYear = WORKS.filter((w) => !w.year).length;

    const rows = years.map((y) => {
      const list = by[y].slice().sort(rank);
      const brands = Array.from(new Set(list.map((w) => w.brand))).slice(0, 4);
      return '<li class="tl__row" data-reveal data-year="' + y + '">' +
        '<button type="button" class="tl__head" aria-expanded="false" aria-controls="tl-' + y + '">' +
        '<span class="tl__year">' + y + '</span>' +
        '<span class="tl__count"><b>' + list.length + '</b> 件<i style="--w:' + (list.length / max).toFixed(3) + '"></i></span>' +
        '<span class="tl__text">' + (ms[y] ? '<span class="tl__ms">' + esc(ms[y]) + '</span>' : '') +
        '<span class="tl__brands">' + brands.map(esc).join(' · ') + '</span></span>' +
        '<span class="tl__plus" aria-hidden="true"></span></button>' +
        '<div class="tl__body" id="tl-' + y + '" role="region" aria-label="' + y + ' 年作品"><div class="tl__inner"></div></div></li>';
    });
    Object.keys(ms).filter((y) => !by[y]).sort().reverse().forEach((y) => {
      rows.push('<li class="tl__row tl__row--ms" data-reveal><div class="tl__head"><span class="tl__year">' + esc(y) + '</span>' +
        '<span class="tl__count"></span><span class="tl__text"><span class="tl__ms">' + esc(ms[y]) + '</span></span></div></li>');
    });
    if (noYear) {
      rows.push('<li class="tl__row tl__row--more" data-reveal><a class="tl__head" href="#works?year=none"><span class="tl__year">—</span>' +
        '<span class="tl__count"><b>' + noYear + '</b> 件</span><span class="tl__text"><span class="tl__brands">另有未標年份的作品</span></span>' +
        '<span class="tl__arrow" aria-hidden="true">→</span></a></li>');
    }
    el.innerHTML = rows.join('');

    function fill(row) {
      const y = row.dataset.year, inner = $('.tl__inner', row);
      if (inner.__f) return;
      inner.__f = 1;
      const list = by[y].slice().sort(rank);
      inner.innerHTML = '<div class="tl__thumbs">' + list.slice(0, 8).map((w) =>
        '<a class="tl__thumb" href="#work/' + w.key + '"><span class="tl__box">' +
        (M.hasStill(w) ? M.still(w, { sizes: '180px' }) : '<span class="ph"><span class="ph__b">' + esc(w.brand) + '</span></span>') +
        (w.live ? '<i class="tl__live">▶</i>' : '') + '</span>' +
        '<span class="tl__cap"><b>' + esc(w.brand) + '</b><small>' + esc(App.text.typeText(w)) + '</small></span></a>').join('') + '</div>' +
        '<a class="link-arrow" href="#works?year=' + y + '">看 ' + y + ' 年全部 ' + list.length + ' 件<span>→</span></a>';
    }
    el.addEventListener('click', (e) => {
      const head = e.target.closest('button.tl__head');
      if (!head) return;
      const row = head.closest('.tl__row');
      const open = !row.classList.contains('is-open');
      if (open) fill(row);
      row.classList.toggle('is-open', open);
      head.setAttribute('aria-expanded', open);
    });
  });

  // ------------------------------------------------------------------ contact
  App.modules.push(function contact() {
    const el = $('#contactInner');
    const c = SITE.contact || {};
    const links = [];
    if (c.instagram) links.push(ext(c.instagram.url, 'Instagram<small>@' + esc(c.instagram.handle) + '</small>', 'contact__link'));
    if (c.facebook) links.push(ext(c.facebook.url, 'Facebook<small>' + esc(c.facebook.label) + '</small>', 'contact__link'));
    links.push(ext('comp.html', 'Comp Card<small>可列印 A4</small>', 'contact__link'));
    if (SITE.drive) links.push(ext(SITE.drive, '雲端資料夾<small>高解析照片</small>', 'contact__link'));
    if (SITE.playlists && SITE.playlists.all) links.push(ext(App.yt.playlist(SITE.playlists.all.id), 'YouTube<small>' + esc(SITE.playlists.all.label) + '</small>', 'contact__link'));
    if (c.agent) links.unshift('<p class="contact__agent">經紀：' + esc(c.agent) + '</p>');

    el.innerHTML =
      '<p class="eyebrow eyebrow--light"><span>10</span>Contact</p>' +
      '<h2 class="contact__title"><span class="contact__l1 split" data-split>Let’s work</span><em class="contact__l2 split" data-split>together</em></h2>' +
      '<p class="contact__lead" data-reveal>' +
        ['合作洽詢・試鏡邀約', (SITE.roles || []).map(esc).join('・</span><span>'), esc(P.base || '台北')]
          .map((s) => '<span>' + s + '</span>').join('｜') + '</p>' +
      (c.email ? '<div class="contact__mail" data-reveal><a class="contact__email" href="mailto:' + esc(c.email) + '" data-cursor="寫信">' + esc(c.email) + '</a>' +
        '<button type="button" class="contact__copy" data-copy-mail>複製信箱</button></div>' : '') +
      '<nav class="contact__links" data-reveal aria-label="其他聯絡方式">' + links.join('') + '</nav>';
    el.addEventListener('click', (e) => {
      if (e.target.closest('[data-copy-mail]')) App.copy(c.email, '已複製信箱');
    });

    const v = $('#contact .contact__bg video');
    if (!v || env.reduced) return;
    new IntersectionObserver((es) => {
      if (es[0].isIntersecting) {
        if (!v.src) v.src = v.dataset.src;
        const p = v.play();
        if (p && p.catch) p.catch(() => {});
      } else v.pause();
    }, { threshold: 0.15 }).observe(v.parentElement);
    v.addEventListener('playing', () => v.parentElement.classList.add('is-on'));
  });

  // ------------------------------------------------------------------ footer
  App.modules.push(function footer() {
    const el = $('#footerInner');
    const year = String(SITE.stats.asOf || '').slice(0, 4) || new Date().getFullYear();
    const nav = [['#reel', 'Showreel'], ['#works', '作品庫'], ['#hands', '手部模特兒'], ['#gallery', '平面作品'], ['#about', '個人資料'], ['#timeline', '年表'], ['#contact', '聯絡合作']];
    el.innerHTML =
      '<div class="footer__brand"><p class="footer__name">Shiny <em>Chiu</em></p><p class="footer__roles">' + [esc(SITE.name)].concat((SITE.roles || []).map(esc)).map((s, i, a) => '<span>' + s + (i === 0 ? '｜' : i < a.length - 1 ? '・' : '') + '</span>').join('') + '</p></div>' +
      '<nav class="footer__nav" aria-label="頁尾導覽">' + nav.map(([h, t]) => '<a href="' + h + '">' + t + '</a>').join('') +
      '<a href="comp.html" target="_blank" rel="noopener">Comp Card ↗</a></nav>' +
      '<div class="footer__meta"><p>© ' + year + ' ' + esc(SITE.name) + ' ' + esc(SITE.nameEn) + '</p>' +
      '<p>作品資料更新至 ' + esc(SITE.stats.asOf) + '・觀看數取自 YouTube</p>' +
      '<a class="footer__top" href="#top">回到頂端<span>↑</span></a></div>' +
      '<p class="footer__credit">' + esc(SITE.credit || '製作者：黃政文') + '</p>';
  });

  // ------------------------------------------------------------------ global handlers
  App.modules.push(function globals() {
    const reel = () => App.openVideo(SITE.reel.yt, { title: 'Showreel 作品精華', thumb: 'maxresdefault' });
    document.addEventListener('click', (e) => {
      if (e.target.closest('[data-reel-open]')) reel();
    });
    document.addEventListener('keydown', (e) => {
      const t = e.target;
      if ((e.key === 'Enter' || e.key === ' ') && t.matches && t.matches('[role="button"][data-reel-open]')) {
        e.preventDefault();
        reel();
      }
    });
  });

  App.start();
})();
