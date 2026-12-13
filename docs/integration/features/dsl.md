# DSL

Line rates of DSL routers. See the library [DSL](../../library/modules/dsl.md) module.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| DSL download rate | `sensor` | Router | Yes | — | Download line rate, shown in kbit/s |
| DSL upload rate | `sensor` | Router | Yes | — | Upload line rate, shown in kbit/s |

Each entity is created only when the device reports its rate.

## Requirements

- `DSL` support flag (DSL routers)
