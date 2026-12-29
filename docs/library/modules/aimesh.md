# AiMesh

`asusrouter.modules.aimesh`

The AiMesh network: the router and its nodes, how they are connected, and what each node supports.

## Sources

| Source | Returns |
|---|---|
| `ARAiMeshSourceUniversal` | `ARAiMeshTopology` |

The router always lists itself, so an empty topology means the read failed. In that case the previous topology is returned.

The last topology is also available as `router.description.aimesh`.

## Data

### `ARAiMeshTopology`

| Field | Type | Description |
|---|---|---|
| `nodes` | `dict[MacAddress, ARAiMeshNode]` | All devices, the router included |
| `status` | `ARAiMeshOnboardingStatus` | Onboarding state of the router |
| `online` | `int` | Number of online devices, the router included |

| Method | Returns | Description |
|---|---|---|
| `get(mac)` | `ARAiMeshNode | None` | Device by MAC address |
| `is_only_update(mac)` | `bool` | The node is online and the only device with a firmware update |
| `macs()` | `list[MacAddress]` | MAC addresses of all devices |
| `root()` | `ARAiMeshNode | None` | The router |
| `parent(mac)` | `ARAiMeshNode | None` | Device the given one is connected to |
| `children(mac)` | `list[ARAiMeshNode]` | Devices connected directly to the given one |
| `descendants(mac)` | `list[ARAiMeshNode]` | All devices below the given one |
| `path_to_root(mac)` | `list[ARAiMeshNode]` | Devices from the given one up to the router, both included |

### `ARAiMeshNode`

| Field | Type | Description |
|---|---|---|
| `mac` | `MacAddress` | MAC address |
| `alias` | `str | MacAddress | None` | Name set on the router |
| `model` | `str | None` | Model |
| `model_original` | `str | None` | Model name as reported by the device |
| `model_display` | `str | None` | Model name shown in the web panel |
| `icon` | `str | None` | Model name used for the icon |
| `ip` | `IpAddress | None` | IP address |
| `region` | `ARRegion` | Region of the device |
| `region_area` | `int | None` | Area code within the region |
| `firmware` | `ARFirmware` | Installed firmware |
| `firmware_available` | `ARFirmware` | Firmware offered by the router |
| `firmware_update` | `bool` | `firmware_available` is newer than `firmware` |
| `latest` | `ARFirmware` | Latest firmware: `firmware_available` when an update exists, otherwise `firmware` |
| `online` | `bool` | Device online |
| `level` | `int` | Hops from the router. `0` for the router |
| `role` | `ARAiMeshRole` | `ROUTER` or `NODE` |
| `backhaul` | `ARAiMeshBackhaul | None` | Uplink of the node. `None` for the router and offline nodes |
| `preferred_parent` | `MacAddress | None` | Preferred uplink device set on the router |
| `radios` | `dict[ARWiFiBand, ARAiMeshRadio]` | Radios of the device |
| `virtual_if` | `dict[ARWiFiBand, dict[int, ARAiMeshVif]]` | Virtual interface slots of each band, keyed by index |
| `features` | `frozenset[ARAiMeshFeature]` | Features the router can control on the device |
| `dwb` | `ARWiFiBand | None` | Band dedicated to the backhaul |
| `ports` | `list[ARAiMeshPort]` | Ethernet ports |
| `lacp` | `bool | None` | Link aggregation on |
| `led` | `bool | None` | LED on |
| `connection_priority` | `ARAiMeshConnectionPriority | None` | Backhaul connection priority setting of the node |
| `plc_status`, `moca_status`, `mlo_status` | `dict | None` | Raw powerline, MoCA and multi-link status |
| `capability`, `config` | `dict | None` | Raw values not decoded yet |

### `ARAiMeshBackhaul`

| Field | Type | Description |
|---|---|---|
| `medium` | `ARAiMeshMedium` | `WIRED`, `WIRELESS`, `MLO`, `PLC` or `MOCA` |
| `mac_parent` | `MacAddress | None` | Device the node is connected to |
| `ssid_parent` | `Ssid | None` | Backhaul network name. Wireless only |
| `band` | `ARWiFiBand | None` | Backhaul band. Wireless only |
| `mac_sta` | `MacAddress | None` | MAC address of the node on the backhaul |
| `rssi` | `int | None` | Signal strength, dBm. Wireless only |
| `port` | `int | None` | Uplink port. Wired only |
| `link_rate` | `ARPortSpeed` | Link rate. Wired only |

### `ARAiMeshConnectionPriority`

`NONE`, `AUTO`, `WIFI_ONLY`, `ETHERNET` and the ethernet rates `ETHERNET_1G`, `ETHERNET_2_5G`, `ETHERNET_5G`, `ETHERNET_10G`, `ETHERNET_10G_SFPP`. Wireless bands `WIFI_2G`, `WIFI_5G`, `WIFI_5G2`, `WIFI_6G`. Other media `PLC`, `MOCA`.

