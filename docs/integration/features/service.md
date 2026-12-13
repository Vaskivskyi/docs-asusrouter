# Service

Buttons running device services: reboot and service restarts. Library module: [Service](../../library/modules/service.md).

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Reboot | `button` | Router | Yes | Config | Reboots the device |
| Restart firewall | `button` | Router | No | Config | Restarts the firewall |
| Restart HTTP daemon | `button` | Router | No | Config | Restarts the web interface server |
| Restart wired | `button` | Router | Yes | Config | Restarts the network |
| Restart wireless | `button` | Router | No | Config | Restarts the wireless |

The buttons are available while the device answers.

## Actions

A press runs the service on the device. States are not read back right after the press, they update with the next poll. A press the device refuses or does not apply raises an error in Home Assistant.
