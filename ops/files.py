
import os
import glob
import fnmatch
import re
import shutil
import json
from pathlib import Path
from datetime import datetime
from tqdm import tqdm
from send2trash import send2trash
from ops.utils import (
    save_report, get_timestamp, print_success,
    print_error, print_warning, print_info, encode_base64
)


# ── Suspicious patterns to look for inside files ──────────────
SUSPICIOUS_PATTERNS = [
    r"password\s*=\s*['\"].+['\"]",
    r"api[_-]?key\s*=\s*['\"].+['\"]",
    r"eval\(.+\)",
    r"exec\(.+\)",
    r"base64\.b64decode",
    r"import\s+os.*system",
    r"subprocess\.call",
]

# ── Suspicious file extensions ─────────────────────────────────
SUSPICIOUS_EXTENSIONS = ["*.exe", "*.bat", "*.vbs", "*.ps1", "*.sh", "*.py"]

# ── Where quarantined files go ─────────────────────────────────
QUARANTINE_DIR = "data/quarantine"


class FileScanner:
    """
    Scans a directory for suspicious files and patterns.
    Can optionally quarantine flagged files.
    """

    def __init__(self, path, quarantine=False):
        self.path = path
        self.quarantine = quarantine
        self.findings = []

    def _collect_files(self):
        collected = []
        for pattern in SUSPICIOUS_EXTENSIONS:
            matches = glob.glob(
                os.path.join(self.path, "**", pattern),
                recursive=True
            )
            for match in matches:
                if fnmatch.fnmatch(Path(match).name, pattern):
                    collected.append(match)
        return list(set(collected))

    def _scan_file_content(self, filepath):
        hits = []
        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                for line_num, line in enumerate(f, 1):
                    for pattern in SUSPICIOUS_PATTERNS:
                        if re.search(pattern, line, re.IGNORECASE):
                            hits.append({
                                "line": line_num,
                                "pattern": pattern,
                                "content_b64": encode_base64(line.strip())
                            })
        except Exception as e:
            print_error(f"Could not read {filepath}: {e}")
        return hits

    def _quarantine_file(self, filepath):
        """Move a suspicious file to the quarantine directory."""
        Path(QUARANTINE_DIR).mkdir(parents=True, exist_ok=True)
        dest = os.path.join(QUARANTINE_DIR, Path(filepath).name)
        try:
            shutil.move(filepath, dest)
            print_warning(f"Quarantined: {filepath} → {dest}")
        except Exception as e:
            print_error(f"Could not quarantine {filepath}: {e}")

    def run(self):
        """Main scan entry point."""
        print_info(f"Scanning: {self.path}")

        if not Path(self.path).exists():
            print_error(f"Path does not exist: {self.path}")
            return

        files = self._collect_files()

        if not files:
            print_warning("No suspicious file types found.")
            return

        print_info(f"Found {len(files)} file(s) to inspect...")

        for filepath in tqdm(files, desc="Scanning files", unit="file"):
            hits = self._scan_file_content(filepath)
            if hits:
                print_warning(f"Suspicious: {filepath} ({len(hits)} hit(s))")
                self.findings.append({
                    "file": filepath,
                    "hits": hits
                })
                if self.quarantine:
                    self._quarantine_file(filepath)

        self._save_results()

    def _save_results(self):
        """Save scan findings to a JSON report."""
        report = {
            "tool": "file_scanner",
            "timestamp": get_timestamp(),
            "scanned_path": self.path,
            "total_findings": len(self.findings),
            "findings": self.findings
        }
        save_report(report, "reports/scan_report.json")
        print_success(f"Scan complete. {len(self.findings)} suspicious file(s) found.")