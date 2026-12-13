# Parental control

Parental control of the router: time scheduling, the per-client rule and blocking internet for all devices. See the library [Parental control](../../library/modules/parental-control.md) module.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Parental control | `switch` | Router | Yes | Config | Turns time scheduling on and off. While off, no rule applies |
| Block Internet | `switch` | Router | Yes | Config | Blocks internet for all devices, whether time scheduling is on or off |
| Parental control | `select` | Monitored client | Yes | Config | Rule type of every MAC of a [monitored client](monitored-clients.md) |

Block Internet is unavailable on devices without block all.

## States

### Parental control select

| Option | Description |
|---|---|
| `off` | Rule off, or no rule |
| `block` | Internet always blocked |
| `schedule` | Follows the schedule of the rule set on the device |

The select has no value when the MACs of the monitored client have different rule types, or when none of its MACs is reported.

## Actions

### Parental control select

Selecting an option writes the rule type for every MAC of the monitored client. An existing rule keeps its name and schedule. A MAC without a rule gets a new one with the default schedule, named after the monitored client, unless the option is `off`. A change over the rule limit of the device fails.

Every client with a parental control rule becomes a monitored client, see [Adopting parental control rules](monitored-clients.md#adopting-parental-control-rules).

## Requirements

- Router operation mode
- Block Internet: `SCHED_VERSION` 2 or newer in `PARENTAL_CONTROL_CAPABILITIES`
