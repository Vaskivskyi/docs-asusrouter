"""VuePress-compatible heading slugify.

Keeps existing intra-doc anchor links working after the VuePress migration.
VuePress collapses whitespace, underscores, dots and slashes to a single dash
and drops other punctuation, e.g.:

    ``ColorRGB.from_rgb()``        -> colorrgb-from-rgb
    ``{device}_{interface}_download`` -> device-interface-download
    ``Hostname / device_tracker name`` -> hostname-device-tracker-name
    ``6 GHz WLANs``                -> 6-ghz-wlans

Python-Markdown's default slugify keeps underscores and drops dots without a
separator, which would break those links. Wired in ``mkdocs.yml`` through the
``toc`` extension ``slugify`` option, with ``extensions/`` on ``PYTHONPATH``.
"""

import re

_SEP_CHARS = re.compile(r"[\s_./]+")


def vuepress_slugify(value: str, separator: str) -> str:
    """Reproduce VuePress' heading slug from cleaned heading text."""
    value = value.strip().lower()
    value = _SEP_CHARS.sub(separator, value)
    # Drop anything that is not a-z, 0-9 or the separator.
    value = re.sub(r"[^a-z0-9" + re.escape(separator) + r"]", "", value)
    # Collapse repeated separators and trim.
    value = re.sub(re.escape(separator) + r"{2,}", separator, value)
    return value.strip(separator)
