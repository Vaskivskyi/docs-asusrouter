# Firmware

Installed firmware and available updates. See the library [Firmware](../../library/modules/firmware.md) module.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Firmware | `update` | Router | Yes | — | Installed and latest stable firmware, with release notes |
| Firmware (beta) | `update` | Router | No | — | Installed and latest beta firmware |
| Firmware | `update` | AiMesh nodes | Yes | — | Installed and latest firmware of the node |
| Update router and nodes | `button` | Router | No | Config | Installs the available updates on the router and its nodes |

The entities show the result of the last update check of the router. The integration does not start a check.

Without an available update, the latest version equals the installed one. Release notes are shown for the stable firmware of the router and for the nodes. For a node, the router downloads them from ASUS when the update is opened.

## Actions

Firmware can be installed on stock firmware only. On ASUSWRT-Merlin and Gnuton builds, the update entities are read-only and the button is not created.

| Entity | Installs |
|---|---|
| Firmware of the router | The stable update of the router. The nodes are not updated |
| Firmware of a node | The update of the node. Only while the node is online and the only device of the AiMesh with an update: the router can only update all of them at once |
| Update router and nodes | Every update offered to the router and its nodes |

- The devices restart. While the router installs an update, all its entities except the one installing are unavailable, until it is back
- The install fails when the new firmware is not reported within 20 minutes, or when the router restarts with the old one
- One installation runs at a time
- Firmware (beta) is read-only

## Requirements

- Router entities: any operation mode. An AiMesh node added as its own entry gets them as well
- Installing: stock firmware with online updates
- Update router and nodes, installing on a node: the main router of an AiMesh that supports group updates
- AiMesh node entities: see [AiMesh](aimesh.md#requirements). A node added as its own entry gets the router entities from its own entry instead
