# Changelog

## 1.2.0

- New `secure` option for AirPrint printers: also publishes Secure AirPrint (`_ipps._tcp`,
  port 443 or `secure_port`), the way most current printers announce themselves.
- Tidier generated host names (`Home GR - HP` → `home-gr-hp`, no repeated dashes).
- Docs: how to copy a printer's exact details with `ipptool` so macOS adds it cleanly.

## 1.1.0

- New `location` option, shown as the printer's Location (AirPrint `note`).

## 1.0.0

- First release: AirPrint and custom service listings, set in the Configuration tab.
