/* The language control is the only place that stores a preference. */
(function () {
  var COOKIE = "aether_lang";
  var YEAR = 60 * 60 * 24 * 365;

  document.querySelectorAll("[data-set-lang]").forEach(function (link) {
    link.addEventListener("click", function () {
      var lang = link.getAttribute("data-set-lang");
      if (!lang) return;
      var secure = location.protocol === "https:" ? "; Secure" : "";
      document.cookie =
        COOKIE +
        "=" +
        encodeURIComponent(lang) +
        "; Path=/; Max-Age=" +
        YEAR +
        "; SameSite=Lax" +
        secure;
    });
  });
})();
