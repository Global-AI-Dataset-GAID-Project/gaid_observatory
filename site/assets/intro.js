/* GAID Observatory home page (decision D41): the full masthead shows first, then the title moves to the top left
   corner under the red line and the menu bar moves up beside it, so the globe can fill the screen.
   Runs straight after the header, before the first paint, so the measurements need no flash of layout. */
(function () {
  var head = document.querySelector('header.site'); if (!head) return;
  var root = document.documentElement, items = [].slice.call(head.querySelectorAll('nav.top > ul > li'));
  var parts = [head.querySelector('.brand'), head.querySelector('.obs-name a')].filter(Boolean);
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  head.classList.add('intro');

  function measureFinal() {   // header height once compact, so the globe can reach the bottom of the screen
    var was = head.classList.contains('compact');
    if (!was) head.classList.add('compact');
    var h = head.getBoundingClientRect().height;
    if (!was) head.classList.remove('compact');
    root.style.setProperty('--head-final', h + 'px');
    window.dispatchEvent(new Event('gaid:headfinal'));
  }
  measureFinal();
  window.addEventListener('resize', measureFinal);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(measureFinal);

  // D50: once compact, “AI in Society” and “GAID Observatory” both link to the Observatory home page
  function homeLink() { var b = head.querySelector('.brand'); if (b) b.setAttribute('href', '/'); }
  function compactNow() { homeLink(); head.classList.add('compact'); head.classList.remove('intro'); measureFinal(); }
  // D80: the full masthead and the move are shown at every opening of the home page, except with reduced motion or on a scrolled page
  // at the top of the page the browser must not hold its place by an element on the page, because a reload would then scroll down by the
  // height of the full masthead and the move would not play
  function hold() { document.body.style.overflowAnchor = window.scrollY > 40 ? '' : 'none'; }
  hold(); window.addEventListener('scroll', hold, { passive: true });
  if (reduce || window.scrollY > 40) { compactNow(); return; }

  function play() {
    if (head.classList.contains('compact')) return;
    if (window.scrollY > 40) { compactNow(); return; }
    var r0 = parts.map(function (el) { return el.getBoundingClientRect(); }), n0 = items.map(function (el) { return el.getBoundingClientRect(); }), h0 = head.getBoundingClientRect().height;
    head.classList.add('compact'); homeLink();
    var r1 = parts.map(function (el) { return el.getBoundingClientRect(); }), n1 = items.map(function (el) { return el.getBoundingClientRect(); }), h1 = head.getBoundingClientRect().height;
    parts.forEach(function (el, k) {   // each title line keeps its shape: one scale for width and height
      var s = r0[k].width / Math.max(1, r1[k].width);
      el.style.transformOrigin = '0 0';
      el.style.transform = 'translate(' + (r0[k].left - r1[k].left) + 'px,' + (r0[k].top - r1[k].top) + 'px) scale(' + s + ')';
    });
    items.forEach(function (el, k) { el.style.transform = 'translate(' + (n0[k].left - n1[k].left) + 'px,' + (n0[k].top - n1[k].top) + 'px)'; });
    head.style.height = h0 + 'px';
    void head.offsetWidth;
    head.classList.add('moving');
    parts.forEach(function (el) { el.style.transform = ''; }); items.forEach(function (el) { el.style.transform = ''; }); head.style.height = h1 + 'px';
    setTimeout(function () { head.classList.remove('moving', 'intro'); head.style.height = ''; parts.forEach(function (el) { el.style.transformOrigin = ''; }); measureFinal(); }, 950);
  }
  // the full masthead shows for about 1.3 seconds; the move waits for the fonts, but never longer than 2 seconds
  var t0 = Date.now(), fontsIn = !(document.fonts && document.fonts.ready);
  if (!fontsIn) document.fonts.ready.then(function () { fontsIn = true; });
  (function wait() { var t = Date.now() - t0; if ((fontsIn && t >= 1300) || t >= 2000) { measureFinal(); play(); } else setTimeout(wait, 50); })();
  window.addEventListener('scroll', function once() { if (window.scrollY > 40) { window.removeEventListener('scroll', once); play(); } }, { passive: true });
})();
