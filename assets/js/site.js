/* Site-wide behaviour: header, mobile menu, reveal on scroll, resume-reading links */
(function () {
  var d = document, h = d.querySelector('.hdr');
  function onScroll() { if (h) h.classList.toggle('solid', window.scrollY > 24); }
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });

  var b = d.querySelector('.burger'), nav = d.getElementById('nav');
  if (b && nav) {
    function set(open) {
      nav.classList.toggle('open', open); d.body.classList.toggle('navopen', open);
      b.setAttribute('aria-expanded', open); b.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    }
    b.addEventListener('click', function () { set(!nav.classList.contains('open')); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
    window.matchMedia('(min-width:861px)').addEventListener('change', function () { set(false); });
  }

  var els = d.querySelectorAll('.rv');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { threshold: .12, rootMargin: '0px 0px -40px 0px' });
    els.forEach(function (el) { io.observe(el); });
  } else { els.forEach(function (el) { el.classList.add('in'); }); }

  // Resume reading
  try {
    var last = JSON.parse(localStorage.getItem('svt:last') || 'null');
    if (last && last.ch) {
      d.querySelectorAll('[data-resume]').forEach(function (a) {
        a.href = '/read/' + last.ch + '.html';
        var l = a.querySelector('[data-label]') || a;
        l.textContent = 'Continue reading \u00b7 Chapter ' + last.ch;
      });
    }
  } catch (e) {}
  d.querySelectorAll('[data-year]').forEach(function (n) { n.textContent = new Date().getFullYear(); });
})();
