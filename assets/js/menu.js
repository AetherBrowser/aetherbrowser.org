(function () {
  var burger = document.querySelector(".burger");
  var nav = document.querySelector(".nav");

  function setBurger(open) {
    if (!burger || !nav) return;
    nav.classList.toggle("is-open", open);
    burger.setAttribute("aria-expanded", open ? "true" : "false");
  }

  if (burger && nav) {
    burger.addEventListener("click", function (event) {
      event.stopPropagation();
      setBurger(!nav.classList.contains("is-open"));
    });
  }

  document.addEventListener("click", function (event) {
    document.querySelectorAll("details.menu[open]").forEach(function (menu) {
      if (!menu.contains(event.target)) menu.open = false;
    });
    if (nav && burger && nav.classList.contains("is-open") && !nav.contains(event.target)) {
      setBurger(false);
    }
  });
})();
