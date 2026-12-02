/* Unprefixed URLs (/ , /download/ , /contact/) land here.
   Preference order: aether_lang cookie, then the browser/system language list.
   Visiting a localized URL directly does not write the cookie. */
(function () {
  var FALLBACK = "en";
  var COOKIE = "aether_lang";
  var SUPPORTED = (document.documentElement.getAttribute("data-langs") || "en,fr")
    .split(",")
    .map(function (code) {
      return code.trim();
    })
    .filter(Boolean);

  function supported(code) {
    return SUPPORTED.indexOf(code) !== -1;
  }

  function cookieLang() {
    var cookies = document.cookie ? document.cookie.split("; ") : [];
    for (var i = 0; i < cookies.length; i++) {
      var parts = cookies[i].split("=");
      if (parts[0] !== COOKIE) continue;
      var value = decodeURIComponent(parts.slice(1).join("="));
      if (supported(value)) return value;
    }
    return null;
  }

  function systemLang() {
    var list =
      navigator.languages && navigator.languages.length
        ? navigator.languages
        : [navigator.language || ""];
    for (var i = 0; i < list.length; i++) {
      var primary = String(list[i] || "")
        .toLowerCase()
        .split("-")[0];
      if (supported(primary)) return primary;
    }
    return FALLBACK;
  }

  var lang = cookieLang() || systemLang();
  var prefix = (document.documentElement.getAttribute("data-prefix") || "").replace(/\/$/, "");
  var path = location.pathname;
  if (prefix && (path === prefix || path.indexOf(prefix + "/") === 0)) {
    path = path.slice(prefix.length) || "/";
  }
  var rest = path.replace(/^\/+|\/+$/g, "");
  var target = prefix + "/" + lang + "/" + (rest ? rest + "/" : "");
  if (location.search) target += location.search;
  if (location.hash) target += location.hash;
  if (location.pathname + location.search + location.hash !== target) {
    location.replace(target);
  }
})();
