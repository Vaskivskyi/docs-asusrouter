# Ports

Ethernet and USB ports with their link rate. Library module: [Ports](../../library/modules/ports.md).

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| `Port {port}` | `sensor` | Router, AiMesh nodes | No | Diagnostic | Current link rate of an Ethernet or USB port, Mbit/s |

One sensor per port. `{port}` is the port label as the device reports it, such as `W0`, `L1`, `U1`. A port without a link reports `0`. A port the device stops reporting makes its sensor unavailable.

## Attributes

### Port {port}

| Attribute | Description |
|---|---|
| `capabilities` | Roles the port can take, lowercase, such as `wan`, `lan`, `game`, `wanlan`, `iptv_stb` |
| `max_rate` | Maximum supported rate, Mbit/s |
| `role` | Current role of the port |

## States

`role`: `ai`, `ethernet`, `lan`, `moca`, `powerline`, `sfpp`, `usb`, `wan`.
