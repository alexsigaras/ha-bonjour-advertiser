# Changelog

## 1.2.2

- Stops promptly and cleanly when Home Assistant stops or restarts the add-on while it is
  still starting up. Before, the stop was ignored until Home Assistant gave up and killed
  the add-on about 10 seconds later, without withdrawing its listings.
- New tests for stopping during start-up, both for the add-on and for the built container.

## 1.2.1

- Runs on Python 3.15 (base image `python:3.15-alpine`, was 3.12), with the latest security
  and bug fixes. No change to how the add-on works or how it is configured.
- Development tools updated: pytest 9.2.0, ruff 0.17.6, `actions/checkout` v7,
  `actions/setup-python` v7. CI now tests on Python 3.15 to match the add-on.
- New end-to-end tests: the add-on is run from an options file and its listings are browsed
  and resolved over mDNS, then checked to disappear when it stops. CI also starts the built
  container and checks its listings resolve.

## 1.2.0

- New `secure` option for AirPrint printers: also publishes Secure AirPrint (`_ipps._tcp`,
  port 443 or `secure_port`), the way most current printers announce themselves.
- Tidier generated host names (`Home GR - HP` → `home-gr-hp`, no repeated dashes).
- Docs: how to copy a printer's exact details with `ipptool` so macOS adds it cleanly.

## 1.1.0

- New `location` option, shown as the printer's Location (AirPrint `note`).

## 1.0.0

- First release: AirPrint and custom service listings, set in the Configuration tab.
