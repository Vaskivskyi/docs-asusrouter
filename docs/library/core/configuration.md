# Configuration

Behaviour of the library is set by configuration keys from `ARConfigKey`. Connection settings have their own keys, see [Connection configuration](connection.md#connection-configuration).

## Instance configuration

Pass `config` to the constructor as a dictionary keyed by `ARConfigKey`:

```python
from asusrouter import AsusRouter
from asusrouter.config import ARConfigKey

router = AsusRouter(
    hostname="192.168.1.1",
    username="admin",
    password="password",
    config={
        ARConfigKey.OPTIMISTIC_TEMPERATURE: True,
    },
)
```

The instance configuration is available as `router.config`. `router.config.get(key)` returns the value of the instance, or the global value if the instance does not set the key. `router.config.set(key, value)` sets a value of the instance at runtime, for any `ARConfigKey`, also one not passed to the constructor.

## Global configuration

`ARConfig` from `asusrouter.config` holds the defaults for all instances in the process:

```python
from asusrouter.config import ARConfig, ARConfigKey

ARConfig.set(ARConfigKey.LOG_HISTORY_LIMIT, 10000)
```

A key set in the instance configuration takes precedence over the global value.

## Options

| Key | Default | Description |
|---|---|---|
| `BOOTTIME` | `None` | Known boot time of the device as a `datetime`. Used as the starting value when the boot time is first read, so a restart of your application does not report a new boot time |
| `LOG_HISTORY_LIMIT` | `50000` | Number of system log entries kept between reads of the [Log](../modules/log.md) module. `0` keeps everything |
| `OPTIMISTIC_TEMPERATURE` | `False` | Scale temperature values by a factor of 10 into the 10-150 °C range, for devices that report them in a wrong order of magnitude. A warning is logged once when a value is scaled |
| `SECURITY_LEVEL_DATA` | `REASONABLE` | Security level of data read from the device. The [Log](../modules/log.md) source removes the device's own MAC address, username and serial number from log text below the level they are shown at, see [Security](security.md) |
| `SECURITY_LEVEL_LOG` | `SANITIZED` | Security level of the library logs, see [Security](security.md) |

Values are converted to the type of the key when set: for example, `"true"` becomes `True` for a boolean key.
