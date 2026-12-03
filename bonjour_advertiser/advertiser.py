"""Bonjour Advertiser: publish fixed mDNS (Bonjour) listings for devices on another network.

Bonjour announcements stay on the network they start on. This add-on publishes a
listing for each configured device, pointing at the device's real IP, so devices
behind a router or VPN show up in AirPrint (and other Bonjour) menus here.
"""

import json
import logging
import re
import signal
import socket
import sys
import threading

from zeroconf import InterfaceChoice, IPVersion, ServiceInfo, Zeroconf

OPTIONS = "/data/options.json"
log = logging.getLogger("bonjour-advertiser")

AIRPRINT_TXT = {
    "txtvers": "1",
    "qtotal": "1",
    "rp": "ipp/print",
    "pdl": "application/octet-stream,application/pdf,image/jpeg,image/urf,image/pwg-raster",
    "URF": "CP1,MT1-2-8-9-10-11,OB9,OFU0,PQ3-4-5,RS300-600,SRGB24,W8,DM3,IS1,V1.4",
    "Color": "T",
    "Duplex": "T",
    "kind": "document,envelope,photo",
    "priority": "0",
}


def parse_txt(raw):
    """'key=value;key=value' -> dict. Values may contain commas."""
    out = {}
    for part in (raw or "").split(";"):
        part = part.strip()
        if not part:
            continue
        key, _, value = part.partition("=")
        out[key.strip()] = value.strip()
    return out


def slug(text):
    """'Home GR - HP 8015e' -> 'home-gr-hp-8015e'."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def expand(svc):
    """Fill in a service entry from its kind. Returns (type, subtype, port, host, txt)."""
    kind = svc.get("kind", "custom")
    txt = {}
    if kind == "airprint":
        type_, subtype, port = "_ipp._tcp", "_universal", 631
        model = svc.get("model") or svc["name"]
        txt.update(AIRPRINT_TXT)
        txt.update({"ty": model, "product": f"({model})", "adminurl": f"http://{svc['address']}/"})
    else:
        type_, subtype, port = svc.get("type"), None, None
        if not type_:
            raise ValueError(f"{svc['name']}: 'type' is required for kind custom")
    subtype = svc.get("subtype") or subtype
    port = svc.get("port") or port
    if not port:
        raise ValueError(f"{svc['name']}: 'port' is required")
    txt.update(parse_txt(svc.get("txt")))
    if svc.get("location"):
        txt["note"] = svc["location"]  # AirPrint shows this as the printer's Location
    host = svc.get("host") or slug(svc["name"])
    return type_, subtype, int(port), host, txt


def _info(svc, type_, subtype, port, host, txt):
    base = type_.rstrip(".")
    if not base.endswith(".local"):
        base += ".local"
    base += "."
    full_type = f"{subtype}._sub.{base}" if subtype else base
    return ServiceInfo(
        full_type,
        f"{svc['name']}.{base}",
        addresses=[socket.inet_aton(svc["address"])],
        port=port,
        properties=txt,
        server=f"{host}.local.",
    )


def build_infos(svc):
    """All listings for one service entry: one, or two for a secure AirPrint printer."""
    type_, subtype, port, host, txt = expand(svc)
    infos = [_info(svc, type_, subtype, port, host, txt)]
    if svc.get("kind") == "airprint" and svc.get("secure"):
        secure_txt = dict(txt, TLS=txt.get("TLS", "1.2"))
        infos.append(
            _info(svc, "_ipps._tcp", subtype, int(svc.get("secure_port") or 443), host, secure_txt)
        )
    return infos


def build_info(svc):
    """The first (main) listing for a service entry."""
    return build_infos(svc)[0]


def main(options_path=OPTIONS, stop=None):
    """Advertise everything in the options file until SIGTERM/SIGINT (or `stop` is set)."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    # Handle stop signals from the start: registering takes a couple of seconds per listing,
    # and as PID 1 in the container an unhandled SIGTERM is ignored until Docker kills us.
    if stop is None:
        stop = threading.Event()
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, lambda *_: stop.set())

    try:
        with open(options_path, encoding="utf-8") as f:
            opts = json.load(f)
    except FileNotFoundError:
        opts = {}

    raw_if = (opts.get("interfaces") or "").strip()
    interfaces = [i.strip() for i in raw_if.split(",") if i.strip()] or InterfaceChoice.All
    zc = Zeroconf(interfaces=interfaces, ip_version=IPVersion.V4Only)

    infos = []
    for svc in opts.get("services") or []:
        try:
            built = build_infos(svc)
        except (KeyError, ValueError, OSError) as err:
            log.error("Skipping %s: %s", svc.get("name", "?"), err)
            continue
        for info in built:
            if stop.is_set():
                break
            zc.register_service(info, allow_name_change=False)
            infos.append(info)
            log.info(
                "Advertising %s -> %s:%s (%s)", info.name, svc["address"], info.port, info.type
            )
    if not infos and not stop.is_set():
        log.warning("Nothing to advertise; add services in the Configuration tab")

    stop.wait()

    log.info("Stopping; withdrawing %d listing(s)", len(infos))
    for info in infos:
        zc.unregister_service(info)
    zc.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
