# Traffic

`asusrouter.modules.traffic`

Traffic of the router's links: WAN, wired, bridge, link aggregation, USB, WiFi bands and the AiMesh backhaul.

## Sources

| Source | Parameters | Returns |
|---|---|---|
| `ARTrafficSource` | `link`: one link. `target`: MAC address of one device. Keyword-only | `dict[ARTrafficLink, dict[ARMetricType, Any]]` |

Without `link`, all links of the device are reported. Without `target`, the connected router is reported.

`ARTrafficSource` merges two sources, which can also be fetched alone:

| Source | Parameters | Returns |
|---|---|---|
| `ARTrafficAiMeshSource` | `link`, `target`, as above | WiFi bands, wired and backhaul links of any AiMesh device, with average and PHY speeds |
| `ARTrafficInterfaceSource` | `wired_total`: saved `ARTrafficWiredTotal`, see [Wired total](#wired-total) | Byte counters and speeds of the interfaces of the connected router |

Where both report a value, `ARTrafficSource` takes the one of `ARTrafficAiMeshSource`.

`ARTrafficLink` is an `ARTrafficType` or an `ARWiFiBand`:

| `ARTrafficType` | Description |
|---|---|
| `WAN` | WAN |
| `USB` | USB WAN |
| `WIRED` | Wired clients |
| `BRIDGE` | Traffic between the LAN and the router (routed to WAN included), not between clients |
| `LACP1`, `LACP2` | Aggregated ports |
| `LACP` | Both aggregated ports together |
| `BACKHAUL` | AiMesh uplink of a node |

## Data

Each link is keyed by `ARMetricType` from `asusrouter.modules.common.metrics`:

| `ARMetricType` | Description |
|---|---|
| `RX`, `TX` | Received and sent, bytes |
| `RX_SPEED`, `TX_SPEED` | Current rate, bits/s |
| `RX_SPEED_AVG`, `TX_SPEED_AVG` | Average rate, bits/s |
| `PHY_RX_SPEED`, `PHY_TX_SPEED` | Physical link rate, bits/s |
| `DOWNLOAD`, `UPLOAD` | Toward and from the clients, bytes |
| `DOWNLOAD_SPEED`, `UPLOAD_SPEED` | Current rate toward and from the clients, bits/s |
| `DOWNLOAD_SPEED_AVG`, `UPLOAD_SPEED_AVG` | Average rate toward and from the clients, bits/s |
| `PHY_DOWNLOAD_SPEED`, `PHY_UPLOAD_SPEED` | Physical link rate toward and from the clients, bits/s |

`RX` and `TX` are counted by the router: received and sent by it on that link. On `WAN` and `USB` the router receives the download, so download is `RX`. On `WIRED`, `BRIDGE`, the `LACP` links and the WiFi bands the router sends the download to the clients, so download is `TX`. The download and upload metrics are copies of the matching `RX` and `TX` metrics. On `BACKHAUL`, download is what the node receives from its parent: `RX` with a wired backhaul, `TX` with a WiFi backhaul, which is counted by the parent

The traffic is read in two ways:

- The router's interface counters give `RX`, `TX` and the rates computed from them. They are available for the connected router only, for every link except `BACKHAUL`. The rates are `0` on the first read and for reads less than a second apart
- On PPPoE, PPTP and L2TP the router counts the WAN twice, on the WAN port and on the PPP interface. Only the WAN port is used. While the connection restarts, `WAN` is left out of the result
- AiMesh measurements give the rates, averages and physical link rates of the WiFi bands, `WIRED` and `BACKHAUL`, for the router and each node. They require the `AIMESH` support flag

When both report a link, the AiMesh rates are used.

### Wired total

The device counts only the LAN ports with a link, so its wired counter falls when a port disconnects and rises when it connects again. The library adds the missing bytes, so `RX` and `TX` of `WIRED` do not fall. They start again only after a restart of the device.

To keep them between runs, save `ARTrafficWiredTotal` and pass it to the first fetch:

```python
from asusrouter.modules.traffic import (
    ARTrafficInterfaceSource,
    ARTrafficWiredTotal,
)

# `saved` is the result of an earlier `total.to_dict()`, JSON-ready
total = ARTrafficWiredTotal.from_dict(saved)
await router.async_fetch_data(ARTrafficInterfaceSource(total))
```

The object is updated by every later fetch of the traffic, also by `ARTrafficSource`.

`traffic_paths(link)` returns the ways a link can be read, as `ARTrafficPath.INTERFACE` and `ARTrafficPath.AIMESH`. `TRAFFIC_METRICS` lists the `RX` and `TX` metrics of each. `traffic_metrics(link)` returns all metrics of a link, download and upload included.

```python
from asusrouter.modules.common.metrics import ARMetricType
from asusrouter.modules.traffic import ARTrafficSource, ARTrafficType

source = ARTrafficSource(link=ARTrafficType.WAN)
data = await router.async_fetch_data(source)
print(data[source][ARTrafficType.WAN][ARMetricType.DOWNLOAD_SPEED])
```
