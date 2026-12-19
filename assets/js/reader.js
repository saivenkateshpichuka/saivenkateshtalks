/* Reader: themes, text size, line spacing, font, progress, resume position, chapter menu, keyboard */
(function () {
  var d = document, root = d.documentElement, body = d.body;
  var CH = +body.dataset.ch, PREV = body.dataset.prev, NEXT = body.dataset.next;
  var KEY = 'svt:prefs';
  var P = { theme: 'paper', size: 21, lh: 2.05, font: 'serif' };
  try { Object.assign(P, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) {}
  function save() { try { localStorage.setItem(KEY, JSON.stringify(P)); } catch (e) {} }
  function apply() {
    root.dataset.theme = P.theme;
    body.style.setProperty('--rsize', P.size + 'px');
    body.style.setProperty('--rlh', P.lh);
    body.style.setProperty('--rfont', P.font === 'sans' ? 'var(--body)' : 'var(--te)');
    d.querySelectorAll('[data-theme-btn]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.themeBtn === P.theme); });
    d.querySelectorAll('[data-lh]').forEach(function (b) { b.setAttribute('aria-pressed', +b.dataset.lh === P.lh); });
    d.querySelectorAll('[data-font]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.font === P.font); });
    var o = d.getElementById('sizeOut'); if (o) o.textContent = P.size + ' px';
    var m = d.querySelector('meta[name=theme-color]');
    if (m) m.content = { paper: '#F4ECDB', sepia: '#E6D6AE', night: '#14161C', black: '#000000' }[P.theme];
  }
  apply();
  d.addEventListener('click', function (e) {
    var t = e.target.closest('[data-theme-btn],[data-lh],[data-font],[data-size]'); if (!t) return;
    if (t.dataset.themeBtn) P.theme = t.dataset.themeBtn;
    if (t.dataset.lh) P.lh = +t.dataset.lh;
    if (t.dataset.font) P.font = t.dataset.font;
    if (t.dataset.size) P.size = Math.max(16, Math.min(32, P.size + (+t.dataset.size)));
    save(); apply();
  });

  // panels
  var scrim = d.querySelector('.scrim'), settings = d.getElementById('settings'), toc = d.getElementById('toc');
  var bs = d.getElementById('btnSettings'), bt = d.getElementById('btnToc');
  function closeAll() {
    [settings, toc].forEach(function (p) { p.classList.remove('open'); });
    scrim.classList.remove('open'); bs.setAttribute('aria-expanded', 'false'); bt.setAttribute('aria-expanded', 'false');
  }
  function toggle(p, btn) {
    var open = !p.classList.contains('open'); closeAll();
    if (open) { p.classList.add('open'); scrim.classList.add('open'); btn.setAttribute('aria-expanded', 'true'); var f = p.querySelector('button,a'); if (f) f.focus({ preventScroll: true }); }
  }
  bs.addEventListener('click', function () { toggle(settings, bs); });
  bt.addEventListener('click', function () { toggle(toc, bt); });
  scrim.addEventListener('click', closeAll);
  d.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeAll();
    if (e.target.closest('input,textarea') || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === 'ArrowRight' && NEXT && e.shiftKey) location.href = NEXT;
    if (e.key === 'ArrowLeft' && PREV && e.shiftKey) location.href = PREV;
  });
  var cur = toc.querySelector('[aria-current]'); if (cur) { toc.addEventListener('transitionend', function once() { cur.scrollIntoView({ block: 'center' }); toc.removeEventListener('transitionend', once); }); }

  // progress + auto-hide bar + save position
  var bar = d.querySelector('.rbar'), fill = d.querySelector('.rprog i'), lastY = 0, tick = false, saveT;
  var chapter = d.querySelector('.chapter');
  function pct() {
    var top = chapter.offsetTop, h = chapter.offsetHeight - window.innerHeight * .4;
    return Math.max(0, Math.min(1, (window.scrollY - top + 120) / Math.max(1, h)));
  }
  function onScroll() {
    var y = window.scrollY, p = pct();
    fill.style.width = (p * 100).toFixed(1) + '%';
    if (y > 160 && y > lastY + 6) bar.classList.add('hide'); else if (y < lastY - 6 || y < 160) bar.classList.remove('hide');
    lastY = y; tick = false;
    clearTimeout(saveT); saveT = setTimeout(function () {
      try {
        localStorage.setItem('svt:last', JSON.stringify({ ch: CH, p: p }));
        localStorage.setItem('svt:pos:' + CH, p.toFixed(4));
      } catch (e) {}
    }, 400);
  }
  window.addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(onScroll); } }, { passive: true });
  d.addEventListener('click', function (e) { if (e.target.closest('.text')) bar.classList.toggle('hide'); });

  // resume position
  var toast = d.querySelector('.toast');
  function show(msg, actionLabel, fn) {
    toast.querySelector('span').textContent = msg;
    var b = toast.querySelector('button'); b.textContent = actionLabel; b.onclick = function () { fn(); toast.classList.remove('show'); };
    toast.classList.add('show'); setTimeout(function () { toast.classList.remove('show'); }, 9000);
  }
  try {
    var saved = parseFloat(localStorage.getItem('svt:pos:' + CH) || '0');
    if (saved > .03 && saved < .97 && !location.hash) {
      var y = chapter.offsetTop + saved * (chapter.offsetHeight - window.innerHeight * .4) - 120;
      window.scrollTo(0, y);
      show('Continued where you left off', 'Start over', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
    }
  } catch (e) {}
  if (pct() > .96) try { localStorage.setItem('svt:pos:' + CH, '1'); } catch (e) {}
  onScroll();
})();
