"""Device pages from the device registry.

Replaces ``{{ device <slug> }}`` in Markdown with the page of one device:
header with support facts, gallery, hardware and software, and
``{{ device_list }}`` with the cards of all devices grouped by WiFi
generation and product line, filtered and sorted by ``devices-list.js``. Data comes from ``devices/<slug>.json``, images from ``docs/devices/<slug>/``: ``main.webp``,
``ports-NNN.webp`` and numbered ``NNN.webp``. Values not in the data show as
"Not known". Wired in ``mkdocs.yml`` as a Markdown extension, with
``extensions/`` on ``PYTHONPATH``.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

from device_groups import LINES, WIFI, line, natural
from markdown import Extension
from markdown.preprocessors import Preprocessor

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "devices"
MERLIN_HISTORY = REGISTRY.parent / "merlin"
IMAGES = ROOT / "docs" / "devices"

PLACEHOLDER = re.compile(r"^\{\{ device ([\w()+-]+) \}\}$")
LIST_PLACEHOLDER = "{{ device_list }}"
UNKNOWN = "Not known"
UNKNOWN_HTML = f'<span class="ar-unknown">{UNKNOWN}</span>'
ISSUES = {
    "library": "https://github.com/Vaskivskyi/asusrouter/issues/new/choose",
    "integration": "https://github.com/Vaskivskyi/ha-asusrouter/issues/new/choose",
    "docs": "https://github.com/Vaskivskyi/docs-asusrouter/issues/new/choose",
}

STATUS = {
    "confirmed": ("Confirmed", "Works for users", "good"),
    "expected": ("Expected", "Not yet confirmed by users", "warn"),
    "not_supported": ("Not supported", "Does not work with AsusRouter", "bad"),
}
BANDS = {
    "2ghz": "2.4 GHz",
    "5ghz": "5 GHz",
    "5ghz2": "5 GHz-2",
    "6ghz": "6 GHz",
    "6ghz2": "6 GHz-2",
    "60ghz": "60 GHz",
}
PORTS = {
    "wan": ("material-wan", "WAN"),
    "lan": ("material-ethernet", "LAN"),
    "wanlan": ("material-swap-horizontal", "Combined"),
    "sfp": ("material-ethernet-cable", "SFP+"),
    "moca": ("material-cable-data", "MoCA"),
    "usb": ("material-usb-port", "USB"),
}
ACRONYMS = {
    "dhcp",
    "dmz",
    "ddns",
    "ext2",
    "ext3",
    "ext4",
    "fat32",
    "iptv",
    "l2tp",
    "lan",
    "ntfs",
    "pptp",
    "rtsp",
    "ssh",
    "sip",
    "url",
    "usb",
    "vfat",
    "vlan",
    "wan",
    "wps",
    "wpa",
    "wpa2",
    "wpa3",
}
NAMES = {
    "2ghz": "2.4 GHz",
    "5ghz": "5 GHz",
    "5ghz1": "5 GHz-1",
    "5ghz2": "5 GHz-2",
    "6ghz": "6 GHz",
    "6ghz1": "6 GHz-1",
    "6ghz2": "6 GHz-2",
    "guest_network_pro": "Guest Network Pro",
    "lan_10g": "10G LAN",
    "lan_2500": "2.5G LAN",
    "led": "LED control",
    "aggregation": "Link aggregation",
    "aicloud": "AiCloud",
    "aidisk": "AiDisk",
    "aimesh": "AiMesh",
    "ap": "Access point",
    "assessment": "Router security assessment",
    "auto_update": "Automatic firmware update",
    "backup": "Configuration backup and restore",
    "ad_blocking": "Advertisement blocking",
    "block": "Website and app blocking",
    "content": "Content filter rules",
    "gaming_network": "Gaming network",
    "gtnet": "GTNet",
    "gear_accelerator": "Gear Accelerator",
    "media_bridge": "Media bridge",
    "port_10g": "10G port",
    "sfp": "10G SFP+",
    "wan_10g": "10G WAN",
    "surfshark": "Surfshark",
    "mobile_game_mode": "Mobile Game Mode",
    "owe": "OWE",
    "diagnostics": "Diagnosis tools",
    "dot": "DNS-over-TLS",
    "feedback": "Feedback system",
    "game_boost": "Game Boost",
    "game_radar": "Game Radar",
    "infected_devices": "Infected device blocking",
    "internet_schedule": "Internet schedule",
    "ips": "Two-way IPS",
    "lets_encrypt": "Let's Encrypt",
    "login_captcha": "Login captcha",
    "malicious_sites": "Malicious site blocking",
    "manual_ip": "Manual IP assignment",
    "mu_mimo": "MU-MIMO",
    "new_device_notification": "New device notification",
    "ofdma": "OFDMA",
    "open_nat": "OpenNAT",
    "power_switch": "Power switch",
    "pppoe_relay": "PPPoE relay",
    "radar": "WiFi Radar",
    "networks_per_band": "Networks per band",
    "rog_first": "ROG First",
    "uu_boost": "UU boost",
    "vpn_wifi": "VPN WiFi",
    "wifi_insight": "WiFi insight",
    "wifi_radar": "WiFi Radar",
    "safe_browsing": "Safe browsing",
    "shared_folders": "Shared folder privileges",
    "time_limit": "Connection time limit",
    "tracker_blocking": "Tracker blocking",
    "wtfast": "WTFast",
    "atf": "Airtime fairness",
    "auto_tethering": "Automatic tethering",
    "download_master": "Download Master",
    "dual": "Dual WAN",
    "extender": "Range extender",
    "rgb": "RGB",
    "slide_switch": "Slide switch",
    "wisp": "Public WiFi (WISP)",
    "e_beam": "Explicit beamforming",
    "ftp": "FTP server",
    "h323": "H.323",
    "hfs+": "HFS+",
    "hdd_hibernation": "HDD hibernation",
    "igmp": "IGMP snooping",
    "ipsec": "IPsec",
    "media_server": "Media server",
    "openvpn": "OpenVPN",
    "poe": "PoE",
    "pppoe": "PPPoE",
    "radius": "RADIUS client",
    "real_time": "Real time",
    "safe_remove": "Safe remove",
    "samba": "Samba",
    "schedule": "WiFi schedule",
    "static": "Static IP",
    "time_machine": "Time Machine",
    "u_beam": "Universal beamforming",
    "usb_dongle": "USB modem",
    "usb_tethering": "USB tethering",
    "wireguard": "WireGuard",
    "wifi": "WiFi",
    "wol": "Wake on LAN",
}


def name(key: str) -> str:
    """Display name of a data key."""
    if key in NAMES:
        return NAMES[key]
    if key in ACRONYMS:
        return key.upper()
    return key.replace("_", " ").capitalize()


def names(values: list[str]) -> str:
    """Display names of a list of keys."""
    return ", ".join(name(value) for value in values)


def flags(data: dict[str, Any]) -> str:
    """Names of the true flags of a dict; a number is a limit."""
    parts = []
    for key, value in data.items():
        if value is True:
            parts.append(name(key))
        elif isinstance(value, int) and not isinstance(value, bool) and value:
            parts.append(f"{name(key)} (up to {value})")
    return ", ".join(parts)


def known(value: Any) -> bool:
    """Whether a value carries information."""
    return value not in (None, "", [], {})


def table(rows: list[tuple[str, str]]) -> list[str]:
    """Spec table without a header row; a newline in a value breaks the line."""
    lines = ['<table class="ar-specs">']
    for label, value in rows:
        text = (
            html.escape(value).replace("\n", "<br>") if known(value) else UNKNOWN_HTML
        )
        lines.append(f"<tr><th>{html.escape(label)}</th><td>{text}</td></tr>")
    return [*lines, "</table>", ""]


def section(title: str, body: list[str]) -> list[str]:
    """A tinted page section."""
    return [
        '<div class="ar-section" markdown>',
        "",
        f"## {title}",
        "",
        *body,
        "</div>",
        "",
    ]


# Header


def code(value: str) -> str:
    """Inline code in raw HTML."""
    return f"<code>{html.escape(value)}</code>"


def firmware(slug: str, support: dict[str, Any], merlin: bool) -> list[str]:
    """Firmware card: support status, latest version and date."""
    # eol: false, "global" (Asus EOL list) or "eu" (EOL in the EU only)
    eol = support.get("eol")
    if eol == "eu":
        status, tone = "End of life (EU)", "warn"
    elif eol:
        status, tone = "End of life", "bad"
    elif support.get("latest") or support.get("stable"):
        status, tone = "Supported", "good"
    elif support.get("latest_beta"):
        status, tone = "Beta", "warn"
    elif merlin and support.get("plan"):
        status, tone = "Planned", "warn"
    else:
        status, tone = "Not supported", "bad"
    details = []
    history = support.get("eol_history")
    if eol and history and history[-1]["date"]:
        details.append(f"First seen {html.escape(history[-1]['date'])}")
    if support.get("latest"):
        details.append(f"Latest {code(support['latest'])}")
        if support.get("latest_date"):
            details.append(html.escape(support["latest_date"]))
    if support.get("latest_beta"):
        details.append(f"Beta {code(support['latest_beta'])}")
    if merlin:
        # Gnuton builds Merlin for the models Merlin does not support
        fork = "Gnuton" if support.get("gnuton") else "Merlin"
        return card(
            "material-wizard-hat",
            f"{fork} firmware",
            status,
            details,
            markup=True,
            tone=tone,
            short=f"{fork} FW",
            link="#timeline" if (MERLIN_HISTORY / f"{slug}.json").exists() else "",
            view="fork",
        )
    return card(
        "material-chip",
        "Stock firmware",
        status,
        details,
        markup=True,
        tone=tone,
        short="Stock FW",
        link="#timeline",
        view="stock",
    )


def tested(device: dict[str, Any]) -> list[str]:
    """AsusRouter card: status with the firmware users tested."""
    # Without a status, a listed device is expected to work
    status, note, tone = STATUS[device.get("status") or "expected"]
    details = [note] if note else []
    for kind in ("stock", "merlin"):
        versions = device.get("tested", {}).get(kind, [])
        if versions:
            details.append(f"Tested on {kind}: " + ", ".join(code(v) for v in versions))
    return card(
        "material-check-decagram",
        "AsusRouter",
        status,
        details,
        markup=True,
        tone=tone,
    )


def issues() -> list[str]:
    """Known issues card with report links."""
    links = [
        f'<a href="{url}" rel="nofollow">{label.capitalize()}</a>'
        for label, url in ISSUES.items()
    ]
    return card(
        "material-bug-outline",
        "Known issues",
        "None known",
        ["Report for:", *links],
        markup=True,
    )


def model_label(device: dict[str, Any], default: str = "") -> str:
    """Model with its hardware version, unless the model already names it."""
    model = device["model"]
    hardware = device.get("hardware") or default
    if not hardware or model.endswith(f" {hardware}"):
        return model
    return f"{model} {hardware}"


def variants(device: dict[str, Any]) -> str:
    """Links to the other hardware versions sold under the same name."""
    links = []
    for slug in device.get("variants", []):
        other = json.loads((REGISTRY / f"{slug}.json").read_text(encoding="utf-8"))
        label = model_label(other, "V1")
        links.append(f"[{label}]({slug}.md)")
    return " · Other hardware version: " + ", ".join(links) if links else ""


def header(device: dict[str, Any]) -> list[str]:
    """Picture with name, model names and links; status cards below."""
    slug = device["slug"]
    title = device.get("name") or device["model"]
    model = model_label(device)
    # name_alt: same device under another name, e.g. a special edition box
    models = [
        model,
        *device.get("model_alt", []),
        *device.get("name_alt", []),
        *device.get("bundles", []),
    ]
    lines = ['<div class="ar-device-head" markdown>', ""]
    if (IMAGES / slug / "main.webp").exists():
        lines += [
            (
                f"[![{alt(device, 'main.webp')}]({slug}/main.webp)]({slug}/main.webp)"
                "{ .ar-device-picture .ar-lightbox }"
            ),
            "",
        ]
    else:
        # No device picture: the AsusRouter hero as a placeholder, as on the list
        lines += ["![](../hero.svg){ .ar-device-placeholder }", ""]
    lines += [
        '<div class="ar-device-text" markdown>',
        "",
        f"# {title}",
        "",
        " ".join(f"`{model}`" for model in models)
        + f" · {WIFI.get(device['wifi'], UNKNOWN)}"
        + variants(device),
        "{ .ar-device-models }",
        "",
    ]
    links = []
    if device["links"].get("asus"):
        links.append(f"[Official page]({device['links']['asus']}){{ .md-button }}")
    if device["links"].get("amazon"):
        links.append(
            f"[Find it on Amazon]({device['links']['amazon']})"
            '{ .md-button rel="nofollow sponsored" }[^amazon]'
        )
    if links:
        lines += [" ".join(links), "{ .ar-device-links }", ""]
    statuses = cards(
        [
            firmware(device["slug"], device["support"].get("stock", {}), False),
            firmware(device["slug"], device["support"].get("merlin", {}), True),
            tested(device),
            issues(),
        ]
    )
    return [*lines, "</div>", "", "</div>", "", *statuses]


def full_name(device: dict[str, Any]) -> str:
    """Name with the brand, for picture descriptions."""
    title = device.get("name") or device["model"]
    return title if title.lower().startswith("asus") else f"Asus {title}"


def alt(device: dict[str, Any], picture: str) -> str:
    """Picture description from its file name."""
    stem = picture.removesuffix(".webp")
    if stem == "main":
        return full_name(device)
    if stem.startswith("ports-"):
        number = int(stem.removeprefix("ports-"))
        return f"{full_name(device)} ports" + (f" {number}" if number > 1 else "")
    return f"{full_name(device)} picture {int(stem)}"


def strip(device: dict[str, Any], pattern: str, css: str) -> list[str]:
    """Row of pictures whose file names match, opening in the lightbox."""
    slug = device["slug"]
    folder = IMAGES / slug
    files = sorted(p.name for p in folder.glob("*.webp")) if folder.exists() else []
    pictures = [f for f in files if re.fullmatch(pattern, f)]
    if not pictures:
        return []
    links = [
        f'[![{alt(device, f)}]({slug}/{f}){{ loading="lazy" }}]({slug}/{f})'
        for f in pictures
    ]
    return [
        f'<div class="{css} ar-lightbox" markdown>',
        "",
        *links,
        "",
        "</div>",
        "",
    ]


# Hardware


def card(
    icon: str,
    label: str,
    value: str,
    details: list[str],
    *,
    markup: bool = False,
    tone: str = "",
    short: str = "",
    link: str = "",
    view: str = "",
) -> list[str]:
    """One spec card: icon and label, big value, detail lines (HTML if markup).

    ``tone`` colours the value: ``good``, ``warn`` or ``bad``. ``short`` is
    the label shown when the card is too narrow for the full one. ``link``
    makes the whole card a link, ``view`` is what the timeline shows then.
    """
    if known(value):
        value_html = f'<span class="ar-spec-value">{html.escape(value)}</span>'
    else:
        value_html = f'<span class="ar-spec-value ar-unknown">{UNKNOWN}</span>'
    modifier = f" ar-spec-card--{tone}" if tone else ""
    if link:
        shown = f' data-timeline-view="{view}"' if view else ""
        value_html = f'<a class="ar-spec-link" href="{link}"{shown}>{value_html}</a>'
        modifier += " ar-spec-card--link"
    label_html = html.escape(label)
    if short:
        label_html = (
            f'<span class="ar-label-full">{label_html}</span>'
            f'<span class="ar-label-short">{html.escape(short)}</span>'
        )
    return [
        f'<div class="ar-spec-card{modifier}" markdown>',
        "",
        f'<span class="ar-spec-label">:{icon}: {label_html}</span>',
        value_html,
        *(
            f'<span class="ar-spec-detail">{d if markup else html.escape(d)}</span>'
            for d in details
        ),
        "",
        "</div>",
    ]


def cards(items: list[list[str]]) -> list[str]:
    """A responsive row of spec cards."""
    if not items:
        return []
    return [
        '<div class="ar-spec-cards" markdown>',
        "",
        *(line for item in items for line in item),
        "",
        "</div>",
        "",
    ]


def bands(specs: dict[str, Any]) -> list[list[str]]:
    """One card per band: speed on top, radio details below."""
    items = []
    for band, data in specs.get("wifi", {}).items():
        mimo = data.get("mu-mimo", {})
        details = []
        if mimo.get("tx") and mimo.get("rx"):
            details.append(f"{mimo['tx']}×{mimo['rx']} MU-MIMO")
        if data.get("modulation"):
            details.append(data["modulation"])
        if data.get("bandwidth"):
            details.append("/".join(str(b) for b in data["bandwidth"]) + " MHz")
        rate = f"{data['speed']} Mb/s" if data.get("speed") else ""
        label = BANDS.get(band, band)
        # The first of two bands of a kind is -1, as the second is -2
        if f"{band}2" in specs.get("wifi", {}):
            label += "-1"
        items.append(card("material-wifi", label, rate, details))
    return items


def system(specs: dict[str, Any], processor: str = "CPU") -> list[str]:
    """Processor, RAM and storage cards of a board."""
    cpu = specs.get("cpu", {})
    cpu_value = ""
    if cpu.get("frequency"):
        cpu_value = f"{cpu['frequency']} {cpu.get('frequency_units', '')}".strip()
    cores = cpu.get("cores")
    cpu_details = [f"{cores} core" + ("s" if cores > 1 else "")] if cores else []
    if cpu.get("model"):
        cpu_details.insert(0, cpu["model"])
    ram = specs.get("ram", {})
    flash = specs.get("flash", {})
    return cards(
        [
            card("material-cpu-64-bit", processor, cpu_value, cpu_details),
            card(
                "material-memory",
                "RAM",
                size(ram),
                [ram["type"]] if ram.get("type") else [],
            ),
            card("material-sd", "Storage", size(flash), ["Flash"] if flash else []),
        ]
    )


def size(data: dict[str, Any]) -> str:
    """Capacity with units."""
    return (
        f"{data['capacity']} {data.get('units', '')}".strip()
        if data.get("capacity")
        else ""
    )


def speed(mbps: str) -> str:
    """Port speed in Mb/s or Gb/s."""
    value = int(mbps)
    return f"{value / 1000:g} Gb/s" if value >= 1000 else f"{value} Mb/s"


def gallery(device: dict[str, Any]) -> list[str]:
    """Numbered pictures under the header."""
    return strip(device, r"\d+\.webp", "ar-gallery")


def ports(device: dict[str, Any]) -> list[str]:
    """Ports section: one card per port type, then the port pictures."""
    data = device.get("specs", {}).get("ports", {})
    items = []
    for kind, (icon, label) in PORTS.items():
        rates = {rate: count for rate, count in data.get(kind, {}).items() if count}
        if not rates:
            continue
        total = sum(rates.values())
        details = [
            f"{count} × {f'USB {rate}' if kind == 'usb' else speed(rate)}"
            for rate, count in rates.items()
        ]
        items.append(
            card(icon, label, f"{total} port{'s' if total > 1 else ''}", details)
        )
    pictures = strip(device, r"ports-\d+\.webp", "ar-port-pictures")
    return section("Ports", [*(cards(items) or [UNKNOWN_HTML, ""]), *pictures])


def wireless(device: dict[str, Any]) -> list[str]:
    """WiFi section: band cards, then standard and antennas, none for wired devices."""
    if device["wifi"] == "wired":
        return []
    specs = device.get("specs", {})
    segment = specs.get("segment", "")
    standard = card(
        "material-wifi-star",
        "Standard",
        WIFI.get(device.get("wifi", ""), ""),
        [f"Class {segment}"] if segment else [],
    )
    antenna = specs.get("antenna", {})
    count = (antenna.get("internal") or 0) + (antenna.get("external") or 0)
    details = []
    if antenna:
        details.append(f"{antenna.get('internal') or 0} internal")
        removable = ", removable" if antenna.get("removable") else ""
        details.append(f"{antenna.get('external') or 0} external{removable}")
    antennas = card(
        "material-antenna",
        "Antennas",
        f"{count} antenna{'s' if count != 1 else ''}" if antenna else "",
        details,
    )
    return section("WiFi", [*cards(bands(specs)), *cards([standard, antennas])])


def hardware(device: dict[str, Any]) -> list[str]:
    """Hardware section: CPU, RAM and storage; power, size and weight."""
    specs = device.get("specs", {})
    dims = specs.get("dimensions", {})
    size_text = ""
    if dims.get("length"):
        unit = dims.get("units", "")
        size_text = f"{dims['length']} × {dims['width']} × {dims['height']} {unit}"
    weight = ""
    if dims.get("weight"):
        weight = f"{dims['weight']} {dims.get('weight_units', '')}".strip()
    power = specs.get("power", {})
    outputs = power.get("output", [])
    power_details = [f"or {value}" for value in outputs[1:]]
    if power.get("input"):
        power_details.append(f"Input {power['input']}")
    # Devices powered straight from the mains have no adapter output
    power_value = (
        outputs[0] if outputs else ("Built-in" if power.get("builtin") else "")
    )
    body = cards(
        [
            card("material-power-plug", "Power", power_value, power_details),
            card(
                "material-ruler-square",
                "Size",
                size_text,
                ["L × W × H"] if size_text else [],
            ),
            card("material-weight-gram", "Weight", weight, []),
        ]
    )
    # A separate AI board (GT-BE19000AI) has its own MPU, RAM and storage
    ai_board = specs.get("ai_board")
    if ai_board:
        body += ["### AI board", "", *system(ai_board, "MPU")]
    return section("Hardware", [*system(specs), *body])


def counted(values: list[str], single: str, plural: str) -> str:
    """Count with a noun, empty for an empty list."""
    if not values:
        return ""
    return f"{len(values)} {single if len(values) == 1 else plural}"


def led_card(leds: list[Any]) -> list[str]:
    """LED card; an entry is a name or [name, count] for several of a kind."""
    counts = [(entry, 1) if isinstance(entry, str) else tuple(entry) for entry in leds]
    total = sum(count for _, count in counts)
    value = f"{total} LED{'s' if total != 1 else ''}" if total else ""
    details = [
        name(key) if count == 1 else f"{count} × {name(key)}" for key, count in counts
    ]
    return card("material-led-on", "LED", value, details)


def other(device: dict[str, Any]) -> list[str]:
    """Other section: buttons, LED and Aura."""
    specs = device.get("specs", {})
    buttons = specs.get("buttons", [])
    leds = specs.get("led", [])
    # Aura: false, true or {"zones": N}; zones shown when known
    aura = specs.get("aura")
    zones = aura.get("zones") if isinstance(aura, dict) else None
    if zones:
        aura_value = f"{zones} zone{'s' if zones != 1 else ''}"
    elif aura is None:
        aura_value = ""
    else:
        aura_value = "Supported" if aura or isinstance(aura, dict) else "No"
    body = cards(
        [
            card(
                "material-gesture-tap-button",
                "Buttons",
                counted(buttons, "button", "buttons"),
                [name(b) for b in buttons],
            ),
            led_card(leds),
            card("material-palette", "Aura RGB", aura_value, []),
        ]
    )
    return section("Other", body)


# Software


def software(device: dict[str, Any]) -> list[str]:
    """Software features table."""
    f = device.get("features", {})

    def supported(value: Any) -> str:
        if isinstance(value, dict):
            return flags(value) or "Supported"
        if value is True:
            return "Supported"
        if value is False:
            return "No"
        return ""

    # True means supported, with no known rule limits
    firewall = f.get("firewall") or {}
    if firewall is True:
        firewall = {}
    firewall_text = ", ".join(
        f"{count} {label}"
        for key, label in (
            ("keyword", "keyword"),
            ("service", "network service"),
            ("url", "URL"),
        )
        if (count := firewall.get(key))
    )
    if firewall_text:
        firewall_text = f"Up to {firewall_text} filter rules"
    elif f.get("firewall") is True:
        firewall_text = "Supported"

    wifi_security = f.get("security", {}).get("wifi", {})
    security = []
    if wifi_security.get("wpa_personal"):
        security.append(names(wifi_security["wpa_personal"]) + " Personal")
    if wifi_security.get("wpa_enterprise"):
        security.append(names(wifi_security["wpa_enterprise"]) + " Enterprise")
    if wifi_security.get("open"):
        security.append("Open and OWE" if wifi_security.get("owe") else "Open")
    security_flags = flags(f.get("security", {}))
    if security_flags:
        security.append(security_flags)

    aiprotection = f.get("aiprotection", {})
    aiprotection_text = ""
    if aiprotection:
        rest = flags({k: v for k, v in aiprotection.items() if k != "pro"})
        title = "AiProtection Pro" if aiprotection.get("pro") else "AiProtection"
        aiprotection_text = title + (f": {rest}" if rest else "")

    vpn = f.get("vpn", {})
    vpn_parts = []
    if vpn.get("client"):
        vpn_parts.append("Client: " + names(vpn["client"]))
    if vpn.get("server"):
        vpn_parts.append("Server: " + names(vpn["server"]))
    extras = [
        label
        for key, label in (
            ("fusion", "VPN Fusion"),
            ("instant_guard", "Instant Guard"),
            ("surfshark", "Surfshark"),
            ("nordvpn", "NordVPN"),
        )
        if vpn.get(key)
    ]
    if extras:
        vpn_parts.append(", ".join(extras))

    traffic = f.get("traffic_control", {})
    traffic_parts = []
    # Newer models name it Adaptive QoE
    for key, title in (("aqos", "Adaptive QoS"), ("aqoe", "Adaptive QoE")):
        if traffic.get(key):
            # True means supported, with no known details
            adaptive = flags(traffic[key]) if isinstance(traffic[key], dict) else ""
            traffic_parts.append(title + (f": {adaptive}" if adaptive else ""))
    qos = traffic.get("qos")
    if qos:
        # A number is the rule limit
        rules = f" (up to {qos} rules)" if qos is not True else ""
        traffic_parts.append(f"Traditional QoS{rules}")
    if traffic.get("monitor") is True:
        traffic_parts.append("Traffic monitor")
    elif traffic.get("monitor"):
        traffic_parts.append("Traffic monitor: " + names(traffic["monitor"]))
    if traffic.get("analyzer") is True:
        traffic_parts.append("Traffic analyzer")
    elif traffic.get("analyzer"):
        periods = names(traffic["analyzer"].get("period", []))
        history = ", website history" if traffic["analyzer"].get("history") else ""
        traffic_parts.append(
            "Traffic analyzer" + (f": {periods}" if periods else "") + history
        )

    wan = f.get("wan", {})
    wan_parts = []
    if wan.get("type"):
        wan_parts.append("Connection: " + names(wan["type"]))
    wan_keys = ("dual", "aggregation", "usb_dongle", "usb_tethering", "dmz", "ddns")
    wan_flags = flags({key: wan.get(key) for key in wan_keys})
    if wan_flags:
        wan_parts.append(wan_flags)
    if wan.get("nat_passthrough"):
        wan_parts.append("NAT passthrough: " + names(wan["nat_passthrough"]))
    # A number is the rule limit, True means supported with no known limit
    for key, label in (
        ("forwarding", "port forwarding"),
        ("triggering", "port triggering"),
    ):
        if wan.get(key) is True:
            wan_parts.append(label.capitalize())
        elif wan.get(key):
            wan_parts.append(f"Up to {wan[key]} {label} rules")

    wifi_features = f.get("wifi", {})
    wifi_parts = []
    if wifi_features.get("ssid") == "utf8":
        wifi_parts.append("UTF-8 SSID")
    if wifi_features.get("mac_filter") is True:
        wifi_parts.append("MAC filter")
    elif wifi_features.get("mac_filter"):
        wifi_parts.append(f"MAC filter up to {wifi_features['mac_filter']} devices")
    rest = flags({k: v for k, v in wifi_features.items() if k != "mac_filter"})
    if rest:
        wifi_parts.append(rest)

    usb = f.get("usb", {})
    usb_parts = []
    if usb.get("fs"):
        usb_parts.append("File systems: " + names(usb["fs"]))
    usb_flags = flags(usb)
    if usb_flags:
        usb_parts.append(usb_flags)

    usb_ports = device.get("specs", {}).get("ports", {}).get("usb")
    if usb_ports is not None and not any(usb_ports.values()) and not usb_parts:
        usb_parts = ["No USB port"]

    groups = {
        "General": [
            ("Operating modes", names(f.get("modes", []))),
            ("AiMesh", flags(f.get("aimesh", {}))),
        ],
        "Network": [
            ("LAN", flags(f.get("lan", {}))),
            ("WAN", "\n".join(wan_parts)),
            ("WiFi", "\n".join(wifi_parts)),
            ("Guest network", supported(f.get("guest_network"))),
            ("VPN", "\n".join(vpn_parts)),
            ("Traffic control", "\n".join(traffic_parts)),
        ],
        "Protection": [
            ("Security", "\n".join(security)),
            ("AiProtection", aiprotection_text),
            ("Firewall", firewall_text),
            ("Parental control", supported(f.get("parental_control"))),
        ],
        "Other": [
            ("USB", "\n".join(usb_parts)),
            # An empty list means the device has no gaming features
            ("Gaming", names(f["game"]) or "None" if "game" in f else ""),
            ("Administration", names(f.get("administration", []))),
        ],
    }
    body = []
    # Extenders lack most router features, wired devices the WiFi ones: show only
    # what is known
    if device.get("type") == "extender" or device["wifi"] == "wired":
        groups = {
            title: kept
            for title, rows in groups.items()
            if (kept := [row for row in rows if known(row[1])])
        }
    for title, rows in groups.items():
        body += [f"### {title}", "", *table(rows)]
    return section("Software", body)


def render(slug: str) -> list[str]:
    """Markdown lines of a device page."""
    device = json.loads((REGISTRY / f"{slug}.json").read_text(encoding="utf-8"))
    return [
        *header(device),
        *gallery(device),
        '<div class="ar-device-columns" markdown>',
        "<div markdown>",
        "",
        *wireless(device),
        *ports(device),
        *hardware(device),
        *other(device),
        "</div>",
        "",
        '<div class="ar-device-side" markdown>',
        "",
        # Filled by firmware_history.py
        *section("Timeline", [f"{{{{ device_timeline {slug} }}}}", ""]),
        "</div>",
        "</div>",
        "",
        *software(device),
        *(
            [
                "[^amazon]: As an Amazon Associate I earn from qualifying purchases",
                "",
            ]
            if device["links"].get("amazon")
            else []
        ),
        "!!! note",
        (
            "    Specifications may be incomplete or out of date. Corrections are "
            "welcome as a [docs issue]"
            "(https://github.com/Vaskivskyi/docs-asusrouter/issues/new/choose)"
        ),
        "",
    ]


def merlin_fork(device: dict[str, Any]) -> str:
    """Merlin or Gnuton when a current build exists, else empty."""
    merlin = device["support"].get("merlin", {})
    if merlin.get("eol") or not (
        merlin.get("latest") or merlin.get("stable") or merlin.get("latest_beta")
    ):
        return ""
    return "gnuton" if merlin.get("gnuton") else "merlin"


def tag(text: str, tone: str = "", title: str = "") -> str:
    """Small label on a device card."""
    modifier = f" ar-tag--{tone}" if tone else ""
    hint = f' title="{html.escape(title)}"' if title else ""
    return f'<span class="ar-tag{modifier}"{hint}>{html.escape(text)}</span>'


def support_tags(device: dict[str, Any]) -> list[str]:
    """Badges: AsusRouter, Asus firmware, Merlin or Gnuton."""
    status = device.get("status") or "expected"
    label, note, tone = STATUS[status]
    tags = [tag(f"AsusRouter {label.lower()}", tone, note)]
    eol = device["support"].get("stock", {}).get("eol")
    if eol == "eu":
        tags.append(tag("Asus EOL (EU)", "warn", "End of life in the EU"))
    elif eol:
        tags.append(tag("Asus EOL", "bad", "End of life"))
    else:
        tags.append(tag("Asus firmware", "good", "Supported by Asus"))
    merlin = device["support"].get("merlin", {})
    # Gnuton builds Merlin for the models Merlin does not support
    fork = "Gnuton" if merlin.get("gnuton") else "Merlin"
    if merlin.get("eol"):
        tags.append(tag(f"{fork} EOL", "bad", "End of life"))
    elif merlin.get("latest") or merlin.get("stable"):
        tags.append(tag(fork, "good", f"Supported by {fork}"))
    elif merlin.get("latest_beta"):
        tags.append(tag(f"{fork} beta", "warn", "Beta builds only"))
    return tags


def search_text(device: dict[str, Any]) -> str:
    """All names of a device, lower case, for the search fields."""
    title = device.get("name") or device["model"]
    other = [*device.get("model_alt", []), *device.get("name_alt", [])]
    return " ".join([title, device["model"], *other]).lower()


def device_card(device: dict[str, Any]) -> str:
    """One device card in raw HTML, with data attributes for the filters."""
    slug = device["slug"]
    title = device.get("name") or device["model"]
    other = [*device.get("model_alt", []), *device.get("name_alt", [])]
    status = device.get("status") or "expected"
    stock = device["support"].get("stock", {})
    eol = stock.get("eol") or ""
    fork = merlin_fork(device)
    attrs = {
        "data-name": title,
        "data-search": search_text(device),
        "data-gen": device["wifi"],
        "data-line": line(device),
        "data-status": status,
        "data-firmware": fork,
        "data-eol": eol,
        "data-date": stock.get("latest_date", ""),
    }
    out = [
        '<div class="ar-device-card" '
        + " ".join(f'{k}="{html.escape(v)}"' for k, v in attrs.items())
        + ">"
    ]
    if (IMAGES / slug / "main.webp").exists():
        picture = (
            f'<img src="{slug}/main.webp" alt="{html.escape(full_name(device))}" '
            'loading="lazy">'
        )
    else:
        # No device picture: the AsusRouter hero as a placeholder
        picture = '<img class="ar-device-card-placeholder" src="../hero.svg" alt="">'
    out.append(
        f'<a class="ar-device-card-picture" href="{slug}/" tabindex="-1" '
        f'aria-hidden="true">{picture}</a>'
    )
    out.append(
        f'<a class="ar-device-card-name" href="{slug}/">{html.escape(title)}</a>'
    )
    out.append(
        '<span class="ar-device-card-tags">' + "".join(support_tags(device)) + "</span>"
    )
    # Every card has the same rows, empty or not, so rows align across cards
    amazon = device["links"].get("amazon")
    buy = (
        f'<a href="{html.escape(amazon)}" rel="nofollow sponsored">'
        "Find it on Amazon</a>"
        if amazon
        else "<span></span>"
    )
    out.append(
        f'<span class="ar-device-card-footer">{buy}'
        f"{tag(WIFI.get(device['wifi'], UNKNOWN))}</span>"
    )
    out.append(
        '<span class="ar-device-card-models">'
        + "".join(code(name) for name in other)
        + "</span>"
    )
    out.append("</div>")
    return "".join(out)


def toolbar(devices: list[dict[str, Any]]) -> list[str]:
    """Search, filter and sort controls, shown by devices-list.js."""

    def chips(group: str, label: str, values: list[tuple[str, str]]) -> str:
        buttons = "".join(
            f'<button type="button" class="ar-chip" data-filter="{group}" '
            f'data-value="{value}" aria-pressed="false">{html.escape(text)}</button>'
            for value, text in values
        )
        return (
            f'<div class="ar-devices-filter" role="group" aria-label="{label}">'
            f'<span class="ar-devices-filter-label">{label}</span>{buttons}</div>'
        )

    present = {d["wifi"] for d in devices}
    lines_present = {line(d) for d in devices}
    return [
        '<div class="ar-devices-toolbar" hidden>',
        (
            '<div class="ar-devices-controls">'
            '<label class="ar-devices-search"><span class="md-visually-hidden">'
            "Search devices</span>"
            '<input type="search" placeholder="Search models" autocomplete="off">'
            "</label>"
            '<label class="ar-devices-sort">Sort '
            "<select>"
            '<option value="grouped">By WiFi generation</option>'
            '<option value="name">By name</option>'
            '<option value="date">By latest firmware</option>'
            '<option value="status">By status</option>'
            "</select></label>"
            '<p class="ar-devices-count" aria-live="polite"></p></div>'
        ),
        '<div class="ar-devices-filters">',
        chips(
            "gen",
            "WiFi",
            [(key, label) for key, label in WIFI.items() if key in present],
        ),
        chips(
            "line", "Line", [(name, name) for name in LINES if name in lines_present]
        ),
        chips("status", "Status", [(key, value[0]) for key, value in STATUS.items()]),
        chips(
            "firmware",
            "Firmware",
            [
                ("merlin", "Merlin"),
                ("gnuton", "Gnuton"),
                ("current", "Not end of life"),
            ],
        ),
        "</div>",
        "</div>",
        "",
    ]


def device_list() -> list[str]:
    """Device cards grouped by WiFi generation, then by product line."""
    devices = [
        json.loads(path.read_text(encoding="utf-8")) for path in REGISTRY.glob("*.json")
    ]
    lines = toolbar(devices)
    for key, label in WIFI.items():
        group = [d for d in devices if d["wifi"] == key]
        if not group:
            continue
        lines += ['<section class="ar-devices-gen" markdown>', "", f"## {label}", ""]
        for name in LINES:
            members = sorted((d for d in group if line(d) == name), key=natural)
            if not members:
                continue
            lines += [
                '<div class="ar-devices-line" markdown>',
                "",
                f"### {name}",
                "",
                '<div class="ar-device-grid">'
                + "".join(device_card(d) for d in members)
                + "</div>",
                "",
                "</div>",
                "",
            ]
        lines += ["</section>", ""]
    return [
        *lines,
        '<div class="ar-device-grid ar-devices-flat" hidden></div>',
        "",
        '<p class="ar-devices-empty" hidden>No devices match the filters</p>',
        "",
        (
            "Amazon links are affiliate links: as an Amazon Associate I earn from "
            "qualifying purchases"
        ),
        "{ .ar-devices-note }",
        "",
    ]


class DevicePreprocessor(Preprocessor):
    """Replace device placeholders."""

    def run(self, lines: list[str]) -> list[str]:
        out: list[str] = []
        for text in lines:
            if text.strip() == LIST_PLACEHOLDER:
                out += device_list()
                continue
            match = PLACEHOLDER.match(text.strip())
            out += render(match.group(1)) if match else [text]
        return out


class DeviceExtension(Extension):
    """Register the device preprocessor."""

    def extendMarkdown(self, md) -> None:
        # Before any other preprocessor, so the result is plain Markdown
        md.preprocessors.register(DevicePreprocessor(md), "device", 1000)


def makeExtension(**kwargs) -> DeviceExtension:
    return DeviceExtension(**kwargs)
