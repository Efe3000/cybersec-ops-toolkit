
import argparse
import sys
from rich.console import Console
from rich.panel import Panel

console = Console()

def main():
    console.print(Panel.fit(
        "[bold cyan]CyberSec Ops Toolkit 2.0[/bold cyan]\n"
        "[dim]Defensive, Offensive & Automation functionalities[/dim]",
        border_style="cyan"
    ))

    #Main parser
    parser = argparse.ArgumentParser(
        prog="cybersec-ops",
        description="CyberSec Ops Toolkit 2.0 — modular security automation",
        formatter_class=argparse.RawTextHelpFormatter
    )

    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

     # ── scan ──────────────────────────────────────────────
    scan_parser = subparsers.add_parser("scan", help="Scan files for suspicious patterns")
    scan_parser.add_argument("--path", required=True, help="Directory path to scan")
    scan_parser.add_argument("--quarantine", action="store_true", help="Move suspicious files to quarantine")

    # ── net-scan ──────────────────────────────────────────
    net_parser = subparsers.add_parser("net-scan", help="Scan ports on a host or CIDR range")
    net_parser.add_argument("--target", required=True, help="IP address or CIDR range (e.g. 192.168.1.1 or 192.168.1.0/24)")
    net_parser.add_argument("--ports", default="1-1024", help="Port range to scan (default: 1-1024)")

    # ── sniff ─────────────────────────────────────────────
    sniff_parser = subparsers.add_parser("sniff", help="Capture and analyse network packets")
    sniff_parser.add_argument("--iface", required=True, help="Network interface to sniff on")
    sniff_parser.add_argument("--count", type=int, default=20, help="Number of packets to capture (default: 20)")

    # ── scrape ────────────────────────────────────────────
    scrape_parser = subparsers.add_parser("scrape", help="Scrape a webpage for content and emails")
    scrape_parser.add_argument("--url", required=True, help="URL to scrape")
    scrape_parser.add_argument("--selector", default="p", help="CSS selector to extract (default: p)")

    # ── web-auto ──────────────────────────────────────────
    web_parser = subparsers.add_parser("web-auto", help="Automate browser actions and take screenshots")
    web_parser.add_argument("--url", required=True, help="URL to open in the browser")
    web_parser.add_argument("--screenshot", default="data/screenshots/shot.png", help="Path to save screenshot")

    # ── ssh ───────────────────────────────────────────────
    ssh_parser = subparsers.add_parser("ssh", help="Connect to a remote host via SSH and run commands")
    ssh_parser.add_argument("--host", required=True, help="Remote host IP or hostname")
    ssh_parser.add_argument("--user", required=True, help="SSH username")
    ssh_parser.add_argument("--password", default=None, help="SSH password (optional)")
    ssh_parser.add_argument("--cmd", required=True, help="Command to run on the remote host")

    # ── serve ─────────────────────────────────────────────
    serve_parser = subparsers.add_parser("serve", help="Serve JSON reports via a local web dashboard")
    serve_parser.add_argument("--port", type=int, default=8080, help="Port to serve on (default: 8080)")

    # ── report ────────────────────────────────────────────
    report_parser = subparsers.add_parser("report", help="Merge reports and generate email alert")
    report_parser.add_argument("--output", default="reports/final_report.json", help="Output file for merged report")
    report_parser.add_argument("--email", default=None, help="Email address to send alert to (optional)")

    # ── Parse & route ─────────────────────────────────────
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    # Route to the correct module
    if args.command == "scan":
        from ops.files import FileScanner
        FileScanner(args.path, args.quarantine).run()

    elif args.command == "net-scan":
        from ops.net import NetworkScanner
        NetworkScanner(args.target, args.ports).run()

    elif args.command == "sniff":
        from ops.sniff import PacketSniffer
        PacketSniffer(args.iface, args.count).run()

    elif args.command == "scrape":
        from ops.scrape import WebScraper
        WebScraper(args.url, args.selector).run()

    elif args.command == "web-auto":
        from ops.web_auto import WebAutomation
        WebAutomation(args.url, args.screenshot).run()

    elif args.command == "ssh":
        from ops.ssh import SSHAutomation
        SSHAutomation(args.host, args.user, args.password, args.cmd).run()

    elif args.command == "serve":
        from ops.serve import DashboardServer
        DashboardServer(args.port).run()

    elif args.command == "report":
        from ops.report import ReportManager
        ReportManager(args.output, args.email).run()