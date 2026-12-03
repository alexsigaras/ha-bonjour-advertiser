# Security policy

## Supported versions

Only the latest release gets fixes.

## Reporting a vulnerability

Please don't open a public issue. Use GitHub's
[private vulnerability reporting](https://github.com/alexsigaras/ha-bonjour-advertiser/security/advisories/new)
instead. You'll get a reply within a week.

## What this add-on does on your network

- It runs with host networking so it can send and answer mDNS (UDP 5353 multicast) on your LAN.
- It only announces the listings you configure; it opens no other ports and makes no
  outbound connections.
- Anyone on the LAN can see the announced names and addresses, the same as any Bonjour device.
