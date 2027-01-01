// Device timeline: firmware to show, and a button for the older part on phones
(function () {
  const SHORT = "ar-timeline-scroll--short";

  function setup() {
    const timeline = document.querySelector(".ar-timeline--device");
    if (!timeline) return;
    const scroll = timeline.parentElement;
    const older = document.querySelector(".ar-timeline-older");
    const buttons = Array.from(document.querySelectorAll(".ar-timeline-switch [data-view]"));
    let expanded = false;

    // Hidden by the styles on wide screens, where the timeline scrolls
    function shorten() {
      if (expanded) return;
      scroll.classList.add(SHORT);
      const fits = scroll.scrollHeight <= scroll.clientHeight + 1;
      scroll.classList.toggle(SHORT, !fits);
      older.hidden = fits;
    }

    function show(view) {
      timeline.dataset.view = view;
      buttons.forEach(function (button) {
        button.setAttribute("aria-pressed", String(button.dataset.view === view));
      });
      scroll.scrollTop = 0;
      shorten();
    }

    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        show(button.dataset.view);
      });
    });
    // The firmware cards at the top of the page
    document.querySelectorAll("[data-timeline-view]").forEach(function (link) {
      link.addEventListener("click", function () {
        if (buttons.length) show(link.dataset.timelineView);
      });
    });
    older.addEventListener("click", function () {
      expanded = true;
      scroll.classList.remove(SHORT);
      older.hidden = true;
    });
    shorten();
    // The device was turned or the window resized
    window.addEventListener("resize", shorten);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setup);
  } else {
    setup();
  }
})();
