# FAQ

## Does the integration block my login to the web panel?

No. The integration logs in as a client of the ASUS Router mobile app, not as the web panel. Devices keep a limited number of active sessions, so other apps logged in at the same time can still be affected.

## Why are most entities disabled?

Entities that are rarely needed or diagnostic are disabled by default. Enable them on the device page or in **Settings** > **Entities**. Each feature page lists which entities are enabled by default.

## An entity is missing

Entities are created only for what the device reports. When the device does not report a value, for example a temperature it has no sensor for, the entity is not created. Data read for the first time after setup creates its entities then, without a reload.

## An entity is unavailable

The data of that entity could not be read, or the device reports the value as unknown. Other entities keep working: a failing read affects only the entities using that data.

## How often is the data read?

Every 30 seconds. The interval cannot be changed. For firmware, this reads the result of the last update check of the router, it does not start a new one.

## I want to report an issue

Open an issue on [GitHub](https://github.com/Vaskivskyi/ha-asusrouter/issues) and attach:

- the diagnostics of the entry: **Settings** > **Devices & services** > **AsusRouter** > entry menu > **Download diagnostics**
- the debug log of the issue: enable debug logging on the same page, reproduce the issue, then disable it to download the log

Check the files before attaching them. The diagnostics are redacted, see [Diagnostics](configuration.md#diagnostics).
