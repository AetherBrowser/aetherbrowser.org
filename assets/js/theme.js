(function () {
  var ORDER = ["light", "dark", "system"];
  var root = document.documentElement;
  var button = document.querySelector("[data-theme-toggle]");
  if (!button) return;

  function apply(mode) {
    root.setAttribute("data-theme", mode);
    try {
      localStorage.setItem("aether_theme", mode);
    } catch (error) {}
    var name = button.getAttribute("data-label-" + mode) || mode;
    button.setAttribute("aria-label", button.getAttribute("data-theme-name") + ": " + name);
  }

  button.addEventListener("click", function () {
    var index = ORDER.indexOf(root.getAttribute("data-theme"));
    apply(ORDER[(index + 1) % ORDER.length]);
  });

  apply(root.getAttribute("data-theme") || "system");
})();
