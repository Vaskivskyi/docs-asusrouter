# Features

Entities the integration creates, by feature.

## Common rules

- **Devices.** "Router" in the tables is the device the integration entry is set up for. Entities marked "AiMesh nodes" are also created on the AiMesh nodes the router serves; a node added as its own entry gets them from that entry instead, except the AiMesh entities of the node and its Connected devices, which stay on the router. Some features use a service device linked to the router, such as "Port forwarding", "Speed test", "OpenVPN server" or "WireGuard server".
- **Enabled by default.** Most entities are disabled by default.
- **Polling.** Data is read every 30 s.
- **Reported data only.** Entities are created only for what the device supports and reports: bands, ports, sensors, rules, VPN units. Entities per rule, unit or peer are added as they appear.

- [AiMesh](aimesh.md)
- [Aura](aura.md)
- [Clients](clients.md)
- [Clock](clock.md)
- [DDNS](ddns.md)
- [DSL](dsl.md)
- [Firewall](firewall.md)
- [Firmware](firmware.md)
- [LED](led.md)
- [Monitored clients](monitored-clients.md)
- [Network](network.md)
- [Parental control](parental-control.md)
- [Port forwarding](port-forwarding.md)
- [Ports](ports.md)
- [Service](service.md)
- [Speed test](speedtest.md)
- [System information](sysinfo.md)
- [System status](system-status.md)
- [Temperature](temperature.md)
- [Traffic](traffic.md)
- [VPN](vpn.md)
- [WAN](wan.md)
- [WiFi](wifi.md)
