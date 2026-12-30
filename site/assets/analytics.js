/* Visit counting with Google Analytics, only after the visitor allows it.
   Nothing is asked from Google, and no cookie is set, before the visitor presses
   “Allow”. The answer is remembered in the browser. “Cookies” in the footer opens
   the notice again, so a visitor can change the answer. */
(function () {
  var ID = 'G-TY6V3BGZ8J', LIVE = 'observatory.aiinsocietyhub.com', KEY = 'gaid-obs-visit-count', PRE = 'obs';
  var root = document.documentElement, started = false, box = null;
  if (window.top !== window.self) return;   // a chart shown inside another website asks nothing
  function read() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function save(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  function start() {
    window['ga-disable-' + ID] = false;
    if (started || location.hostname !== LIVE) return;   // copies on a computer are never counted
    started = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    // cookies of the Observatory's own, so the counts of the other AI in Society sites stay as they are; advertising features off
    var own = { cookie_domain: LIVE, cookie_prefix: PRE, allow_google_signals: false, allow_ad_personalization_signals: false };
    window.gtag('set', own);   // Google reads the settings only when they come before the start line
    window.gtag('js', new Date());
    window.gtag('config', ID, own);
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(s);
  }
  function stop() {
    window['ga-disable-' + ID] = true;
    document.cookie.split(';').forEach(function (c) {   // delete the counting cookies set earlier
      var n = c.split('=')[0].trim();
      if (n.indexOf(PRE + '_ga') !== 0) return;
      ['', '; domain=' + LIVE].forEach(function (d) {
        document.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + d;
      });
    });
  }
  function answer(v) {
    save(v);
    if (box) { box.remove(); box = null; }
    if (v === 'yes') start(); else stop();
  }
  function ask() {
    if (box) return;
    box = document.createElement('div');
    box.className = 'visit-note';
    box.setAttribute('role', 'region');
    box.setAttribute('aria-label', 'Cookies');
    box.setAttribute('data-pagefind-ignore', '');
    box.innerHTML = '<p>The GAID Observatory uses Google Analytics cookies to count visits to its pages.</p>' +
      '<div><button type="button" data-a="yes">Allow</button><button type="button" data-a="no">Decline</button></div>';
    box.addEventListener('click', function (ev) {
      var b = ev.target.closest('button');
      if (b) answer(b.getAttribute('data-a'));
    });
    document.body.appendChild(box);
  }
  var css = document.createElement('style');
  css.textContent =
    '.visit-note{position:fixed;left:1rem;bottom:1rem;z-index:95;box-sizing:border-box;width:min(365px,calc(100vw - 2rem));padding:.95rem 1.1rem;' +
    'background:var(--raised);color:var(--ink);border:1px solid var(--border);font-family:var(--serif);font-size:.9rem;line-height:1.45}' +
    '.visit-note p{margin:0 0 .75rem}.visit-note div{display:flex;gap:.6rem}' +
    '.visit-note button{flex:1;padding:.5rem .8rem;border:1px solid var(--ink);background:transparent;color:var(--ink);font:inherit;cursor:pointer}' +
    '.visit-note button:hover,.visit-note button:focus-visible{background:var(--ink);color:var(--bg)}' +
    '.visit-again{padding:0;border:0;background:none;color:inherit;font:inherit;font-weight:500;cursor:pointer}' +
    '@media print{.visit-note{display:none}}';
  document.head.appendChild(css);

  if (read() === 'yes') start();
  function ready() {
    if (root.classList.contains('embed')) return;
    var p = document.querySelector('footer.site p');
    if (p) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'visit-again'; b.textContent = 'Cookies';
      b.addEventListener('click', ask);
      p.appendChild(document.createTextNode(' · '));
      p.appendChild(b);
    }
    if (!read()) ask();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready); else ready();
})();
