
import re
import json
from datetime import datetime
from scapy.all import sniff, IP, TCP, UDP, Raw
from ops.utils import (
    save_report, get_timestamp, print_success,
    print_error, print_info, print_warning
)


class PacketSniffer:

    def __init__(self, iface, count=20):
        self.iface = iface
        self.count = count
        self.packets = []
        self.stats = {
            "total": 0,
            "tcp": 0,
            "udp": 0,
            "credentials_found": 0
        }

    def _detect_credentials(self, payload):
        patterns = [
            r"username=\S+",
            r"password=\S+",
            r"user=\S+",
            r"pass=\S+",
            r"login=\S+"
        ]

        found = [
            match
            for pattern in patterns
            for match in re.findall(pattern, payload, re.IGNORECASE)
        ]

        return found

    def _process_packet(self, packet):
        if not packet.haslayer(IP):
            return

        src = packet[IP].src
        dst = packet[IP].dst
        protocol = "OTHER"
        payload = ""

        if packet.haslayer(TCP):
            protocol = "TCP"
            self.stats["tcp"] += 1

        elif packet.haslayer(UDP):
            protocol = "UDP"
            self.stats["udp"] += 1

        if packet.haslayer(Raw):
            payload = packet[Raw].load.decode("utf-8", errors="ignore")

        credentials = self._detect_credentials(payload)

        if credentials:
            self.stats["credentials_found"] += len(credentials)
            print_warning(f"Credentials detected in packet: {credentials}")

        packet_info = {
            "timestamp": get_timestamp(),
            "src": src,
            "dst": dst,
            "protocol": protocol,
            "payload_preview": payload[:100],
            "credentials": credentials
        }

        self.packets.append(packet_info)
        self.stats["total"] += 1

        print_info(f"Packet: {src} → {dst} [{protocol}]")

    def run(self):
        print_info(f"Sniffing {self.count} packets on interface: {self.iface}")
        print_warning("Press Ctrl+C to stop early.")

        try:
            sniff(
                iface=self.iface,
                count=self.count,
                prn=self._process_packet,
                store=False
            )
        except Exception as e:
            print_error(f"Sniffing error: {e}")

        self._save_results()

    def _save_results(self):
        report = {
            "tool": "packet_sniffer",
            "timestamp": get_timestamp(),
            "interface": self.iface,
            "stats": self.stats,
            "packets": self.packets
        }
        save_report(report, "reports/sniff_report.json")
        print_success(f"Sniffing complete. {self.stats['total']} packets captured.")