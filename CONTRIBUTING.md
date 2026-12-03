# Contributing

Thanks for helping. Bug reports, printer TXT records that work (or don't), docs fixes
and code are all welcome.

## Reporting a bug

Open an [issue](https://github.com/alexsigaras/ha-bonjour-advertiser/issues/new/choose) with:

- add-on version, Home Assistant version, and hardware (for example Raspberry Pi 4)
- your configuration (replace anything private)
- the add-on log
- what `dns-sd -B _ipp._tcp` (or the service type you use) shows on a Mac

## Development

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
ruff check . && ruff format --check .
pytest
```

`bonjour_advertiser/advertiser.py` is the whole add-on. Tests in `tests/` build listings
and resolve them over the loopback interface, so no network setup is needed;
`tests/test_end_to_end.py` runs the add-on from an options file and browses for it the way
a Mac would.

To test the container itself (what CI does), with Docker on Linux:

```bash
docker build -t bonjour-advertiser bonjour_advertiser
mkdir -p data && echo '{"interfaces": "127.0.0.1", "services": [{"name": "Office Printer",
  "kind": "airprint", "address": "192.168.20.15"}]}' > data/options.json
docker run -d --name addon --network host -v "$PWD/data:/data:ro" bonjour-advertiser
python tests/check_mdns.py "Office Printer._ipp._tcp.local.=192.168.20.15:631"
docker rm -f addon
```

To try a change on a real Home Assistant, copy the `bonjour_advertiser` folder into the
host's `/addons` folder and install it from **Local apps**.

## Pull requests

- One change per pull request; add or update tests and docs with it.
- If users will notice the change, bump `version` in `bonjour_advertiser/config.yaml`
  (semantic versioning) and add a section to `bonjour_advertiser/CHANGELOG.md`.
- CI must pass: lint, tests, the Home Assistant add-on linter, and the container smoke test.

## Releases

Merging a version bump to `main` is the release. The Release workflow tags `vX.Y.Z`
and publishes a GitHub release with that version's changelog section. Home Assistant
installs then offer the update (or install it themselves with **Auto update** on).

## Code of conduct

This project follows the [Code of Conduct](CODE_OF_CONDUCT.md).
