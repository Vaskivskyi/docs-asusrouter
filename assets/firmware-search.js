// Firmware and end of life pages: search over the device tables
(function () {
  // GT-AX11000 Pro, gt-ax11000_pro and ax11000pro are the same
  function plain(text) {
    return text.toLowerCase().replace(/[^a-z0-9]/g, "");
  }

  function setup() {
    const column = document.querySelector(".ar-firmware-columns > div:last-child");
    const first = column && column.querySelector("h3");
    if (!first) return;
    const headings = Array.from(column.querySelectorAll("h3"));
    const years = Array.from(column.querySelectorAll("table")).map(function (table, index) {
      return {
        heading: headings[index],
        table: table,
        rows: Array.from(table.querySelectorAll("tbody tr")).map(function (row) {
          return { row: row, names: plain(row.querySelector("[data-search]").dataset.search) };
        }),
      };
    });

    const search = document.createElement("label");
    search.className = "ar-firmware-search";
    search.innerHTML =
      '<span class="md-visually-hidden">Search devices</span>' +
      '<input type="search" placeholder="Search models" autocomplete="off">';
    const empty = document.createElement("p");
    empty.className = "ar-devices-empty";
    empty.setAttribute("aria-live", "polite");
    first.before(search, empty);

    const input = search.querySelector("input");
    input.addEventListener("input", function () {
      const query = plain(input.value);
      let found = false;
      years.forEach(function (year) {
        let any = false;
        year.rows.forEach(function (item) {
          item.row.hidden = !item.names.includes(query);
          any = any || !item.row.hidden;
        });
        // The theme wraps wide tables after this script
        const box = year.table.closest(".md-typeset__scrollwrap") || year.table;
        box.hidden = year.heading.hidden = !any;
        found = found || any;
      });
      empty.textContent = found ? "" : "No devices match";
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setup);
  } else {
    setup();
  }
})();
