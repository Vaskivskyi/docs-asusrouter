// Device menu: product line groups (ROG, TUF, ...) inside a WiFi generation stay open as plain headings
(function () {
  function setup() {
    document.querySelectorAll('.md-nav[data-md-level="2"]').forEach(function (nav) {
      const title = nav.querySelector(":scope > .md-nav__title");
      if (!title || !/^WiFi \d/.test(title.textContent.trim())) return;
      nav
        .querySelectorAll(":scope > .md-nav__list > .md-nav__item--nested")
        .forEach(function (item) {
          item.classList.add("ar-nav-group");
        });
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setup);
  } else {
    setup();
  }
})();
