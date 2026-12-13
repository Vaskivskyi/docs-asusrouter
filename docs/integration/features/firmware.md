# Firmware

Installed firmware and available updates. See the library [Firmware](../../library/modules/firmware.md) module.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Firmware | `update` | Router | Yes | — | Installed and latest stable firmware, with release notes |
| Firmware (beta) | `update` | Router | No | — | Installed and latest beta firmware |
| Firmware | `update` | AiMesh nodes | Yes | — | Installed and latest firmware of the node |

Polling interval of the router entities: 5 min. The AiMesh node entities are read from the AiMesh topology every 30 s, see [AiMesh](aimesh.md).

Without an available update, the latest version equals the installed one. Release notes are shown for the stable firmware of the router only.

## Actions

The update entities are read-only: they cannot install firmware.

## Requirements

- Router entities: any operation mode. An AiMesh node added as its own entry gets them as well
- AiMesh node entities: see [AiMesh](aimesh.md#requirements). A node added as its own entry gets the router entities from its own entry instead