### `ARAiMeshOnboardingStatus`

Onboarding state of the router, as the device reports it. All values are raw numbers of the device.

| Field | Type | Description |
|---|---|---|
| `ready` | `bool` | Onboarding ready |
| `status`, `stage`, `result`, `fail_result` | `int | None` | Onboarding status, stage, result and failure result |
| `count`, `re_count`, `re_maxnum` | `int | None` | Onboarding count, number of nodes and maximum number of nodes |
| `wifi_quality`, `rssi` | `int | None` | Signal of the node being onboarded |
| `model` | `str | None` | Model of the node being onboarded |

### `ARAiMeshVif`

| Field | Type | Description |
|---|---|---|
| `index` | `int` | Slot index |
| `type` | `int` | Raw type of the slot |
| `free` | `bool` | Slot is free |

### `ARAiMeshFeature`

`ETHERNET_BACKHAUL_MODE`, `FRONTHAUL_AP_OPTION_AUTO`, `FRONTHAUL_AP_OPTION_OFF`, `FRONTHAUL_AP_OPTION_ON`, `GN_2G_1` to `GN_6GH_3` (guest networks per band), `CENTRAL_LED`, `CENTRAL_LED_ON_OFF`, `LED_AURA`, `LED_BRIGHTNESS`, `LED_NIGHT_MODE`, `LED_ON_OFF`, `LP55XX_LED`, `LACP`, `MANUAL_FORCE_ROAMING`, `MANUAL_RECONN`, `MANUAL_REBOOT`, `MANUAL_RESET_DEFAULT`, `MANUAL_STA_BINDING`, `GUEST_NETWORK`, `LOCAL_ACCESS`, `MLO_BH`, `MLO_FH`, `PORT_STATUS`, `SCHED_V2`, `SMART_HOME_MASTER_UI`, `SWITCHCTRL`, `USB`, `VIF_ONBOARDING`, `WIFI_RADIO`, `WIFI_RADIO_0` to `WIFI_RADIO_4`, `WPA3`, `WPA3_ENTERPRISE`, `PREFERABLE_BACKHAUL`, `PREFER_NODE_APPLY`, `WANS_CAP_WAN`.

### `ARAiMeshRadio`

| Field | Type | Description |
|---|---|---|
| `band` | `ARWiFiBand` | Band |
| `unit` | `int | None` | Wireless unit index |
| `state` | `bool | None` | Radio on |
| `ssid` | `Ssid | None` | Network name |
| `ssid_fh` | `Ssid | None` | Fronthaul network name |
| `mac_ap`, `mac_fh`, `mac_iot`, `mac_sta` | `MacAddress | None` | MAC addresses of the access point, fronthaul, IoT and station interfaces |
| `dwb` | `bool` | Band dedicated to the backhaul |

### `ARAiMeshPort`

| Field | Type | Description |
|---|---|---|
| `max_rate` | `ARPortSpeed` | Highest supported rate |
| `label` | `str | None` | Port label |
| `is_wan` | `bool` | WAN port |
| `index` | `int | None` | Port index |

```python
from asusrouter.modules.aimesh import ARAiMeshSourceUniversal

data = await router.async_fetch_data(ARAiMeshSourceUniversal)
topology = data[ARAiMeshSourceUniversal]
for node in topology.nodes.values():
    print(node.model, node.online, node.backhaul)
```

## Actions

### `ARAiMeshAction`

| Argument | Type | Description |
|---|---|---|
| `command` | `ARAiMeshCommand` | `REBOOT` or `RECONNECT` |
| `nodes` | `tuple[MacAddress, ...] | None` | Nodes to run the command on. `None` = every node able to run it |

Arguments are keyword-only.

```python
from asusrouter.modules.aimesh import ARAiMeshAction, ARAiMeshCommand

# Reboot one node
await router.async_run_action(
    ARAiMeshAction(command=ARAiMeshCommand.REBOOT, nodes=(node.mac,))
)

# Reconnect every node to the AiMesh
await router.async_run_action(
    ARAiMeshAction(command=ARAiMeshCommand.RECONNECT)
)
```

Reconnect makes a node leave the AiMesh and connect again, choosing its backhaul again.

The action never runs on the router itself. Without a node list, the firmware would reboot the router together with the nodes, so the action always sends the nodes explicitly:

- The device must be the AiMesh router
- A node must be online and report the feature of the command: `MANUAL_REBOOT` or `MANUAL_RECONN`
- The router, an unknown node, an offline node or a node without the feature refuses the whole action
- An empty list, or no node able to run the command, is refused and nothing is sent

To reboot the router, use the reboot service of the [Service](service.md) module.

## Support

The source requires the `AIMESH` support flag. On other devices it returns an empty topology.
