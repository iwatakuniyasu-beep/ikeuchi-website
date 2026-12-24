// 案C「Exhibition」：四季の壁、映像の自動再生、戻ったときに見ていた場所へ
(function () {
  var sec = document.getElementById('aile-top'), wall = sec.querySelector('.wall');
  var rooms = [].slice.call(wall.children), btns = [].slice.call(sec.querySelectorAll('.pick button'));
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // いまの季節の部屋から始める（冬なら 冬 → 春 → 夏 → 秋）
  var m = new Date().getMonth() + 1;
  var now = m >= 3 && m <= 5 ? 'spring' : m >= 6 && m <= 8 ? 'summer' : m >= 9 && m <= 11 ? 'autumn' : 'winter';
  var at = rooms.findIndex(function (r) { return r.dataset.season === now; });
  rooms = rooms.slice(at).concat(rooms.slice(0, at));
  rooms.forEach(function (r) { wall.appendChild(r); });

  function paint(key) {
    sec.dataset.season = key;
    btns.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.season === key); });
  }
  function onScroll() {   // 画面の中ほどにある部屋の季節に、壁の色を合わせる
    var mid = wall.scrollLeft + wall.clientWidth * .55, cur = rooms[0];
    rooms.forEach(function (r) { if (r.offsetLeft - wall.offsetLeft <= mid) cur = r; });
    if (wall.scrollLeft + wall.clientWidth >= wall.scrollWidth - 4) cur = rooms[rooms.length - 1];
    if (sec.dataset.season !== cur.dataset.season) paint(cur.dataset.season);
  }
  // 写真は、見えている所の少し先まで読み込んでおく（横に動かしたときに空白にならないように）
  var near = false, pics = [].slice.call(wall.querySelectorAll('img'));
  function ahead() {
    if (!near) return;
    var l = wall.getBoundingClientRect().left, w = wall.clientWidth;
    pics = pics.filter(function (i) {
      var r = i.getBoundingClientRect(), x = r.left - l;
      if (x > w * 3 || x + r.width < -w) return true;
      i.loading = 'eager'; return false;
    });
  }
  if ('IntersectionObserver' in window) {
    var ready = new IntersectionObserver(function (es) {
      if (es.some(function (x) { return x.isIntersecting; })) { near = true; ahead(); ready.disconnect(); }
    }, {rootMargin: '60% 0px'});
    ready.observe(sec);
  }
  paint(now);
  wall.addEventListener('scroll', function () { onScroll(); ahead(); }, {passive: true});
  function slide(x) { wall.scrollTo({left: x, behavior: calm ? 'auto' : 'smooth'}); }
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      var r = rooms.find(function (r) { return r.dataset.season === b.dataset.season; });
      slide(r.offsetLeft - wall.offsetLeft);
    });
  });
  sec.querySelectorAll('[data-move]').forEach(function (b) {
    b.addEventListener('click', function () { slide(wall.scrollLeft + b.dataset.move * wall.clientWidth * .7); });
  });
  // パソコン：マウスでつかんで横に動かせる
  var down = null, moved = false;
  wall.addEventListener('pointerdown', function (ev) { if (ev.pointerType === 'mouse' && ev.button === 0) { down = {x: ev.clientX, l: wall.scrollLeft}; moved = false; } });
  addEventListener('pointermove', function (ev) {
    if (!down) return;
    if (Math.abs(ev.clientX - down.x) > 5) { moved = true; wall.classList.add('drag'); }
    if (moved) wall.scrollLeft = down.l - (ev.clientX - down.x);
  });
  addEventListener('pointerup', function () { down = null; wall.classList.remove('drag'); });
  wall.addEventListener('click', function (ev) { if (moved) { ev.preventDefault(); moved = false; } }, true);
  wall.addEventListener('dragstart', function (ev) { ev.preventDefault(); });

  // 映像は画面に入ったときだけ再生（スマホの通信量を減らす）
  if (!calm && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) { if (x.isIntersecting) { var p = x.target.play(); if (p) p.catch(function () {}); } else x.target.pause(); });
    }, {threshold: .25});
    document.querySelectorAll('video').forEach(function (v) { io.observe(v); });
  }

  // 作品ページ・USEのページなどから戻ってきたとき、飛ぶ前に見ていた場所に戻す
  var key = 'aile-scroll:' + location.pathname;
  function save() { try { sessionStorage.setItem(key, Math.round(scrollY) + ',' + Math.round(wall.scrollLeft)); } catch (e) {} }
  addEventListener('pagehide', save);
  document.addEventListener('click', function (ev) { if (ev.target.closest && ev.target.closest('a[href]')) save(); }, true);
  var back = false, pos = null;
  try {
    pos = sessionStorage.getItem(key);
    var nav = performance.getEntriesByType('navigation')[0];
    back = !!nav && nav.type === 'back_forward';   // ブラウザの「戻る」
  } catch (e) {}
  if (!back) try {   // 戻るリンクで来たとき
    var u = new URL(document.referrer);
    back = u.origin === location.origin && /\/rental_office-aile\/(works|spots|order|use0[1-4]-[a-z]+)\//.test(u.pathname);
  } catch (e) {}
  if (!back || !pos) return;
  pos = pos.split(',');
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  var stop = false;
  ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(function (t) { addEventListener(t, function () { stop = true; }, {once: true, passive: true}); });
  function go() { if (!stop) { window.scrollTo({top: +pos[0], behavior: 'instant'}); wall.scrollLeft = +pos[1]; onScroll(); if (Math.abs(sec.getBoundingClientRect().top) < innerHeight) near = true; ahead(); } }
  go(); addEventListener('load', go); setTimeout(go, 400);
})();
