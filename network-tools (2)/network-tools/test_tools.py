import unittest

from cable_estimate import estimate
from config_audit import audit
from vlsm import plan


class ToolTests(unittest.TestCase):
    def test_vlsm(self):
        rows = plan("192.168.10.0/24", {"hr": 25, "sales": 60})
        self.assertEqual([r[2] for r in rows], ["192.168.10.0/26", "192.168.10.64/27"])

    def test_vlsm_full(self):
        with self.assertRaises(ValueError):
            plan("10.0.0.0/30", {"a": 3})

    def test_cable(self):
        result = estimate([("a", 90), ("b", 90), ("c", 90), ("d", 91)])
        self.assertEqual((result["boxes"], result["too_long"]), (1, ["d"]))

    def test_audit(self):
        good = "service password-encryption\nenable secret 5 x\n transport input ssh\n"
        self.assertEqual(audit(good), [])
        self.assertIn("Telnet allowed on a line", audit(good + " transport input telnet\n"))


if __name__ == "__main__":
    unittest.main()
