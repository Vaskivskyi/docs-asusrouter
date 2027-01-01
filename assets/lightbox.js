// Device pictures open in a dialog on the same page: arrows or keys move, Esc closes
(function () {
  function setup() {
    const links = Array.from(
      document.querySelectorAll(".ar-lightbox a, a.ar-lightbox")
    );
    if (!links.length) return;

    const dialog = document.createElement("dialog");
    dialog.className = "ar-lightbox-dialog";
    dialog.innerHTML =
      '<img alt="">' +
      '<button class="ar-lightbox-prev" aria-label="Previous">‹</button>' +
      '<button class="ar-lightbox-next" aria-label="Next">›</button>' +
      '<button class="ar-lightbox-close" aria-label="Close">×</button>';
    document.body.appendChild(dialog);
    const image = dialog.querySelector("img");
    let index = 0;

    function show(i) {
      index = (i + links.length) % links.length;
      image.src = links[index].href;
    }

    links.forEach((link, i) =>
      link.addEventListener("click", (event) => {
        event.preventDefault();
        show(i);
        dialog.showModal();
      })
    );
    dialog.querySelector(".ar-lightbox-prev").onclick = () => show(index - 1);
    dialog.querySelector(".ar-lightbox-next").onclick = () => show(index + 1);
    dialog.querySelector(".ar-lightbox-close").onclick = () => dialog.close();
    // Click on the backdrop closes
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close();
    });
    dialog.addEventListener("keydown", (event) => {
      if (event.key === "ArrowLeft") show(index - 1);
      if (event.key === "ArrowRight") show(index + 1);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setup);
  } else {
    setup();
  }
})();
