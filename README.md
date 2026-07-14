# CyberSec Ops Toolkit 2.0

---

## Overview

### What does the toolkit do?

CyberSec Ops Toolkit 2.0 is a modular command-line security toolkit built in Python. It brings together defensive, offensive, and automation functionalities into a single entry point. You can scan files for suspicious patterns, scan networks for open ports, capture live network packets, scrape websites, automate browser actions, connect to remote hosts via SSH, serve reports on a local dashboard, and generate merged email reports.

### How to install dependencies?

**Requirements:**
- Python 3.13
- Npcap (for packet sniffing) — https://npcap.com
- Google Chrome (for web automation)

**Install all dependencies:**
```
pip install -r requirements.txt
```

### How to run the toolkit?

```
python main.py <subcommand> [arguments]
```

Show all available subcommands:
```
python main.py --help
```

---

## Subcommands

### scan — File Scanner

Scans a directory recursively for suspicious files and patterns using regex. Can optionally quarantine flagged files by moving them to a quarantine folder.

```
python main.py scan --path data/
python main.py scan --path data/ --quarantine
```

Example output:
```
i Scanning: data/
i Found 2 file(s) to inspect...
⚠ Suspicious: data/sus.py (1 hit(s))
✔ Report saved: reports/scan_report.json
✔ Scan complete. 1 suspicious file(s) found.
```

---

### net-scan — Network Scanner

Scans ports on a target IP address or CIDR range using parallel threads. Randomizes timeouts to simulate realistic scanning behaviour.

```
python main.py net-scan --target 127.0.0.1
python main.py net-scan --target 127.0.0.1 --ports 1-1024
python main.py net-scan --target 192.168.1.0/24 --ports 80-443
```

Example output:
```
i Targets: ['127.0.0.1']
i Scanning 127.0.0.1 (1024 ports)...
✔ Open port found: 127.0.0.1:135
✔ Open port found: 127.0.0.1:445
✔ Scan complete. 4 open port(s) found.
```

---

### sniff — Packet Sniffer

Captures live network packets on a specified interface and detects credentials in plain text payloads using regex.

> ⚠️ Must be run as Administrator. Requires Npcap on Windows.

Find your interface name first:
```
python -c "from scapy.all import get_if_list; print(get_if_list())"
```

Then run:
```
python main.py sniff --iface "\Device\NPF_Loopback" --count 20
```

Example output:
```
i Sniffing 20 packets on interface: \Device\NPF_Loopback
i Packet: 127.0.0.1 → 127.0.0.1 [TCP]
✔ Sniffing complete. 20 packets captured.
```

---

### scrape — Web Scraper

Fetches a webpage and extracts content using CSS selectors. Also detects email addresses in the page using regex.

```
python main.py scrape --url https://example.com
python main.py scrape --url https://example.com --selector h1
```

Example output:
```
i Fetching: https://example.com
✔ Extracted 3 element(s) with selector 'p'
i No email addresses found.
✔ Scrape complete.
```

---

### web-auto — Web Automation

Opens a URL in a headless Chrome browser, extracts the page title, all links and all input fields, and takes a screenshot saved to disk.

```
python main.py web-auto --url https://example.com
```

Example output:
```
i Opening: https://example.com
i Page title: Example Domain
i Links found: 1
i Input fields found: 0
✔ Screenshot saved: data/screenshots/shot.png
✔ Web automation complete.
```

---

### ssh — SSH Automation

Connects to a remote host via SSH and executes a command. Also runs a local whois lookup on the target host.

```
python main.py ssh --host 127.0.0.1 --user username --password password --cmd "whoami"
```

Example output:
```
i Running local command: whois 127.0.0.1
✔ Connected to 127.0.0.1 as username
✔ Output: username
✔ SSH automation complete.
```

---

### serve — HTTP Dashboard

Serves all JSON reports on a local web dashboard. Accessible in the browser at two routes.

```
python main.py serve --port 8080
```

Then open your browser at:
```
http://localhost:8080        → visual HTML dashboard
http://localhost:8080/api    → raw JSON of all reports
```

Press Ctrl+C to stop the server.

---

### report — Reporting & Email

Merges all JSON reports from the reports/ folder into one final report and generates an email alert file.

```
python main.py report --output reports/final_report.json
python main.py report --output reports/final_report.json --email you@example.com
```

Example output:
```
i Loading report: reports/scan_report.json
i Loading report: reports/net_scan_report.json
✔ Merged 2 report(s).
✔ Email saved to: reports/alert_email.eml
✔ Final report saved.
```

---

## Checklist of Required Modules

