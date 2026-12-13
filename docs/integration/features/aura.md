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

The `effect` attribute of the lights shows the active scheme:

| Effect | Can be set |
|---|---|
| `gradient` | Yes |
| `static` | Yes |
| `breathing` | Yes |
| `evolution` | Yes |
| `rainbow` | Yes |
| `wave` | Yes |
| `marquee` | Yes |
| `custom` | No |
| `blinking` | No |

`custom` and `blinking` are read-only: they can be shown, but are not in the effect list.

## Actions

- Turning a light on with an effect sets that scheme. Turning an off light on without an effect restores the last scheme
- Color and brightness of the `Aura` light apply to every zone, those of a zone light to that zone only
- The effect and the on/off state are shared by every zone: turning off any zone turns off every zone
- While `custom` or `blinking` is shown, a change of color or brightness, or turning on without an effect, is refused. Selecting an effect or turning the light off still works

## Requirements

- `AURA` support flag
- Aura night mode: night mode in `AURA_CAPABILITIES`
