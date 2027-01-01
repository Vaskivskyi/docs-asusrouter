// Stock firmware versions: a click shows the release notes of Asus
(function () {
  // Next to the assets, on every page depth
  const NOTES = new URL("../notes/", document.currentScript.src);
  const LINK = /https?:\/\/[^\s<>"]+[^\s<>".,;:)\]]/g;
  const files = {};

  function load(slug) {
    files[slug] =
      files[slug] ||
      fetch(new URL(encodeURIComponent(slug) + ".json", NOTES))
        .then(function (response) {
          if (!response.ok) throw new Error(response.status);
          return response.json();
        })
        .catch(function (error) {
          // The next click tries again
          delete files[slug];
          throw error;
        });
    return files[slug];
  }

  function element(name, text, className) {
    const node = document.createElement(name);
    if (text) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function link(href, text) {
    const node = element("a", text);
    node.href = href;
    node.target = "_blank";
    node.rel = "noopener";
    return node;
  }

  // Text of Asus, only its addresses become links
  function body(text) {
    const node = element("div", "", "ar-notes-text");
    let end = 0;
    for (const match of text.matchAll(LINK)) {
      node.append(text.slice(end, match.index), link(match[0], match[0]));
      end = match.index + match[0].length;
    }
    node.append(text.slice(end));
    return node;
  }

  function setup() {
    const buttons = document.querySelectorAll(".ar-notes");
    if (!buttons.length) return;

    const dialog = element("dialog", "", "ar-notes-dialog md-typeset");
    const close = element("button", "×", "ar-notes-close");
    close.type = "button";
    close.setAttribute("aria-label", "Close");
    const title = element("h2");
    title.id = "ar-notes-title";
    dialog.setAttribute("aria-labelledby", title.id);
    const content = element("div", "", "ar-notes-content");
    dialog.append(close, title, content);
    document.body.appendChild(dialog);
    // Only the last click fills the dialog
    let current = 0;

    function show(button) {
      const groups = JSON.parse(button.dataset.notes);
      const version = button.dataset.version;
      const beta = "beta" in button.dataset;
      const id = (current += 1);
      title.textContent = version + (beta ? " Beta" : "");
      content.replaceChildren(element("p", "Loading"));
      dialog.showModal();
      Promise.all(
        groups.map(function (group) {
          return load(group[0]);
        })
      )
        .then(function (found) {
          if (id !== current) return;
          content.replaceChildren();
          found.forEach(function (file, index) {
            const release = file.releases.find(function (item) {
              return item.version === version && Boolean(item.beta) === beta;
            });
            content.append(element("h3", groups[index][1]), body(release.notes));
            const source = element("p", "Source: ", "ar-notes-source");
            source.append(link(file.source, "Asus"));
            content.append(source);
          });
          content.scrollTop = 0;
        })
        .catch(function () {
          if (id === current) {
            content.replaceChildren(element("p", "The release notes could not be loaded"));
          }
        });
    }

    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        show(button);
      });
    });
    close.addEventListener("click", function () {
      dialog.close();
    });
    // Click on the backdrop closes
    dialog.addEventListener("click", function (event) {
      if (event.target === dialog) dialog.close();
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setup);
  } else {
    setup();
  }
})();
