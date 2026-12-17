# WAN

Internet access, WAN units and their addresses, dual WAN and WAN aggregation. Library module: [WAN](../../library/modules/wan.md).

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Internet | `binary_sensor` | Router | Yes | Diagnostic | Device has internet access |
| WAN | `binary_sensor` | Router | No | Diagnostic | WAN unit `0` connected |
| Secondary WAN | `binary_sensor` | Router | No | Diagnostic | WAN unit `1` connected |
| Dual WAN | `binary_sensor` | Router | No | Diagnostic | Dual WAN on |
| WAN aggregation | `binary_sensor` | Router | No | Diagnostic | WAN aggregation on |
| WAN IP | `sensor` | Router | No | Diagnostic | IP address of WAN unit `0` |
| Secondary WAN IP | `sensor` | Router | No | Diagnostic | IP address of WAN unit `1` |
| WAN IP extra | `sensor` | Router | No | Diagnostic | Extra address of WAN unit `0` |
| Secondary WAN IP extra | `sensor` | Router | No | Diagnostic | Extra address of WAN unit `1` |
| WAN | `switch` | Router | No | Config | Turns WAN unit `0` on and off |
| Secondary WAN | `switch` | Router | No | Config | Turns WAN unit `1` on and off |
| Reconnect WAN | `button` | Router | No | Config | Reconnects WAN unit `0` |
| Reconnect secondary WAN | `button` | Router | No | Config | Reconnects WAN unit `1` |
| Check public IP | `button` | Router | No | Config | Starts the public IP check |

Internet is `on` only when the active unit is connected and the device reports internet access. It is unavailable while the internet state is unknown.

WAN and Secondary WAN are unavailable while the unit is not reported or its state is unknown. The address sensors are unavailable while the unit is not reported.

Dual WAN and WAN aggregation are created only when the device reports them.

The WAN switches are disabled by default: turning a unit off cuts the internet, also the remote access to Home Assistant. A switch is unavailable while its unit is not reported.

The reconnect buttons are disabled by default: a reconnect drops the internet for a while. A button is unavailable while its unit is not reported. To restart every WAN at once, use Restart WAN of the [Service](service.md) buttons.

Check public IP is created only when the device supports the check. The firmware checks the primary WAN, or every connected unit in load balance mode. The result shows in the `public_ip` attribute of WAN and Secondary WAN.

## Attributes

### Internet

| Attribute | Description |
|---|---|
| `ip_address` | IP address of the active unit |
| `wan_unit` | Index of the active unit |

### WAN, Secondary WAN

| Attribute | Description |
|---|---|
| `link` | Physical link up |
| `primary` | Primary unit |
| `protocol` | Connection type: `dhcp`, `static`, `pppoe`, `pptp`, `l2tp`, `dslite`, `lw4o6`, `map-e`, `ocnvc`, `v6opt`, `v6plus` |
| `public_ip` | Public IP address, as seen from the internet, from the last public IP check |

### Dual WAN

| Attribute | Description |
|---|---|
| `mode` | Dual WAN mode |
| `priority` | WAN types in order, primary first |

### WAN aggregation

| Attribute | Description |
|---|---|
| `ports` | Aggregated ports |

### WAN IP sensors

| Attribute | Description |
|---|---|
| `dns` | DNS servers in use |
| `gateway` | Gateway |
| `mask` | Subnet mask |

## States

Dual WAN `mode`: `failover`, `fallback`, `load_balance`.

## Requirements

- Router operation mode. In other modes the device has no WAN connection of its own: the link of its WAN port is shown by the [Ports](ports.md) sensors
