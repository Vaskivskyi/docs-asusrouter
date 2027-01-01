// Device list: search, filter chips and sorting over the device cards
(function () {
  function setup() {
    const toolbar = document.querySelector(".ar-devices-toolbar");
    if (!toolbar) return;
    const flat = document.querySelector(".ar-devices-flat");
    const empty = document.querySelector(".ar-devices-empty");
    const count = toolbar.querySelector(".ar-devices-count");
    const search = toolbar.querySelector("input");
    const sort = toolbar.querySelector("select");
    const chips = Array.from(toolbar.querySelectorAll(".ar-chip"));
    const sections = Array.from(document.querySelectorAll(".ar-devices-gen"));
    // Home grid of each card, so the grouped view can be restored
    const cards = Array.from(document.querySelectorAll(".ar-devices-gen .ar-device-card")).map(
      function (card, index) {
        return { card: card, home: card.parentElement, index: index };
      },
    );
    const total = cards.length;
    const collator = new Intl.Collator(undefined, { numeric: true, sensitivity: "base" });

    function selected(group) {
      return chips
        .filter(function (chip) {
          return chip.dataset.filter === group && chip.getAttribute("aria-pressed") === "true";
        })
        .map(function (chip) {
          return chip.dataset.value;
        });
    }

    // Values of one group: any match; groups: all match
    function matches(card, query, filters) {
      const data = card.dataset;
      if (query && !data.search.includes(query)) return false;
      if (filters.gen.length && !filters.gen.includes(data.gen)) return false;
      if (filters.line.length && !filters.line.includes(data.line)) return false;
      if (filters.status.length && !filters.status.includes(data.status)) return false;
      // Merlin and Gnuton: any match; "Not end of life" narrows them
      const forks = filters.firmware.filter(function (value) {
        return value !== "current";
      });
      if (forks.length && !forks.includes(data.firmware)) return false;
      if (filters.firmware.includes("current") && data.eol) return false;
      return true;
    }

    function byName(a, b) {
      return collator.compare(a.card.dataset.name, b.card.dataset.name);
    }

    const sorters = {
      name: byName,
      // Newest Asus firmware first, devices without a date last
      date: function (a, b) {
        const da = a.card.dataset.date;
        const db = b.card.dataset.date;
        if (da !== db) return da && db ? (da < db ? 1 : -1) : da ? -1 : 1;
        return byName(a, b);
      },
      // Confirmed first
      status: function (a, b) {
        const sa = a.card.dataset.status === "confirmed" ? 0 : 1;
        const sb = b.card.dataset.status === "confirmed" ? 0 : 1;
        return sa - sb || byName(a, b);
      },
    };

    function update() {
      const query = search.value.trim().toLowerCase();
      const filters = {
        gen: selected("gen"),
        line: selected("line"),
        status: selected("status"),
        firmware: selected("firmware"),
      };
      let shown = 0;
      cards.forEach(function (item) {
        item.card.hidden = !matches(item.card, query, filters);
        if (!item.card.hidden) shown += 1;
      });
      const grouped = sort.value === "grouped";
      if (grouped) {
        cards
          .slice()
          .sort(function (a, b) {
            return a.index - b.index;
          })
          .forEach(function (item) {
            item.home.appendChild(item.card);
          });
        // Hide product lines and generations without visible cards
        sections.forEach(function (section) {
          let any = false;
          section.querySelectorAll(".ar-devices-line").forEach(function (group) {
            const visible = group.querySelector(".ar-device-card:not([hidden])") !== null;
            group.hidden = !visible;
            any = any || visible;
          });
          section.hidden = !any;
        });
      } else {
        cards
          .slice()
          .sort(sorters[sort.value])
          .forEach(function (item) {
            flat.appendChild(item.card);
          });
        sections.forEach(function (section) {
          section.hidden = true;
        });
      }
      flat.hidden = grouped || shown === 0;
      empty.hidden = shown !== 0;
      count.textContent =
        shown === total ? total + " devices" : shown + " of " + total + " devices";
    }

    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        const pressed = chip.getAttribute("aria-pressed") === "true";
        chip.setAttribute("aria-pressed", pressed ? "false" : "true");
        update();
      });
    });
    search.addEventListener("input", update);
    sort.addEventListener("change", update);
    toolbar.hidden = false;
    update();
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setup);
  } else {
    setup();
  }
})();
