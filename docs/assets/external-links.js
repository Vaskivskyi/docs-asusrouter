// Links to other sites open in a new tab, so the docs stay open
(function () {
  function setup() {
    document.querySelectorAll("a[href]").forEach(function (link) {
      if (!/^https?:$/.test(link.protocol) || link.host === location.host) return;
      link.target = "_blank";
      link.relList.add("noopener");
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setup);
  } else {
    setup();
  }
})();
