// Show one language: #en/#pt/#es/#fr in the URL, else the browser language, else English.
// Without JavaScript every language stays visible.
(function () {
  var langs = ["en", "pt", "es", "fr"];
  function pick() {
    var h = location.hash.slice(1);
    if (langs.indexOf(h) >= 0) return h;
    var prefs = navigator.languages || [navigator.language || "en"];
    for (var i = 0; i < prefs.length; i++) {
      var p = prefs[i].slice(0, 2).toLowerCase();
      if (langs.indexOf(p) >= 0) return p;
    }
    return "en";
  }
  function show() {
    var l = pick();
    document.documentElement.classList.add("js");
    document.documentElement.lang = l === "pt" ? "pt-BR" : l;
    document.querySelectorAll("section[lang]").forEach(function (s) { s.hidden = s.dataset.l !== l; });
    document.querySelectorAll("nav a").forEach(function (a) { a.setAttribute("aria-current", a.hash === "#" + l); });
    var s = document.querySelector('section[data-l="' + l + '"] h1');
    if (s) document.title = s.textContent + " · plantar.fit";
  }
  addEventListener("hashchange", show);
  show();
})();
