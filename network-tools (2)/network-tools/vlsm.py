"""VLSM planner. Usage: python vlsm.py 192.168.10.0/24 sales=60 hr=25 it=10"""
import ipaddress
import sys


def plan(block, needs):
    """Allocate subnets, largest first. needs = {name: host_count}."""
    net = ipaddress.IPv4Network(block)
    cursor = int(net.network_address)
    rows = []
    for name, hosts in sorted(needs.items(), key=lambda n: -n[1]):
        if hosts < 1:
            raise ValueError(f"{name}: host count must be at least 1")
        prefix = 32 - (hosts + 1).bit_length()  # room for network + broadcast
        if prefix < net.prefixlen or cursor + 2 ** (32 - prefix) - 1 > int(net.broadcast_address):
            raise ValueError(f"{name}: not enough space in {block}")
        subnet = ipaddress.IPv4Network((cursor, prefix))
        rows.append((name, hosts, str(subnet), 2 ** (32 - prefix) - 2))
        cursor += subnet.num_addresses
    return rows


if __name__ == "__main__":
    try:
        needs = {k: int(v) for k, v in (a.split("=") for a in sys.argv[2:])}
        if not needs:
            sys.exit(__doc__)
        for name, hosts, subnet, usable in plan(sys.argv[1], needs):
            print(f"{name:12} need {hosts:5}  {subnet:20} usable {usable}")
    except (ValueError, IndexError) as error:
        sys.exit(f"{error}\n{__doc__}")
