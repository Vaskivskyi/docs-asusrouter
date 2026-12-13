# Running actions

Change the device with actions and `async_run_action`.

## Actions

An action describes one change on the device. Each module that can change something exports its action classes:

```python
from asusrouter.modules.led import ARLedAction

result = await router.async_run_action(ARLedAction(state=False))
```

Action arguments are keyword-only, except `services` of `ARServiceAction`, `handle` and `state` of `ARNetworkAction`, `band` and `state` of `ARWiFiAction`, and `protocol` and `state` of `ARVpnClientAction` and `ARVpnServerAction`. The [Modules](../modules/README.md) section lists the actions of each module and their arguments.

## Services

`ARServiceAction` from `asusrouter.modules.service` runs one or more device services directly:

```python
from asusrouter.modules.common.command import ARService
from asusrouter.modules.service import ARServiceAction

result = await router.async_run_action(ARServiceAction(ARService.REBOOT))
```

`services` takes one service or a list of them, as `ARService` members or strings. `arguments` adds extra fields to the request.

## Results

```python
async_run_action(action: ARAction) -> ARServiceResult | None
```

| Field | Type | Description |
|---|---|---|
| `success` | `bool` | Whether the device accepted the action |
| `needed_time` | `int | None` | Seconds the device reported it needs to apply the change |
| `last_id` | `int | None` | Identifier of the run, if the device reported one |

The result is truthy when `success` is `True`:

```python
result = await router.async_run_action(ARLedAction(state=True))
if not result:
    ...
```

Data changed by an action is marked as outdated, so the next fetch reads the device again.

## Reboots

Rebooting the device ends the session. After a successful reboot action, the library holds all requests until the device is back: a 30 s grace period, then up to 5 minutes of reconnect attempts. It then reads the identity of the device again. See [Fetching data](data.md#reboots).

## Errors

Errors are raised as in fetching, see [Errors](../core/errors.md). An action the device did not accept returns a result with `success=False`.
