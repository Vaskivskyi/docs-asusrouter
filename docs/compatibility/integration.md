---
title: Integration compatibility
hide:
  - navigation
  - toc
---

<div class="ar-hero" markdown>

<div class="ar-hero-logo ar-hero-icon" markdown>

:fontawesome-solid-puzzle-piece:

</div>

<div class="ar-hero-text" markdown>

# Integration compatibility

Which Home Assistant each release of the integration runs on
{ .ar-hero-headline }

Left - the minimum Home Assistant version<br>
Right - running together with the ASUSWRT integration<br>
Updated hourly
{ .ar-hero-tagline }

</div>

</div>

## Simultaneously with ASUSWRT integration

Since Home Assistant `2025.9.0`, the built-in [ASUSWRT](https://www.home-assistant.io/integrations/asuswrt/) integration also uses the `asusrouter` library, which makes it work much better. As a result, running both integrations at the same time can cause issues when they need different versions of the library.

If you want to use both of them, this page shows in which Home Assistant releases, or even which `dev` commits, that works. I'm also curious why you would want both at the same time: describe your use case in the [integration discussions](https://github.com/Vaskivskyi/ha-asusrouter/discussions).

{{ compatibility }}
