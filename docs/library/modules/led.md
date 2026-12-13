# LED

`asusrouter.modules.led`

LEDs of the device.

## Sources

| Source | Returns |
|---|---|
| `ARLedSourceUniversal` | `dict[ARLedField, Any]` |

## Data

| Field | Type | Description |
|---|---|---|
| `STATE` | `bool` | LED on |

On an AiMesh router, the state is read from the AiMesh configuration, since the AiMesh page of the web panel switches the LED there.

## Actions

### `ARLedAction`

| Argument | Type | Description |
|---|---|---|
| `state` | `bool` | Turn the LED on or off |

```python
from asusrouter.modules.led import ARLedAction

await router.async_run_action(ARLedAction(state=False))
```

The action waits until the device reports the new state.

Merlin-based firmware turns the LED back on at boot. After a reboot, the library switches the LED off again if the last action of the instance turned it off.
