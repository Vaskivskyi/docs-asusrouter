# Configuration

Entities are created from what the device reports, and every value is read every 30 seconds. To change what is shown, enable or disable entities.

## Connection settings

**Settings** > **Devices & services** > **AsusRouter** > entry menu > **Reconfigure** changes the hostname, username, password, port and SSL setting. The new settings must reach the same device: a device with another serial number is refused. A device without a serial number is identified by its MAC address, and a device reporting neither cannot be added.

## Additional options

**Settings** > **Devices & services** > **AsusRouter** > entry menu > **Configure**:

| Option | Default | Description |
|---|---|---|
| Add offline clients | Off | Clients which are offline get a device tracker too. When off, a client is added once it is online. See [Clients](features/clients.md#device-tracker) |
| Client tracker attributes | None | Attributes added to every client device tracker. See [Optional attributes](features/clients.md#optional-attributes) |

!!! warning "Client tracker attributes are not recommended"
    Every change of an attribute adds a record to the database of Home Assistant. Use [monitored clients](features/monitored-clients.md) instead: they provide optional sensors for the devices you choose. Adjustments and fixes of the tracker attributes have low priority.

## Re-authentication

When the device refuses the saved credentials (wrong credentials, CAPTCHA required, or the device requires a reset), the entry stops and Home Assistant asks for new credentials. Until they are entered, no login attempts are made.

## Devices

| Device | Created for |
|---|---|
| Router | The device of the entry, named by its model and alias, for example `GT-AX11000 Pro (Office)` |
| AiMesh node | Every node of the mesh, connected to the router. See [AiMesh](features/aimesh.md) |
| Client | Clients of the router, connected to the AiMesh device they are on. See [Clients](features/clients.md) |
| Monitored client | Every monitored client added to the entry. See [Monitored clients](features/monitored-clients.md) |
| Service | WireGuard server, OpenVPN server, port forwarding and speed test. See [VPN](features/vpn.md), [Port forwarding](features/port-forwarding.md) and [Speed test](features/speedtest.md) |

### AiMesh nodes as own entries

An AiMesh node can be added as its own entry, with its own address and credentials. That entry then serves the node, and the router entry stops creating most entities for it. The router entry keeps the AiMesh entities of the node and its Connected devices, see [AiMesh](features/aimesh.md) and [Clients](features/clients.md). Entities the router entry created for the node move to the new entry with their entity IDs and history.

### Removing devices

A node that left the mesh and a client that is no longer wanted can be deleted from the device page, see [Deleting a client device](features/clients.md#deleting-a-client-device). A client that belongs to a monitored client cannot be deleted until the monitored client is removed.

## Monitored clients

Clients can be grouped into monitored clients, each a device with every MAC address the client connects with. They are config subentries: **Settings** > **Devices & services** > **AsusRouter** > **Add monitored client**. See [Monitored clients](features/monitored-clients.md).

## Diagnostics

The diagnostics download of an entry has the data read from the device, with sensitive data masked or redacted. See [Security](security.md#diagnostics).
