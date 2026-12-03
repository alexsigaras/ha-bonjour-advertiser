# Bonjour Advertiser for Home Assistant

[![Release](https://img.shields.io/github/v/release/alexsigaras/ha-bonjour-advertiser)](https://github.com/alexsigaras/ha-bonjour-advertiser/releases)
[![CI](https://github.com/alexsigaras/ha-bonjour-advertiser/actions/workflows/ci.yaml/badge.svg)](https://github.com/alexsigaras/ha-bonjour-advertiser/actions/workflows/ci.yaml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A Home Assistant add-on that makes printers and other Bonjour (mDNS) devices on **another
network** show up on this one: across VLANs, a site-to-site VPN, or a second home.

Bonjour announcements never leave the network they start on. A printer one router hop
away still works if you type its IP, but it never appears in the AirPrint menu. This
add-on publishes a listing for each device you configure, pointing at the device's real
IP, so iPhones, iPads and Macs find it like a local printer.

## Features

- **AirPrint in one line per printer:** `kind: airprint` fills in the IPP port, queue,
  `_universal` subtype and the TXT keys iOS and macOS look for.
- **Any Bonjour service:** `kind: custom` publishes any service type with your own port and TXT record.
- **Name, model and location** shown in the print dialog.
- **No cloud, no new ports:** listings are announced on your LAN by Home Assistant itself;
  printing traffic goes straight from your device to the printer.
- Runs on `aarch64`, `amd64` and `armv7`.

## How it works

```
 iPhone / Mac ──(mDNS: "where are printers?")──► LAN
                                                 │
 Home Assistant + Bonjour Advertiser ──answers──┘  "Office Printer is at 192.168.20.15:631"
                                                 │
 iPhone / Mac ──────────(IPP print job)──────────► 192.168.20.15  (other VLAN / VPN / site)
```

The add-on only answers "where is it?". The device must be **reachable by IP** from the
clients (routing and firewall rules are up to you). If your router repeats mDNS between
VLANs (for example UniFi's mDNS proxy), the listing reaches those VLANs too.

## Install

[![Add repository to Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Falexsigaras%2Fha-bonjour-advertiser)

Or by hand:

1. **Settings → Apps → Install app → ⋮ → Repositories**, add
   `https://github.com/alexsigaras/ha-bonjour-advertiser`.
2. Install **Bonjour Advertiser**.
3. List your devices in the **Configuration** tab (see below) and **Start** it.
4. Turn on **Auto update** if you want new releases installed for you.

## Quick example

```yaml
services:
  - name: Office Printer
    kind: airprint
    address: 192.168.20.15
    model: HP OfficeJet 8010 series
    location: Second floor
```

Full option reference, more examples and troubleshooting: **[DOCS.md](bonjour_advertiser/DOCS.md)**.

## Limitations

- Listings are **fixed**: if the device's IP changes, update the configuration
  (give the device a fixed IP or DHCP reservation).
- AirPlay and Chromecast can be published with `kind: custom`, but their TXT records
  carry keys that change over time, so a fixed copy may go stale. AirPrint is the
  reliable case.
- IPv4 only for now.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).
Security issues: please follow [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE). The add-on uses [python-zeroconf](https://github.com/python-zeroconf/python-zeroconf) (LGPL-2.1).
