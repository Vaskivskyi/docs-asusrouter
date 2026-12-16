# Diagnostics

The library has two tools to collect information about a device: a **dump** saves the raw replies of the device, a **probe** reports what the library made of them.

## Dump

```python
async_dump_data(source, path: str | Path = "dumps") -> list[Path]
async_dump_all(path: str | Path = "dumps") -> list[Path]
```

`async_dump_data` fetches one source or a list of sources and saves every reply of the device. `async_dump_all` does the same for every source that needs no parameters. Both return the written scenario directories, one per source.

```python
from asusrouter.modules.wan import ARWanSourceUniversal

async with router:
    dirs = await router.async_dump_data(ARWanSourceUniversal)
```

Files are written to `{path}/{model}/{firmware}/{source}/{scenario}/`: `meta.json` with the source and capture details, and one `NN.content` (reply) / `NN.json` (request) pair per request. `{path}/{model}/{firmware}/device.json` holds the parsed identity of the device: model, firmware, API level, HTTPD version, supported features and WiFi bands, without MAC address and serial number.

!!! warning "Dumps contain your data"
    Dump files are raw device replies with MAC and IP addresses, SSIDs, serial numbers and credentials. Do not share them without removing that data first.

## Probe

```python
async_probe_data(
    source,
    *,
    path: str | Path | None = "probes",
    level: ARSecurityLevel = ARSecurityLevel.SANITIZED,
) -> ARProbeReport | None
```

A probe reads a source and reports what it produced as an `ARProbeReport` of titled sections. Values in the report are rendered at `level`, see [Security](../core/security.md). Free text from the device is scrubbed of MAC and IP addresses. The report is written to one file in `path`, named after the model, firmware, source and time; with `path=None` it is only returned.

```python
from asusrouter.modules.log import ARLogSourceUniversal

async with router:
    report = await router.async_probe_data(ARLogSourceUniversal)
```

The result is `None` if the source has no probe. Currently, the [Log](../modules/log.md) module has one.

!!! note
    Free text can still contain names, such as an SSID or a hostname, that cannot be detected automatically. Review a report before sharing it.

## Reporting an issue

When a module does not work with your device, attach to the issue:

- a probe report of the source, if the source has a probe
- otherwise, the logs at the default security level

Share a dump only when asked, and only after removing your data from it.
