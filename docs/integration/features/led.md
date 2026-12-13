# LED

LED of the device. See the library [LED](../../library/modules/led.md) module.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| LED | `light` | Router | Yes | Config | Turns the device LED on and off |

The light is on/off only: no brightness, color or effects.

## Actions

Turning the light on or off waits until the device reports the new state. ASUSWRT-Merlin turns the LED back on at boot. After a reboot, the LED is switched off again if the last action turned it off.

## Requirements

- Any operation mode. An AiMesh node added as its own entry gets the entity as well