| Module | Where used |
|---|---|
| argparse | cli.py — subcommand routing and argument parsing |
| base64 | files.py, web_auto.py, report.py — encoding content |
| bs4 | scrape.py — parsing HTML and extracting elements |
| datetime | All subtools — generating timestamps for reports |
| email | report.py — building MIME email alert messages |
| fnmatch | files.py — matching filenames against patterns |
| glob | files.py, serve.py, report.py — finding files by pattern |
| http | serve.py — running the local web dashboard server |
| image_viewer | See known issues section |
| itertools | net.py — chaining port ranges |
| json | All subtools — saving and loading JSON reports |
| os | files.py — path and file system operations |
| paramiko | ssh.py — SSH connections and remote command execution |
| pathlib | files.py, web_auto.py, utils.py — path handling |
| random | net.py — randomizing scan timeouts |
| re | files.py, sniff.py, scrape.py — regex pattern matching |
| requests | scrape.py — fetching webpage content |
| scapy | sniff.py — capturing and analysing live packets |
| selenium | web_auto.py — headless browser automation |
| send2trash | files.py — safely moving files to quarantine |
| shutil | files.py — moving quarantined files |
| socket | net.py — port scanning, report.py — getting hostname |
| subprocess | ssh.py — running local whois commands |
| sys | cli.py — exiting cleanly when no subcommand is given |
| threading | net.py — parallel port scanning |
| time | net.py — delays between thread launches |

---

## Three Self-Chosen New Modules

### 1. ipaddress

**What it does:**
A built-in Python module for creating, manipulating and working with IPv4 and IPv6 addresses and networks. It can expand a CIDR range like `192.168.1.0/24` into a full list of individual IP addresses.

**Why I chose it:**
The original implementation used manual binary bit-shifting to expand CIDR ranges, which was complex and hard to read. The `ipaddress` module replaced twenty lines of math with two clean lines of code.

**Where and how it is used:**
Used in `net.py` inside `_parse_targets()` to expand CIDR ranges into individual target IPs.
```python
import ipaddress

network = ipaddress.ip_network(self.target, strict=False)
return [str(ip) for ip in network.hosts()]
```

---

### 2. rich

**What it does:**
A third-party Python library for beautiful and readable terminal output. It supports colored text, styled panels, progress bars and much more.

**Why I chose it:**
Plain `print()` statements make CLI tools hard to read at a glance. With `rich`, success messages appear in green, errors in red, warnings in yellow and info in cyan — making the output immediately clear and professional.

**Where and how it is used:**
Used in `utils.py` to define all print helper functions used across every subtool.
```python
from rich.console import Console

console = Console()
console.print("[bold green]✔[/bold green] Scan complete.")
console.print("[bold red]✘[/bold red] File not found.")
```

---

### 3. prettytable

**What it does:**
A third-party Python library that formats data into clean ASCII tables directly in the terminal.

**Why I chose it:**
When merging multiple reports, a plain list of findings is hard to read quickly. A formatted table makes the summary immediately scannable.

**Where and how it is used:**
Used in `report.py` inside `_merge_reports()` to display a summary table of all loaded reports.
```python
from prettytable import PrettyTable

table = PrettyTable(["Report", "Findings"])
for name, data in self.merged.items():
    total = data.get("total_findings") or data.get("total_open") or "N/A"
    table.add_row([name, total])
print(table)
```

---

## Known Issues

### image_viewer — Python 3.13 incompatibility
The assignment requires the `image_viewer` module. However, `image_viewer` depends on an older version of `numpy` that is incompatible with Python 3.13 due to the removal of `distutils.msvccompiler`. As a result, `_view_screenshot` was removed from `web_auto.py` entirely. Screenshots are still captured and saved to `data/screenshots/` and their base64 encoded version is stored in the JSON report.

### whois — Windows compatibility
The `whois` command is not available on Windows by default. To use the SSH subtool's local whois lookup, download `whois.exe` from Microsoft Sysinternals and place it in your project folder or add it to your system PATH.
Download: https://learn.microsoft.com/en-us/sysinternals/downloads/whois

### SSH — Windows setup
SSH connections require the OpenSSH server to be enabled on Windows before testing against localhost:
```
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Start-Service sshd
```

### Scapy — Windows interface names
On Windows, Scapy uses long `\Device\NPF_` interface names instead of simple names like `WiFi`. Use this command to list available interfaces:
```
python -c "from scapy.all import get_if_list; print(get_if_list())"
```

---

## Ethical Disclaimer

This toolkit is intended for **educational purposes only**.
Use it exclusively on your own devices or in legal test environments where you have explicit permission to do so.
Unauthorized scanning, sniffing, scraping or accessing systems without permission is illegal and unethical.
The author takes no responsibility for any misuse of this toolkit.
