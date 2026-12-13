"""Write redirects from the former ``.html`` page URLs to directory URLs.

The site used to serve pages as ``/devices/GT-BE98.html``. With directory URLs
the page is ``/devices/GT-BE98/``. For every ``<page>/index.html`` in the built
site, write ``<page>.html`` pointing at ``<page>/``, unless that file exists.

Run after the build: ``uv run python scripts/html_redirects.py``
"""

from __future__ import annotations

from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent.parent / "dist"

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Redirecting...</title>
<link rel="canonical" href="{target}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}" + location.search + location.hash)</script>
</head>
<body>
<a href="{target}">Redirecting...</a>
</body>
</html>
"""


def main() -> None:
    """Write one redirect per directory page."""
    written = 0
    for index in sorted(SITE_DIR.rglob("index.html")):
        page = index.parent
        if page == SITE_DIR:
            continue
        redirect = page.with_name(f"{page.name}.html")
        if redirect.exists():
            continue
        redirect.write_text(TEMPLATE.format(target=f"{page.name}/"), encoding="utf-8")
        written += 1
    print(f"Wrote {written} redirects")


if __name__ == "__main__":
    main()
