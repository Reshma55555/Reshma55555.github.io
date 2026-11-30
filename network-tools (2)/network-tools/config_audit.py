"""Basic Cisco IOS config check. Usage: python config_audit.py sample_router.cfg"""
import re
import sys

# (pattern, True if the line should be present, message)
RULES = [
    (r"^enable secret ", True, "No 'enable secret' set"),
    (r"^service password-encryption", True, "Password encryption is off"),
    (r"^enable password ", False, "Weak 'enable password' in use"),
    (r"^\s*transport input .*(telnet|all)", False, "Telnet allowed on a line"),
    (r"^snmp-server community (public|private)\b", False, "Default SNMP community"),
    (r"^ip http server", False, "Unencrypted HTTP server enabled"),
]


def audit(config):
    return [message for pattern, wanted, message in RULES
            if bool(re.search(pattern, config, re.MULTILINE)) != wanted]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1]) as handle:
        findings = audit(handle.read())
    print("\n".join(f"- {f}" for f in findings) or "No findings from these checks")
