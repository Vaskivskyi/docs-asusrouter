# Speed test

Internet speed test, run by the router. See the library [SpeedTest](../../library/modules/speedtest.md) module.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Download | `sensor` | Speed test | Yes | — | Download speed, shown in Mbit/s |
| Upload | `sensor` | Speed test | Yes | — | Upload speed, shown in Mbit/s |
| Latency | `sensor` | Speed test | Yes | — | Latency, ms |
| Jitter | `sensor` | Speed test | No | — | Jitter, ms |
| Packet loss | `sensor` | Speed test | No | — | Packet loss, % |
| Last test | `sensor` | Speed test | Yes | — | Time of the last test, timestamp |
| Tests left | `sensor` | Speed test | Yes | Diagnostic | Tests the router can still run until the quota resets |
| Time until quota reset | `sensor` | Speed test | No | Diagnostic | Time until the quota resets, shown in hours |
| Running | `binary_sensor` | Speed test | Yes | — | A test started from Home Assistant is running |
| Run | `button` | Speed test | Yes | — | Runs a test |

"Speed test" is a service device linked to the router. The sensors show the last test of the router, also one started from its web panel. While a test runs or after a failed one, the last result stays.

Tests left and Time until quota reset are created only when the device reports a quota.

## Actions

### Run

The router chooses the server and runs the test, up to 3 minutes. The result is also saved to the test history of the router. A press while a test is running does nothing. The press fails when no tests are left or the test does not finish.

The integration never runs a test by itself.

!!! warning "Limited number of tests"
    The router limits the number of tests. An automation that presses the button uses up the quota, and a test loads the internet connection while it runs.

## Requirements

- Router operation mode
- `SPEEDTEST` support flag
