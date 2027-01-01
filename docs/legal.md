---
title: Legal
hide:
  - navigation
  - toc
---

# Legal

## AsusRouter projects

AsusRouter is a collection of open-source projects to monitor and control network devices from Python and from Home Assistant. It is a free-time project of a single author. All parts are published under the Apache License 2.0:

- Python library: [GitHub repository](https://github.com/Vaskivskyi/asusrouter) and [PyPI package](https://pypi.org/project/asusrouter/)
- Home Assistant integration: [GitHub repository](https://github.com/Vaskivskyi/ha-asusrouter)
- Python emulator: [GitHub repository](https://github.com/Vaskivskyi/asusrouter-emulator)
- Documentation: [GitHub repository](https://github.com/Vaskivskyi/docs-asusrouter) and this website

## No affiliation and trademarks

AsusRouter (further, the Project) is not affiliated with, endorsed by or connected to ASUSTek Computer Inc., its subsidiaries or its affiliates (further, Asus). The Project uses the name "AsusRouter" only to describe its purpose clearly and has no intention to infringe on any trademarks or copyrights of Asus.

ASUS, ASUSWRT, AiMesh and ROG are trademarks of ASUSTek Computer Inc. Home Assistant is a trademark of the Open Home Foundation. All other trademarks belong to their respective owners.

## No warranty

The Project is provided "as is", without warranty of any kind, as described in the Apache License 2.0. The Project can change the state and settings of your devices, for example restart a device, switch WiFi networks or change rules. You use these functions at your own risk. The author is not liable for any damage, data loss or service interruption that results from using the Project.

## Data and privacy

### Library

The AsusRouter library (further, the Library) talks to devices directly, without any third-party service, over the HTTP(S) web panel API of the device. To do so, it needs the credentials of a web panel user, provided by the user.

The Library reads data stored on the device. This data can include sensitive information, such as credentials, serial numbers, MAC and IP addresses of the device and its clients, hostnames or network names.

The Library does not store, send or share this data anywhere. Sensitive values are held in dedicated types and are masked in logs by default, see [Security](library/core/security.md). If the user stores, shares or processes the data, the user is solely responsible for it.

### Home Assistant integration

The AsusRouter integration for Home Assistant (further, the Integration) uses the Library to talk to the devices.

- The credentials are stored in the configuration entry of the Home Assistant instance. The Integration uses them only to log in to the device.
- Devices are identified by their serial number. Clients are identified by their MAC address.
- The data the Integration reads is provided to the Home Assistant instance as entities. The user decides which entities are enabled, and the Home Assistant configuration decides what is stored in its database.
- Diagnostics downloaded from Home Assistant have credentials, serial numbers, MAC and IP addresses, hostnames, network names and other sensitive values masked or removed.

The Integration does not send any data outside of the Home Assistant instance.

### This website

This website is hosted on GitHub Pages. GitHub may log technical data of visits, such as IP addresses, as described in the [GitHub Privacy Statement](https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement).

With your consent, this website uses Google Analytics to measure how the documentation is used. Google Analytics sets cookies and processes data about your visit, as described in the [Google Privacy Policy](https://policies.google.com/privacy). Without consent, Google Analytics is not loaded. You can change your choice at any time with **Cookie settings** at the bottom of every page.

The header of this website shows the latest release, stars and forks of the Project repositories. Your browser requests these directly from the GitHub API.

### Discord server

The Project has a community server on [Discord](https://discord.gg/SepFHSj2nw). Using it is optional. Messages, files and account data are stored and processed by Discord, as described in the [Discord Privacy Policy](https://discord.com/privacy). The server is public: do not post credentials, serial numbers, MAC addresses, public IP addresses or other private data there.

New releases and other news of the Project are sent to the server automatically. The library, the integration and this website never send your data to it.

## Device information and affiliate links

The Project collects general device information, such as hardware and software specifications, supported features and device images:

- from the devices available to the author
- from reports voluntarily provided by users
- from the official Asus website and documentation
- from other public sources, including news articles, online stores and forums

The Project cannot guarantee that this information is accurate or up to date. Before making decisions based on it, check the official sources: each device page links to the official Asus website.

Device pages contain links to Amazon. As an Amazon Associate, the author earns from qualifying purchases made through these links. This does not change the price you pay and does not affect which devices are listed or how they are described.

## Emulator

The AsusRouter emulator (further, the Emulator) is a Python project to test the Library, the Integration and other projects without a real device. It mimics the data structures and responses of real devices. The Emulator does not store any sensitive information and uses randomized data based on the selected device model and firmware version. Its behaviour can differ from real devices.

## Reporting

Security issues must never be reported in public issues. Use the private security reports of the affected repository instead.

<div class="ar-cards" markdown>

<div class="ar-card" markdown>

[Content issue](https://github.com/Vaskivskyi/docs-asusrouter/issues/new){ .ar-card-header }

Wrong, outdated or infringing content on this website
{ .ar-card-body }

</div>

<div class="ar-card" markdown>

[Library security](https://github.com/Vaskivskyi/asusrouter/security/advisories/new){ .ar-card-header }

Private report of a security issue in the Library
{ .ar-card-body }

</div>

<div class="ar-card" markdown>

[Integration security](https://github.com/Vaskivskyi/ha-asusrouter/security/advisories/new){ .ar-card-header }

Private report of a security issue in the Integration
{ .ar-card-body }

</div>

<div class="ar-card" markdown>

[Emulator issue](https://github.com/Vaskivskyi/asusrouter-emulator/issues/new){ .ar-card-header }

Any issue with the Emulator
{ .ar-card-body }

</div>

</div>
