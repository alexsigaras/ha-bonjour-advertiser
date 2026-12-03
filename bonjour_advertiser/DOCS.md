# Bonjour Advertiser

Bonjour (mDNS) announcements never leave the network they start on, so a printer
behind a router or a VPN doesn't show up in AirPrint menus. This add-on publishes a
listing for each device you list, pointing at the device's real IP. Your router's
mDNS repeater (if any) can then pass it on to your other networks.

The device must still be reachable by IP from the devices that will use it.

## Configuration

```yaml
services:
  - name: Office Printer        # shown in the print menu
    kind: airprint              # airprint or custom
    address: 192.168.20.15      # the printer's IP
    model: HP OfficeJet 8010 series   # optional, shown as the printer type
    location: Second floor       # optional, shown as the printer's Location
    txt: "UUID=...;note=Office"  # optional TXT overrides, key=value;key=value
interfaces: ""                  # optional: this host's LAN IPs, comma-separated
```

`kind: airprint` fills in the AirPrint details (IPP on port 631, queue `ipp/print`,
the `_universal` subtype and common TXT keys). Override any of them with `port`,
`txt` (for example `rp=ipp/printer`) or `subtype`.

`kind: custom` publishes any service type: set `type` (for example `_googlecast._tcp`),
`port`, and `txt`.

## Checking it

On a Mac on the same network: `dns-sd -B _ipp._tcp` should list the printer, and
`dns-sd -L "Office Printer" _ipp._tcp` should resolve it to the address you set.
