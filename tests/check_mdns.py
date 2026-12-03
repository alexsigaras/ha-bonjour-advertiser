"""Browse for listings and check they resolve. Used by CI to smoke-test the built container.

Usage: python tests/check_mdns.py "Name._type._tcp.local.=address:port" [...]
Exits 0 once every listing resolves to its expected address and port, 1 after 30 s.
"""

import sys
import time

from zeroconf import IPVersion, Zeroconf


def main(expected):
    want = {}
    for item in expected:
        name, _, target = item.rpartition("=")
        address, _, port = target.rpartition(":")
        want[name] = (address, int(port))

    zc = Zeroconf(interfaces=["127.0.0.1"], ip_version=IPVersion.V4Only)
    try:
        deadline = time.time() + 30
        while want and time.time() < deadline:
            for name, (address, port) in list(want.items()):
                type_ = name.split(".", 1)[1]
                info = zc.get_service_info(type_, name, timeout=2000)
                if info and info.parsed_addresses() == [address] and info.port == port:
                    print(f"OK  {name} -> {address}:{port}")
                    del want[name]
    finally:
        zc.close()
    for name in want:
        print(f"MISSING  {name}")
    return 1 if want else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
