/* NYX / EOS theme toggle — same behaviour as aiinsocietyhub.com.
   Every page opens dark (NYX). The light theme (EOS) shows only after the
   visitor presses the theme button, and the choice is then remembered.
   Runs from <head> so the class is set before first paint (no flash). */
(function () {
  var root = document.documentElement, KEY = "gaid-obs-theme-chosen";
  function read() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function save(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function isDark() { return root.classList.contains("nyx"); }
  function bar() {   // the colour phones give the bar around the page
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute("content", isDark() ? "#080808" : "#F0EBE0");
  }
  root.classList.toggle("nyx", read() !== "eos");
  bar();
  addEventListener("DOMContentLoaded", function () {
    /* Typewriter page title — cloned from the site's TypewriterText
       component (speed 40ms, blue caret, caret hidden on completion). */
    var h1 = document.querySelector(".page-title h1");
    if (h1) {
      var full = h1.textContent.trim();
      h1.textContent = "";
      var span = document.createElement("span");
      var caret = document.createElement("span");
      caret.className = "tw-caret";
      h1.appendChild(span);
      h1.appendChild(caret);
      var i = 0;
      // hold the space of the whole title, so that the text below stays still while a long title is typed;
      // measured again when the title font has loaded, because the first font can break the lines elsewhere
      function hold() {
        if (i >= full.length) return;
        h1.style.minHeight = "";
        span.textContent = full;
        var tall = h1.getBoundingClientRect().height;
        span.textContent = full.slice(0, i);
        h1.style.minHeight = tall + "px";
      }
      hold();
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(hold);
      addEventListener("resize", hold);
      var timer = setInterval(function () {
        i++;
        span.textContent = full.slice(0, i);
        if (i >= full.length) {
          clearInterval(timer);
          span.textContent = full;
          caret.style.opacity = "0";
          h1.style.minHeight = "";
        }
      }, 40);
    }

    var btn = document.getElementById("theme-toggle");
    if (!btn) return;
    function label() {
      // the button names the theme you would switch TO (as on the main site)
      btn.textContent = isDark() ? "Ἠώς" : "Νύξ";
    }
    label();
    btn.addEventListener("click", function () {
      root.classList.toggle("nyx");
      save(isDark() ? "nyx" : "eos");
      bar();
      label();
      dispatchEvent(new Event("gaid-obs-theme"));
    });
  });
})();
