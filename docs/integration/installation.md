# Installation

## Marketplace

1. Go to **Settings** > **Marketplace** and search for `AsusRouter`
2. Open it, select **Install** and confirm with **Install**
3. Restart Home Assistant if the Marketplace asks for it

The Marketplace is built into Home Assistant 2026.11 and newer. If you use HACS, AsusRouter is available there as well

## Manual

1. Download the [latest release](https://github.com/Vaskivskyi/ha-asusrouter/releases/latest)
2. Copy `custom_components/asusrouter/` of the release to `custom_components/asusrouter/` in the Home Assistant configuration folder
3. Restart Home Assistant

Installing from the `dev` branch is not supported.

## Core ASUSWRT integration

The integration can have issues when it runs at the same time as the core [ASUSWRT](https://www.home-assistant.io/integrations/asuswrt/) integration: both use the `asusrouter` library, and they may need different versions of it. Check the [release notes](https://github.com/Vaskivskyi/ha-asusrouter/releases) of the version you use: each release mentions its limitations

## Adding a device

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=asusrouter)

Or go to **Settings** > **Devices & services** > **Add integration** and select **AsusRouter**. The setup has two steps.

### Device location

| Field | Description |
|---|---|
| Hostname / IP address | Address of the device, for example `192.168.50.1` or `router.asus.com` |

The hostname must resolve from Home Assistant. If it does not, use the IP address.

### Credentials

| Field | Default | Description |
|---|---|---|
| Username | `admin` | User of the web panel |
| Password | | Password of the web panel |
| Port | `0` | Port of the web panel. `0` uses `8443` with SSL and `80` without |
| Use SSL connection | On | Connect over HTTPS |

The certificate of the device is not verified. The connection is not switched to another protocol or port when it fails: the values entered are used as they are.

The device is identified by its serial number. Adding the same device twice is refused, and the existing entry takes the hostname entered.

### Errors

| Error | Meaning |
|---|---|
| Cannot resolve hostname | The hostname does not resolve. Use the IP address |
| Wrong credentials | The device refused the username or password |
| Login is blocked by the device | Too many failed logins, the device asks for a CAPTCHA, or the device is locked and requires a reset as described in the ASUS manual |
| Access error | The device refused access with a reason the integration does not know. See the log |
| Connection error | The device cannot be reached with the port and protocol entered |
| Timeout error | The device did not reply in time |
| Failed to connect / Unknown error | The device refused access for another reason, or the connection failed otherwise. See the log |
