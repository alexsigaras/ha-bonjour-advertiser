"""End to end: run the add-on's main() from an options file and browse for it like a Mac would.

Everything runs on loopback, so no real network or printer is needed.
"""

import json
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

from zeroconf import IPVersion, ServiceBrowser, ServiceListener, Zeroconf

import advertiser

OPTIONS = {
    "interfaces": "127.0.0.1",
    "services": [
        {
            "name": "Office Printer",
            "kind": "airprint",
            "address": "192.168.20.15",
            "model": "HP OfficeJet 8010 series",
            "location": "Study",
            "secure": True,
        },
        {
            "name": "NAS",
            "kind": "custom",
            "type": "_http._tcp",
            "address": "10.0.40.5",
            "port": 5000,
            "txt": "path=/",
        },
        # Broken entry (custom without a type): logged and skipped, must not stop the rest.
        {"name": "Broken", "kind": "custom", "address": "10.0.0.9", "port": 80},
    ],
}

TYPES = ["_ipp._tcp.local.", "_ipps._tcp.local.", "_http._tcp.local."]


class Recorder(ServiceListener):
    def __init__(self):
        self.found = {}
        self.removed = set()

    def add_service(self, zc, type_, name):
        info = zc.get_service_info(type_, name, timeout=3000)
        if info:
            self.found[name] = info

    def update_service(self, zc, type_, name):
        pass

    def remove_service(self, zc, type_, name):
        self.removed.add(name)


def wait_for(predicate, seconds=15):
    deadline = time.time() + seconds
    while time.time() < deadline:
        if predicate():
            return True
        time.sleep(0.2)
    return False


def test_addon_advertises_and_withdraws(tmp_path):
    options = tmp_path / "options.json"
    options.write_text(json.dumps(OPTIONS))
    stop = threading.Event()
    run = threading.Thread(target=advertiser.main, args=(str(options), stop), daemon=True)

    client = Zeroconf(interfaces=["127.0.0.1"], ip_version=IPVersion.V4Only)
    rec = Recorder()
    try:
        run.start()
        ServiceBrowser(client, TYPES, rec)
        expected = {
            "Office Printer._ipp._tcp.local.",
            "Office Printer._ipps._tcp.local.",
            "NAS._http._tcp.local.",
        }
        assert wait_for(lambda: expected <= set(rec.found)), sorted(rec.found)
        assert not any(name.startswith("Broken.") for name in rec.found)

        ipp = rec.found["Office Printer._ipp._tcp.local."]
        assert (ipp.parsed_addresses(), ipp.port) == (["192.168.20.15"], 631)
        assert ipp.server == "office-printer.local."
        assert ipp.properties[b"note"] == b"Study"
        assert ipp.properties[b"ty"] == b"HP OfficeJet 8010 series"

        ipps = rec.found["Office Printer._ipps._tcp.local."]
        assert (ipps.parsed_addresses(), ipps.port) == (["192.168.20.15"], 443)
        assert ipps.properties[b"TLS"] == b"1.2"

        nas = rec.found["NAS._http._tcp.local."]
        assert (nas.parsed_addresses(), nas.port) == (["10.0.40.5"], 5000)
        assert nas.properties[b"path"] == b"/"

        # Stopping the add-on sends goodbyes, so the listings disappear from browsers.
        stop.set()
        run.join(timeout=15)
        assert not run.is_alive()
        assert wait_for(lambda: expected <= rec.removed), sorted(rec.removed)
    finally:
        stop.set()
        client.close()


def test_sigterm_while_starting_stops_cleanly(tmp_path):
    """Home Assistant may stop the add-on while it is still registering listings."""
    options = tmp_path / "options.json"
    options.write_text(json.dumps(OPTIONS))
    addon_dir = Path(__file__).resolve().parent.parent / "bonjour_advertiser"
    proc = subprocess.Popen(
        [sys.executable, "-u", "-c", f"import advertiser; advertiser.main({str(options)!r})"],
        cwd=addon_dir,
        stderr=subprocess.PIPE,
        text=True,
    )
    time.sleep(1.5)  # long enough to start, short of registering all three listings
    proc.send_signal(signal.SIGTERM)
    _, log = proc.communicate(timeout=10)
    assert proc.returncode == 0, log
    assert "Stopping; withdrawing" in log
