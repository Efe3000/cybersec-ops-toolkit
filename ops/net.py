
import itertools
import socket
import threading
import random
import time
import json
import ipaddress
from datetime import datetime
from tqdm import tqdm
from ops.utils import (
    save_report, get_timestamp, print_success,
    print_error, print_warning, print_info
)


class NetworkScanner:

    def __init__(self, target, ports="1-1024"):
        self.target = target
        self.ports = self._parse_ports(ports)
        self.open_ports = []
        self.lock = threading.Lock()

    def _parse_ports(self, ports):
        start, end = ports.split("-")
        return list(range(int(start), int(end) + 1))

    def _parse_targets(self):
        if "/" not in self.target:
            return [self.target]

        network = ipaddress.ip_network(self.target, strict=False)
        return [str(ip) for ip in network.hosts()]

    def _scan_port(self, ip, port):
        try:
            timeout = round(random.uniform(0.3, 0.7), 2)
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((ip, port))
            sock.close()

            if result == 0:
                with self.lock:
                    self.open_ports.append({"ip": ip, "port": port})
                    print_success(f"Open port found: {ip}:{port}")
        except Exception:
            pass

    def _scan_target(self, ip):
        #Scan all ports on a single IP using threads.
        print_info(f"Scanning {ip} ({len(self.ports)} ports)...")

        all_ports = list(itertools.chain(self.ports))
        threads = []

        for port in tqdm(all_ports, desc=f"Scanning {ip}", unit="port"):
            t = threading.Thread(target=self._scan_port, args=(ip, port))
            threads.append(t)
            t.start()
            time.sleep(random.uniform(0.001, 0.005))

        for t in threads:
            t.join()

    def run(self):
        targets = self._parse_targets()
        print_info(f"Targets: {targets}")

        for ip in targets:
            self._scan_target(ip)

        self._save_results()

    def _save_results(self):
        report = {
            "tool": "network_scanner",
            "timestamp": get_timestamp(),
            "target": self.target,
            "open_ports": self.open_ports,
            "total_open": len(self.open_ports)
        }
        save_report(report, "reports/net_scan_report.json")
        print_success(f"Scan complete. {len(self.open_ports)} open port(s) found.")