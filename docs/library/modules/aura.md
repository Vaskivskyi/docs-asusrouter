# Aura

`asusrouter.modules.aura`

RGB lighting of devices with Aura support, such as ROG and TUF models.

## Sources

| Source | Returns |
|---|---|
| `ARAuraSourceUniversal` | `dict[ARAuraField, Any]` |

## Data

| Field | Type | Description |
|---|---|---|
| `STATE` | `bool` | Lighting on |
| `SCHEME` | `ARAuraScheme` | Active scheme |
| `SCHEME_PREV` | `ARAuraScheme` | Scheme before the light was turned off |
| `ZONES` | `int` | Number of lighting zones |
| `COLORS` | `dict[ARAuraScheme, list[Color]]` | Stored colors of each scheme, one per zone |
| `ZONE_COLORS` | `list[Color | None]` | Colors of the active scheme, one per zone. `None` for schemes without user colors |
| `COLOR` | `Color` | Blend of the zone colors of the active scheme |
| `BRIGHTNESS` | `int` | Highest zone brightness of the active scheme, `0`-`255` |
| `NIGHT_MODE` | `bool` | Night mode on. Only on devices that support it |

`COLOR` and `BRIGHTNESS` are present only for schemes with user colors: `GRADIENT`, `STATIC`, `BREATHING` and `MARQUEE`.

### `ARAuraScheme`

`OFF`, `GRADIENT`, `STATIC`, `BREATHING`, `EVOLUTION`, `RAINBOW`, `WAVE`, `MARQUEE`, `CUSTOM`, `BLINKING`. `ON` is used only in actions.

`CUSTOM` and `BLINKING` (shown for a short time, such as after setup) are read-only, listed in `AURA_READ_ONLY_SCHEMES`.

### `Color`

`Color` from `asusrouter.tools.color` holds the hue as `red`, `green` and `blue` at full brightness, and the brightness separately. All values are `0`-`255`.

## Actions

### `ARAuraAction`

| Argument | Type | Description |
|---|---|---|
| `scheme` | `ARAuraScheme | None` | Scheme to set. `ON` restores the previous scheme, `STATIC` when it is read-only or unknown. `OFF` turns the light off |
| `color` | `Color | list[Color] | None` | One color, or a list applied to the zones in turn |
| `brightness` | `int | None` | Brightness, `0`-`255` |
| `zone` | `int | None` | Zone index from `0`. Without a zone, all zones are changed |
| `night_mode` | `bool | None` | Turn night mode on or off |

Arguments left as `None` keep their current value. Zone brightness is kept when only the color changes.

```python
from asusrouter.modules.aura import ARAuraAction, ARAuraScheme
from asusrouter.tools.color import Color

await router.async_run_action(
    ARAuraAction(scheme=ARAuraScheme.STATIC, color=Color(255, 0, 0))
)
```

An action without `scheme` never turns the light on. An action setting a read-only scheme, or an action without `scheme` while a read-only scheme is active, returns `success=False`. The action returns `success=True` only when the device confirms the change.

## Support

The source and the action require the `AURA` support flag. On other devices the source returns `{}` and the action returns `success=False`. The number of zones is read from the device, with `AURA_CAPABILITIES` as a fallback. Night mode comes from `AURA_CAPABILITIES`.
