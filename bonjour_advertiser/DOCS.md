# Bonjour Advertiser

Makes printers and other Bonjour (mDNS) devices on another network show up on this one.

Bonjour announcements never leave the network they start on, so a printer on another
VLAN, behind a VPN or at another site never appears in AirPrint menus. This add-on
publishes a listing for each device you configure, pointing at the device's real IP.
If your router repeats mDNS between VLANs, the listing reaches those VLANs too.

**Before you start:** the device must be reachable by IP from the phones and computers
that will use it. Check by opening `http://<printer-ip>/` in a browser from one of them.

## Options

### `services` (list)

One entry per device.

| Key | Required | Description |
| --- | --- | --- |
| `name` | yes | Name shown in the print or share menu. Must be unique on your network. |
| `kind` | yes | `airprint` for printers, `custom` for any other service type. |
| `address` | yes | The device's IPv4 address. |
| `model` | no | Printer model, shown as the printer type (`airprint` only; defaults to `name`). |
| `location` | no | Shown as the printer's Location (sets the AirPrint TXT key `note`). |
| `secure` | no | `airprint` only. `true` also publishes Secure AirPrint (`_ipps._tcp`). Turn on for printers that support IPPS (most current ones). |
| `secure_port` | no | Port for Secure AirPrint. Defaults to 443. |
| `port` | `custom`: yes | TCP port. `airprint` defaults to 631. |
| `type` | `custom`: yes | Service type, for example `_googlecast._tcp`. |
| `subtype` | no | Service subtype. `airprint` defaults to `_universal`. |
| `host` | no | The `.local` host name the listing points to. Defaults to a slug of `name`. |
| `txt` | no | Extra or overriding TXT keys: `key=value;key=value`. Values may contain commas. |

What `kind: airprint` fills in for you (override any key with `txt`):

```
type _ipp._tcp, subtype _universal, port 631
txtvers=1  qtotal=1  rp=ipp/print  ty=<model>  product=(<model>)  adminurl=http://<address>/
pdl=application/octet-stream,application/pdf,image/jpeg,image/urf,image/pwg-raster
URF=CP1,MT1-2-8-9-10-11,OB9,OFU0,PQ3-4-5,RS300-600,SRGB24,W8,DM3,IS1,V1.4
Color=T  Duplex=T  kind=document,envelope,photo  priority=0
```

iOS and macOS ask the printer itself for its exact capabilities over IPP once they find it,
so these defaults only need to be close.

### `interfaces` (string, optional)

Comma-separated LAN IP addresses of the Home Assistant host to announce on, for example
`192.168.1.10`. Leave empty to announce on all interfaces.

## Examples

A printer on another VLAN:

```yaml
services:
  - name: Office Printer
    kind: airprint
    address: 192.168.20.15
    model: HP OfficeJet 8010 series
    location: Second floor
```

A printer whose queue isn't `ipp/print` (check the printer's web page or manual):

```yaml
services:
  - name: Brother Laser
    kind: airprint
    address: 10.0.30.40
    txt: "rp=ipp/printer"
```

Match the printer exactly (recommended; macOS uses these details when you add the printer).
Read them from the printer, from a Mac that can reach it:

```
ipptool -tv ipp://192.168.20.15/ipp/print get-printer-attributes.test | \
  grep -E "printer-uuid|printer-make-and-model|document-format-supported|urf-supported"
```

Then copy them into the listing (`model` = make-and-model, `pdl` = document formats,
`URF` = urf-supported, `UUID` without the `urn:uuid:` prefix):

```yaml
services:
  - name: Office Printer
    kind: airprint
    address: 192.168.20.15
    model: HP OfficeJet 8010 series
    secure: true
    txt: "UUID=00000000-0000-0000-0000-000000000000;pdl=application/octet-stream,image/jpeg,image/urf,image/pwg-raster;URF=CP1,MT1-2-8-9-10-11,PQ3-4-5,RS300-600,SRGB24,W8,DM3,IS1,V1.4"
```

Keep the printer's own UUID (optional; helps macOS recognize it as the same printer):

```yaml
services:
  - name: Office Printer
    kind: airprint
    address: 192.168.20.15
    txt: "UUID=00000000-0000-0000-0000-000000000000"
```

Any other service (`custom`):

```yaml
services:
  - name: NAS web page
    kind: custom
    type: _http._tcp
    address: 10.0.40.5
    port: 5000
    txt: "path=/"
```

## Checking it

On a Mac on the same network:

```
dns-sd -B _ipp._tcp                       # the printer should be listed
dns-sd -L "Office Printer" _ipp._tcp      # should resolve to the address you set
```

Then **System Settings → Printers & Scanners → Add Printer**: the printer appears with
Kind **Bonjour**. On an iPhone: **Share → Print → Printer**.

The add-on log lists every listing it publishes, for example:

```
INFO Advertising Office Printer._ipp._tcp.local. -> 192.168.20.15:631 (_universal._sub._ipp._tcp.local.)
```

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Log shows the listing but the Mac/iPhone doesn't see it | The client is on a different VLAN than Home Assistant: turn on your router's mDNS repeater/proxy for both VLANs. |
| Printer appears, but on a Mac "Use" spins and falls back to "Choose a Driver…" | Seen on macOS with a printer one router hop away, even when everything else checks out. Add it from Terminal instead (driverless AirPrint, same result): `lpadmin -p Office_Printer -D "Office Printer" -E -v ipps://<host>.local:443/ipp/print -m everywhere` (use `ipp://<host>.local/ipp/print` without `secure`). |
| Printer appears, but on a Mac "Use" stays on Auto Select | The listing doesn't match the printer: copy `model`, `pdl`, `URF` and `UUID` from `ipptool` (see Examples) and set `secure: true`. |
| Printer appears but printing fails or hangs | The client can't reach the printer's IP: check routing and firewall rules (IPP is TCP 631). |
| Printer appears twice | You're on the printer's own network, where it announces itself too. Harmless; give the listing a different name or leave it. |
| `Skipping <name>: ...` in the log | A required key is missing (for example `type` or `port` for `kind: custom`). |
| Configuration won't save | A key isn't in the table above; check spelling and indentation. |

## Support

Questions and bugs: [GitHub issues](https://github.com/alexsigaras/ha-bonjour-advertiser/issues).
