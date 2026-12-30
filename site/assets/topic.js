/* D56. Topic article frame: the bar with the article title that appears once the title has scrolled away,
   the "In this article" list that follows the reader, and the share and print buttons. */
(function () {
  var bar = document.getElementById('tp-bar'), toc = document.getElementById('tp-toc'); if (!bar || !toc) return;
  var root = document.documentElement, header = document.querySelector('header.site'), title = document.querySelector('.tp-head h1');
  var side = toc.parentNode, fold = toc.querySelector('.tp-toc-head'), barList = bar.querySelector('.tp-bar-list'), said = bar.querySelector('.tp-said');
  var links = [].slice.call(toc.querySelectorAll('a[href^="#"]'));
  var secs = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
  var wide = matchMedia('(min-width: 1060px)'), picked = null, waiting = false;

  /* the list: open beside the text on a wide screen, folded above the text on a narrow one */
  function setOpen(open) { toc.classList.toggle('folded', !open); fold.setAttribute('aria-expanded', open); }
  function setFloat(on) {                       // narrow screens: the list button in the bar opens the same list under the bar
    if (on) side.style.minHeight = side.offsetHeight + 'px';
    toc.classList.toggle('float', on); barList.setAttribute('aria-expanded', on);
    if (!on) side.style.minHeight = '';
    setOpen(on || wide.matches);
  }
  setFloat(false);
  wide.addEventListener('change', function () { setFloat(false); });
  fold.addEventListener('click', function () { if (toc.classList.contains('float')) setFloat(false); else setOpen(toc.classList.contains('folded')); });
  barList.addEventListener('click', function () { setFloat(!toc.classList.contains('float')); });
  document.addEventListener('click', function (ev) {
    if (toc.classList.contains('float') && !ev.target.closest('.tp-toc') && !ev.target.closest('.tp-bar-list')) setFloat(false);
  });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && toc.classList.contains('float')) { setFloat(false); barList.focus(); } });

  /* the bar and the heading being read */
  function mark(i) {
    links.forEach(function (a, k) { if (k === i) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  }
  function update() {
    waiting = false;
    var under = header.getBoundingClientRect().bottom, on = title.getBoundingClientRect().bottom < under;
    if (on !== bar.classList.contains('on')) {
      bar.classList.toggle('on', on); root.classList.toggle('tp-reading', on); bar.inert = !on;
      if (!on && toc.classList.contains('float')) setFloat(false);
    }
    var line = under + bar.offsetHeight + 60, now = 0;
    secs.forEach(function (s, k) { if (s.getBoundingClientRect().top <= line) now = k; });
    if (scrollY + innerHeight >= root.scrollHeight - 2) now = secs.length - 1;
    mark(picked === null ? now : picked);       // a heading the reader has just chosen stays marked until the reader scrolls
  }
  function ask() { if (!waiting) { waiting = true; requestAnimationFrame(update); } }
  links.forEach(function (a, i) {
    a.addEventListener('click', function () { picked = i; mark(i); if (toc.classList.contains('float')) setFloat(false); else if (!wide.matches) setOpen(false); });
  });
  ['wheel', 'touchmove', 'keydown', 'pointerdown'].forEach(function (n) {
    addEventListener(n, function (ev) { if (!(ev.target.closest && ev.target.closest('.tp-toc'))) picked = null; }, { passive: true });
  });
  addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); addEventListener('load', ask);
  update();

  /* share: the system share sheet on phones and tablets, a copied link elsewhere */
  var timer;
  function say(t) { said.textContent = t; clearTimeout(timer); timer = setTimeout(function () { said.textContent = ''; }, 2000); }
  document.getElementById('tp-share').addEventListener('click', function () {
    var url = location.origin + location.pathname;
    if (navigator.share && matchMedia('(pointer: coarse)').matches) { navigator.share({ title: document.title, url: url }).catch(function () {}); return; }
    navigator.clipboard.writeText(url).then(function () { say('Link copied'); }, function () { say('The link could not be copied'); });
  });
  document.getElementById('tp-print').addEventListener('click', function () { print(); });
})();
