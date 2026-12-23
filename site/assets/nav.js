/* Header menus after Our World in Data: clicking a heading opens its panel instead of
   leaving the page. Large panels list groups on the left and the group's pages on the
   right (pointer or keyboard focus switches the group). Escape or a click outside closes. */
(function () {
  var open = null;
  function close() {
    if (!open) return;
    open.panel.hidden = true; open.trigger.setAttribute('aria-expanded', 'false'); open.trigger.classList.remove('open');
    open = null;
  }
  function show(trigger, byKey) {
    var panel = document.getElementById(trigger.dataset.menu);
    if (!panel) return;
    if (open && open.trigger === trigger) { close(); return; }
    close();
    panel.hidden = false; trigger.setAttribute('aria-expanded', 'true'); trigger.classList.add('open');
    open = { trigger: trigger, panel: panel };
    if (panel.classList.contains('mm-small')) {
      var r = trigger.getBoundingClientRect(), n = trigger.closest('nav').getBoundingClientRect();
      panel.style.left = Math.max(8, Math.min(r.left - n.left - 16, n.width - panel.offsetWidth - 8)) + 'px';
    }
    setBg(panel, panelDefault(panel)); preload(panel);
    if (panel.id === 'menu-search') loadSearch(panel);
    /* Text boxes take focus at once; links and buttons only when the menu was opened from the keyboard,
       so a mouse user never sees a focus ring on a link the pointer is not on. */
    var f = panel.querySelector('.mm-find, input') || (byKey && panel.id !== 'menu-topics' ? panel.querySelector('a, button') : null);
    if (f) setTimeout(function () { f.focus(); }, 30);
  }
  function pick(btn) {
    var grid = btn.closest('.mm-grid');
    grid.querySelectorAll('.mm-left').forEach(function (b) { b.classList.toggle('on', b === btn); });
    grid.querySelectorAll('.mm-pane').forEach(function (p) { p.classList.toggle('on', p.id === btn.dataset.pane); });
    if (btn.dataset.bg) setBg(btn.closest('.mm'), btn.dataset.bg);
  }
  /* Panel backgrounds: the item under the pointer or keyboard focus shows its photograph behind
     the panel. Two layers cross-fade, so one image dissolves into the next. */
  /* data-bg holds /assets/img/menu/<key>; the panel version is <key>-d.webp (code/menu_images.py). */
  function full(base) {
    return base + '-d.webp';            // D31: one near-black panel on both sites
  }
  function setBg(panel, base) {
    if (!base) return;
    var url = full(base);
    panel._bgBase = base;
    if (panel._bgUrl === url) return;
    var layers = panel.querySelectorAll(':scope > .mm-bg');
    if (layers.length < 2) return;
    var next = layers[panel._bgIdx === 0 ? 1 : 0], prev = layers[panel._bgIdx === 0 ? 0 : 1];
    panel._bgIdx = panel._bgIdx === 0 ? 1 : 0; panel._bgUrl = url;
    var img = new Image();
    img.onload = function () {
      if (panel._bgUrl !== url) return;
      next.style.backgroundImage = 'url("' + url + '")';
      next.classList.add('show'); prev.classList.remove('show');
    };
    img.src = url;
  }
  function panelDefault(panel) {
    var on = panel.querySelector('.mm-left.on[data-bg]');
    if (on) return on.dataset.bg;
    if (panel.dataset.bg) return panel.dataset.bg;
    var first = panel.querySelector('[data-bg]');
    return first ? first.dataset.bg : null;
  }
  function preload(panel) {
    if (panel._preloaded) return; panel._preloaded = true;
    panel.querySelectorAll('[data-bg]').forEach(function (el) { var i = new Image(); i.src = full(el.dataset.bg); });
  }
  var searchLoaded = false;
  function loadSearch(panel) {
    if (searchLoaded) { var i = panel.querySelector('input'); if (i) setTimeout(function () { i.focus(); }, 30); return; }
    searchLoaded = true;
    var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/pagefind/pagefind-ui.css'; document.head.appendChild(l);
    var s = document.createElement('script'); s.src = '/pagefind/pagefind-ui.js';
    s.onload = function () {
      new PagefindUI({ element: '#mm-search-ui', showSubResults: false, showImages: false, autofocus: true, pageSize: 6 });
      // D32: a click anywhere on a result opens its page, as its grey bar suggests
      document.getElementById('mm-search-ui').addEventListener('click', function (ev) {
        if (ev.target.closest('a')) return;
        var li = ev.target.closest('.pagefind-ui__result'), a = li && li.querySelector('.pagefind-ui__result-link');
        if (a) location.href = a.href;
      });
    };
    document.head.appendChild(s);
  }
  addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.mm-trigger').forEach(function (t) {
      t.addEventListener('click', function (ev) { ev.preventDefault(); show(t, ev.detail === 0); });
    });
    document.querySelectorAll('.mm-left').forEach(function (b) {
      b.addEventListener('mouseenter', function () { if (matchMedia('(hover: hover)').matches) pick(b); });
      b.addEventListener('focus', function () { pick(b); });
      b.addEventListener('click', function () { pick(b); });
    });
    document.querySelectorAll('.mm a[data-bg]').forEach(function (a) {
      a.addEventListener('mouseenter', function () { setBg(a.closest('.mm'), a.dataset.bg); });
      a.addEventListener('focus', function () { setBg(a.closest('.mm'), a.dataset.bg); });
    });
    var find = document.querySelector('.mm-find');
    if (find) find.addEventListener('input', function () {
      var plain = function (t) { return t.toLowerCase().replace(/[‘’]/g, "'"); }, q = plain(find.value.trim()), pane = document.getElementById('c-find'), grid = find.closest('.mm-grid');
      if (!q) { var first = grid.querySelector('.mm-left'); pick(first); return; }
      var seen = {}, out = [];
      grid.querySelectorAll('.mm-pane:not(#c-find) a').forEach(function (a) {
        if (plain(a.textContent).indexOf(q) >= 0 && !seen[a.href]) { seen[a.href] = 1; out.push('<li><a href="' + a.getAttribute('href') + '">' + a.textContent + '</a></li>'); }
      });
      pane.querySelector('ul').innerHTML = out.join('') || '<li>No country or territory matches.</li>';
      grid.querySelectorAll('.mm-left').forEach(function (b) { b.classList.remove('on'); });
      grid.querySelectorAll('.mm-pane').forEach(function (p) { p.classList.toggle('on', p.id === 'c-find'); });
    });
    new MutationObserver(function () {          // theme switched: reload the open panel's photograph in the other band
      document.querySelectorAll('.mm').forEach(function (m) { m._preloaded = false; m._bgUrl = null; });
      if (open) setBg(open.panel, open.panel._bgBase || panelDefault(open.panel));
    }).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && open) { var t = open.trigger; close(); t.focus(); } });
    document.addEventListener('click', function (ev) { if (open && !ev.target.closest('.mm') && !ev.target.closest('.mm-trigger')) close(); });
  });
})();

/* D45: keep --head-h equal to the height of the sticky header, and mark the header once the page has scrolled under it */
(function () {
  var head = document.querySelector('header.site'); if (!head) return;
  var root = document.documentElement;
  function upd() { root.style.setProperty('--head-h', (head.classList.contains('compact') ? head.getBoundingClientRect().height : 0) + 'px'); }
  upd();
  if (window.ResizeObserver) new ResizeObserver(upd).observe(head);
  new MutationObserver(upd).observe(head, { attributes: true, attributeFilter: ['class'] });
  window.addEventListener('scroll', function () { head.classList.toggle('stuck', window.scrollY > 4); }, { passive: true });
})();

/* D50: in the compact header, a click anywhere on the title block (either line or the space between) opens the Observatory home page */
(function () {
  var w = document.querySelector('header.site .brandwrap'); if (!w) return;
  w.addEventListener('click', function (ev) {
    var h = w.closest('header.site'); if (!h || !h.classList.contains('compact') || ev.target.closest('a')) return;
    location.href = '/';
  });
})();
