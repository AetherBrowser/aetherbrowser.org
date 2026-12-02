(function () {
  var REPO = "https://api.github.com/repos/AetherBrowser/aether/releases/latest";
  var dateNode = document.querySelector("[data-release-date]");
  var lang = document.documentElement.lang || "en";

  function formatBytes(bytes) {
    if (!bytes || bytes < 1) return "";
    var units = ["B", "KB", "MB", "GB"];
    var value = bytes;
    var unit = 0;
    while (value >= 1024 && unit < units.length - 1) {
      value /= 1024;
      unit += 1;
    }
    var digits = value >= 10 || unit === 0 ? 0 : 1;
    return value.toFixed(digits) + " " + units[unit];
  }

  function formatDate(iso) {
    try {
      return new Intl.DateTimeFormat(lang, { dateStyle: "long" }).format(new Date(iso));
    } catch (error) {
      return iso.slice(0, 10);
    }
  }

  function suggestKey() {
    var ua = navigator.userAgent || "";
    if (/Android/i.test(ua)) return "android";
    if (/Windows/i.test(ua)) return "windows";
    if (/Linux/i.test(ua)) return /aarch64|arm64/i.test(ua) ? "linux-arm" : "linux-x64";
    if (/Mac OS X|Macintosh/i.test(ua) && /ARM|aarch64|arm64/i.test(ua)) return "mac-arm";
    return "";
  }

  var suggested = suggestKey();
  if (suggested) {
    document.querySelectorAll('[data-platform="' + suggested + '"]').forEach(function (card) {
      card.classList.add("is-suggested");
    });
  }

  fetch(REPO)
    .then(function (response) {
      if (!response.ok) throw new Error(String(response.status));
      return response.json();
    })
    .then(function (release) {
      if (dateNode && release.published_at) {
        var label = dateNode.getAttribute("data-release-label") || "";
        dateNode.textContent = label.replace("{date}", formatDate(release.published_at));
        dateNode.hidden = false;
      }
      var sizes = {};
      (release.assets || []).forEach(function (asset) {
        sizes[asset.name] = asset.size;
      });
      document.querySelectorAll("[data-asset]").forEach(function (node) {
        var size = formatBytes(sizes[node.getAttribute("data-asset")]);
        if (size) node.textContent = size;
      });
    })
    .catch(function () {
      if (dateNode) dateNode.hidden = true;
    });
})();
