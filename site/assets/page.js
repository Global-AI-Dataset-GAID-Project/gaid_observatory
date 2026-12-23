/* Small page helpers: "Copy citation" buttons and the retrieval date in chart citations. */
(function () {
  addEventListener('DOMContentLoaded', function () {
    var d = new Date(), m = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
    document.querySelectorAll('.retrieved').forEach(function (s) { s.textContent = d.getDate() + ' ' + m[d.getMonth()] + ' ' + d.getFullYear(); });
    document.querySelectorAll('[data-copy]').forEach(function (b) {
      b.addEventListener('click', function () {
        var t = document.getElementById(b.getAttribute('data-copy')).textContent.replace(/\s+/g, ' ').trim();
        navigator.clipboard.writeText(t).then(function () { b.textContent = 'Copied'; setTimeout(function () { b.textContent = 'Copy citation'; }, 1800); });
      });
    });
  });
})();
