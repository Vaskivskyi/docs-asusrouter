// Latest release, stars and forks for each repository in the header and the mobile menu,
// in the same markup as the theme's own source widget
(() => {
  const CACHE_PREFIX = "ar-repo-stats:";

  const format = (value) =>
    value >= 1000 ? `${(value / 1000).toFixed(1).replace(/\.0$/, "")}k` : `${value}`;

  const fetchJson = (url) =>
    fetch(url).then((response) => (response.ok ? response.json() : null));

  // One request per repository, though its links show in the header and the mobile menu
  const pending = new Map();

  const fetchStats = (repo) => {
    if (!pending.has(repo)) {
      pending.set(repo, loadStats(repo));
    }
    return pending.get(repo);
  };

  const loadStats = async (repo) => {
    const key = CACHE_PREFIX + repo;
    const cached = sessionStorage.getItem(key);
    if (cached) {
      return JSON.parse(cached);
    }
    const base = `https://api.github.com/repos/${repo}`;
    const [info, release] = await Promise.all([
      fetchJson(base),
      fetchJson(`${base}/releases/latest`),
    ]);
    if (!info) {
      return null;
    }
    const stats = {
      version: release ? release.tag_name : null,
      stars: info.stargazers_count,
      forks: info.forks_count,
    };
    sessionStorage.setItem(key, JSON.stringify(stats));
    return stats;
  };

  const render = (link, stats) => {
    if (link.querySelector(".md-source__facts")) {
      return;
    }
    const facts = document.createElement("ul");
    facts.className = "md-source__facts";
    const add = (type, text) => {
      const fact = document.createElement("li");
      fact.className = `md-source__fact md-source__fact--${type}`;
      fact.textContent = text;
      facts.appendChild(fact);
    };
    if (stats.version) {
      add("version", stats.version);
    }
    add("stars", format(stats.stars));
    add("forks", format(stats.forks));
    link.querySelector(".md-source__repository").appendChild(facts);
  };

  const update = () => {
    document.querySelectorAll("[data-ar-repo]").forEach((link) => {
      fetchStats(link.dataset.arRepo)
        .then((stats) => stats && render(link, stats))
        .catch(() => {});
    });
  };

  // Instant navigation keeps the header, plain loads run once
  if (typeof document$ !== "undefined") {
    document$.subscribe(update);
  } else {
    document.addEventListener("DOMContentLoaded", update);
  }
})();
