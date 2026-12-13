# DSL

Line rates of DSL routers. See the library [DSL](../../library/modules/dsl.md) module.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| DSL data rate down | `sensor` | Router | Yes | — | Download line rate, shown in kbit/s |
| DSL data rate up | `sensor` | Router | Yes | — | Upload line rate, shown in kbit/s |

Each entity is created only when the device reports its rate.

## Requirements

- `DSL` support flag (DSL routers)
