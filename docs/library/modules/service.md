# Service

`asusrouter.modules.service`

Run services of the device directly. Module actions use the same mechanism, so use this module for services no action covers.

## Actions

### `ARServiceAction`

| Argument | Type | Description |
|---|---|---|
| `services` | `ARService | str | list` | One service or a list, run in order |
| `arguments` | `dict[str, Any] | None` | Extra fields sent with the request. Keyword-only |

`ARService` from `asusrouter.modules.common.command` lists the known services, grouped by area: system (`REBOOT`), AiMesh, Aura, certificates, cloud, DDNS, DNS, firewall, firmware, LED, network, OpenVPN, password, QoS, SDN, storage, time, UPnP, VPN client and more. A string runs a service not listed, and can carry an inline argument, such as `restart_sdn 3`.

```python
from asusrouter.modules.common.command import ARService
from asusrouter.modules.service import ARServiceAction

result = await router.async_run_action(ARServiceAction(ARService.REBOOT))
```

!!! warning
    Services run as requested, without the checks of module actions. A wrong service or argument can disconnect the device or change its configuration.

### `ARServiceResult`

| Field | Type | Description |
|---|---|---|
| `success` | `bool` | The device ran the requested services |
| `needed_time` | `int | None` | Time the device needs to apply the change, seconds |
| `last_id` | `int | None` | ID of the run, as reported by the device |

The result is truthy when `success` is `True`. Every action of the library returns an `ARServiceResult`. `async_run_action` returns `None` for an object that is not an action of the library.

After a successful `REBOOT`, the instance waits for the device and reconnects, see [Running actions](../guides/actions.md#reboots).
