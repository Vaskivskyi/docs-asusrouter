# Aura

Aura RGB lighting of the device. See the library [Aura](../../library/modules/aura.md) module.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Aura | `light` | Router | Yes | Config | Every zone together: on/off, effect, RGB color and brightness |
| Aura zone {zone} | `light` | Router | No | Config | One zone: on/off, effect, RGB color and brightness |
| Aura night mode | `switch` | Router | No | Config | Turns night mode on and off |

One `Aura zone {zone}` light per zone the device reports, numbered from 1. Aura night mode is created only when the device reports night mode.

## States

The `effect` attribute of the lights shows the active scheme. The effect list holds the effects the device can be set to: most devices use the first set, older devices (GT-AC2900, GT-AX11000, GT-AXE11000, GT-AXY16000) the second.

| Devices | Effects |
|---|---|
| Most | `gradient`, `static`, `breathing`, `evolution`, `rainbow`, `wave`, `marquee` |
| Older | `static`, `breathing`, `flash`, `color_cycle`, `rainbow`, `strobing`, `comet`, `wave`, `yoyo`, `starry_night`. `event` only on the GT-AC2900 |

`custom` and `blinking` are read-only: they can be shown, but are not in the effect list.

On older devices there is one zone, and color and brightness apply only to `static`, `breathing` and `flash`.

## Actions

- Turning a light on with an effect sets that scheme. Turning an off light on without an effect restores the last scheme
- Color and brightness of the `Aura` light apply to every zone, those of a zone light to that zone only
- The effect and the on/off state are shared by every zone: turning off any zone turns off every zone
- While `custom` or `blinking` is shown, a change of color or brightness, or turning on without an effect, is refused. Selecting an effect or turning the light off still works

## Requirements

- `AURA` support flag, or `LEGACY` in `AURA_CAPABILITIES` on older devices
- Aura night mode: night mode in `AURA_CAPABILITIES`
