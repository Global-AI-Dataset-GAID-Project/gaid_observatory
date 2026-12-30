/* Subscribe box: the same box as on aiinsocietyhub.com.
   The box sends the address to the sign-up form of aiinsocietyhub.com, so both sites have one list.
   aiinsocietyhub.com accepts a sign-up only with a fresh security code, so the box asks for a code first.
   Without this script the Subscribe link opens aiinsocietyhub.com. */
(function () {
  var SERVER = 'https://aiinsocietyhub.com/wp-admin/admin-ajax.php';
  var FAILED = 'Failed to subscribe. Please try again later.';
  var OFFLINE = 'Network error. Please check your connection and try again.';
  var box, form, field, note, send, timer;

  function ask(data) {
    var body = new FormData(), stop = new AbortController(), t = setTimeout(function () { stop.abort(); }, 20000);
    Object.keys(data).forEach(function (k) { body.append(k, data[k]); });
    return fetch(SERVER, { method: 'POST', body: body, credentials: 'omit', cache: 'no-store', signal: stop.signal })
      .then(function (r) { return r.json().catch(function () { return {}; }); })
      .finally(function () { clearTimeout(t); });
  }
  function say(text) { note.textContent = text; note.hidden = !text; field.setAttribute('aria-invalid', text ? 'true' : 'false'); }
  function busy(on) { send.disabled = field.disabled = on; send.textContent = on ? 'Subscribing…' : 'Join Our Community'; }

  function submit(e) {
    e.preventDefault();
    var email = field.value.trim();
    if (!email) return say('Please enter a valid email address.');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return say('Please enter a valid email address format.');
    say(''); busy(true);
    ask({ action: 'ais_subscribe_code' }).then(function (a) {
      if (!a.success || !a.data || !a.data.code) return { success: false };
      return ask({ action: 'subscribe_user', email: email, nonce: a.data.code });
    }).then(function (a) {
      busy(false);
      if (!a.success) { say((a.data && a.data.message) || FAILED); if (box.open) field.focus(); return; }
      form.reset(); box.classList.add('done');
      timer = setTimeout(function () { box.close(); }, 2500);
    }).catch(function () { busy(false); say(OFFLINE); });
  }

  function build() {
    box = document.createElement('dialog');
    box.className = 'sub';
    box.setAttribute('aria-labelledby', 'sub-title');
    box.innerHTML =
      '<div class="sub-veil"></div>' +
      '<div class="sub-card">' +
        '<button type="button" class="sub-x" aria-label="Close"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></button>' +
        '<div class="sub-ask">' +
          '<h2 id="sub-title">Stay Informed</h2><span class="sub-line"></span>' +
          '<p>Subscribe to be notified the moment new articles on the societal impacts of AI are published.</p>' +
          '<form novalidate><input type="email" name="email" required autocomplete="email" placeholder="Email address" aria-label="Email address" aria-describedby="sub-note">' +
          '<div class="sub-note" id="sub-note" role="alert" hidden></div>' +
          '<button type="submit" class="sub-send">Join Our Community</button></form>' +
        '</div>' +
        '<div class="sub-done" role="status"><span class="sub-tick"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#86efac" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 13l4 4L19 7"/></svg></span>' +
          '<strong>You’re subscribed</strong><p>Thank you for subscribing.</p></div>' +
      '</div>';
    document.body.appendChild(box);
    form = box.querySelector('form'); field = box.querySelector('input');
    note = box.querySelector('.sub-note'); send = box.querySelector('.sub-send');
    form.addEventListener('submit', submit);
    box.querySelector('.sub-x').addEventListener('click', function () { box.close(); });
    box.querySelector('.sub-veil').addEventListener('click', function () { box.close(); });
    box.addEventListener('close', function () { clearTimeout(timer); });
  }

  addEventListener('DOMContentLoaded', function () {
    var link = document.querySelector('[data-subscribe]');
    if (!link || !window.HTMLDialogElement || !window.fetch) return;
    link.setAttribute('role', 'button'); link.setAttribute('aria-haspopup', 'dialog');
    function open(e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      if (!box) build();
      box.classList.remove('done'); say('');
      box.showModal(); field.focus();
    }
    link.addEventListener('click', open);
    link.addEventListener('keydown', function (e) { if (e.key === ' ') open(e); });
  });
})();
