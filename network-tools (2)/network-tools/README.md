# Network Tools

Small Python practice tools for network planning and checks. Built with AI assistance.
All sample data is made up. No client or employer data is included.

| Tool | What it does | Run |
|---|---|---|
| `vlsm.py` | Splits an IPv4 block into subnets by host count | `python vlsm.py 192.168.10.0/24 sales=60 hr=25 it=10` |
| `cable_estimate.py` | Estimates cable and flags runs over 90 m | `python cable_estimate.py sample_runs.csv` |
| `config_audit.py` | Flags a few weak settings in a Cisco IOS config | `python config_audit.py sample_router.cfg` |

Tests: `python -m unittest`

The audit covers only six rules and is not a full security review.
