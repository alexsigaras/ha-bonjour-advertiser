"""Tests for building listings and resolving them over loopback mDNS."""

import time

import pytest
from zeroconf import IPVersion, ServiceBrowser, ServiceListener, Zeroconf

import advertiser

PRINTER = {
    "name": "Office Printer",
    "kind": "airprint",
    "address": "192.168.20.15",
    "model": "HP OfficeJet 8010 series",
}


def test_parse_txt_keeps_commas_and_strips_spaces():
    assert advertiser.parse_txt(" a=1 ; URF=CP1,W8 ;; empty= ") == {
        "a": "1",
        "URF": "CP1,W8",
        "empty": "",
    }


def test_airprint_defaults():
    info = advertiser.build_info(PRINTER)
    assert info.type == "_universal._sub._ipp._tcp.local."
    assert info.name == "Office Printer._ipp._tcp.local."
    assert info.port == 631
    assert info.server == "office-printer.local."
    assert info.parsed_addresses() == ["192.168.20.15"]
    props = info.properties
    assert props[b"rp"] == b"ipp/print"
    assert props[b"ty"] == b"HP OfficeJet 8010 series"
    assert b"image/urf" in props[b"pdl"]


def test_txt_overrides_and_location_wins_over_note():
    svc = dict(PRINTER, txt="rp=ipp/printer;note=old", location="Second floor")
    props = advertiser.build_info(svc).properties
    assert props[b"rp"] == b"ipp/printer"
    assert props[b"note"] == b"Second floor"


def test_custom_requires_type_and_port():
    with pytest.raises(ValueError):
        advertiser.build_info({"name": "X", "kind": "custom", "address": "10.0.0.1", "port": 80})
    with pytest.raises(ValueError):
        advertiser.build_info(
            {"name": "X", "kind": "custom", "address": "10.0.0.1", "type": "_http._tcp"}
        )


def test_custom_service():
    info = advertiser.build_info(
        {
            "name": "NAS",
            "kind": "custom",
            "type": "_http._tcp",
            "address": "10.0.40.5",
            "port": 5000,
            "txt": "path=/",
        }
    )
    assert info.type == "_http._tcp.local."
    assert info.port == 5000
    assert info.properties[b"path"] == b"/"


def test_listing_resolves_over_loopback():
    info = advertiser.build_info(PRINTER)
    server = Zeroconf(interfaces=["127.0.0.1"], ip_version=IPVersion.V4Only)
    client = Zeroconf(interfaces=["127.0.0.1"], ip_version=IPVersion.V4Only)
    found = {}

    class Listener(ServiceListener):
        def add_service(self, zc, type_, name):
            resolved = zc.get_service_info(type_, name, timeout=3000)
            if resolved:
                found[type_] = (resolved.parsed_addresses(), resolved.port)

        def update_service(self, zc, type_, name):
            pass

        def remove_service(self, zc, type_, name):
            pass

    try:
        server.register_service(info)
        ServiceBrowser(client, ["_ipp._tcp.local.", "_universal._sub._ipp._tcp.local."], Listener())
        deadline = time.time() + 10
        while len(found) < 2 and time.time() < deadline:
            time.sleep(0.2)
    finally:
        client.close()
        server.close()

    assert found["_ipp._tcp.local."] == (["192.168.20.15"], 631)
    assert found["_universal._sub._ipp._tcp.local."] == (["192.168.20.15"], 631)
