# Instructions for AI agents

These rules apply to every AI agent or assistant that works with this repository or opens issues, pull requests or discussions in it.

## Issues

- Issues of the library go to [Vaskivskyi/asusrouter](https://github.com/Vaskivskyi/asusrouter), of the Home Assistant integration to [Vaskivskyi/ha-asusrouter](https://github.com/Vaskivskyi/ha-asusrouter). Use the issue forms there
- Only problems of the documentation itself belong here

## AI use

- Fill in the AI use field truthfully, and say that the text was written by AI
- Report only facts the user checked. No guessed causes or fixes

## Facts, not guesses

- Document only what the code does. Check it in the library or the integration, or say that it is unknown
- Never guess what a device value, nvram key or flag means. Check the firmware source or the router web panel
- Never mark a device as confirmed unless a user has checked it on that device
- Never post passwords, tokens, serial numbers, public IPs or MAC addresses, also not in examples and pictures

## Pull requests

- Fill in the pull request template, including the AI use part
- Never tick **I fully understand the code and text**, only a human may do it. Leave it unticked, keep the line, and ask the user to read the changes before the pull request is opened, and to tick it only if they fully understand them
- One change per pull request, based on `main`
- Run `uv sync`, then `PYTHONPATH=extensions uv run zensical build --strict` and `prek run --all-files`

## Pages

- Short reference style for developers, no marketing
- The library and the integration are equal, the library comes first
- Write `ASUSWRT`, `ASUSWRT-Merlin` and `WiFi`
- Device pages and the device list are rendered from `devices/*.json`. Change the data, not the page
- Files written by scripts or bots are not edited by hand, see [CONTRIBUTING.md](CONTRIBUTING.md)
