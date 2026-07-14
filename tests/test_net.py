import unittest
from ops.net import NetworkScanner


class TestNetworkScanner(unittest.TestCase):

    def test_parse_ports(self):
        scanner = NetworkScanner("127.0.0.1", "1-10")
        self.assertEqual(len(scanner.ports), 10)
        self.assertEqual(scanner.ports[0], 1)
        self.assertEqual(scanner.ports[-1], 10)

    def test_parse_single_target(self):
        scanner = NetworkScanner("127.0.0.1")
        targets = scanner._parse_targets()
        self.assertEqual(targets, ["127.0.0.1"])

    def test_parse_cidr_target(self):
        scanner = NetworkScanner("192.168.1.0/30")
        targets = scanner._parse_targets()
        self.assertTrue(len(targets) > 0)

    def test_closed_port(self):
        scanner = NetworkScanner("127.0.0.1", "1-1")
        scanner._scan_port("127.0.0.1", 1)
        self.assertEqual(len(scanner.open_ports), 0)


if __name__ == "__main__":
    unittest.main()