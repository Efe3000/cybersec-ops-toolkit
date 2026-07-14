
import json
import base64
import glob
from prettytable import PrettyTable
import socket
from pathlib import Path
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from ops.utils import (
    save_report, get_timestamp, print_success,
    print_error, print_info, print_warning, load_report
)


class ReportManager:

    def __init__(self, output="reports/final_report.json", email=None):
        self.output = output
        self.email = email
        self.merged = {}
#finds and merges all json reports in the reports/folder
    def _merge_reports(self):
        report_files = glob.glob("reports/*.json")

        if not report_files:
            print_warning("No reports found in reports/folder.")
            return

        for filepath in report_files:
            name = Path(filepath).stem
            if name != "final_report":
                self.merged[name] = load_report(filepath)
                print_info(f"Loaded report: {filepath}")

        table = PrettyTable(["Report", "Findings"])
        for name, data in self.merged.items():
            total = data.get("total_findings") or data.get("total_open") or data.get("total_elements") or "N/A"
            table.add_row([name, total])
        print(table)


        print_success(f"Merged {len(self.merged)} report(s).")

    def _get_hostname(self):
        return socket.gethostname()#Get the current machine's hostname using socket.
    
    
    #generates email alerts
    def _build_email(self):
        if not self.email:
            print_warning("No email address provided, skipping email generation.")
            return None

        msg = MIMEMultipart()
        msg["From"] = "cybersec-toolkit@local"
        msg["To"] = self.email
        msg["Subject"] = f"CyberSec Ops Report — {get_timestamp()}"

        body = f"""
CyberSec Ops Toolkit 2.0 — Automated Report
============================================
Generated: {get_timestamp()}
Hostname:  {self._get_hostname()}

Summary:
"""
        for name, data in self.merged.items():
            total = data.get("total_findings") or data.get("total_open") or data.get("total_elements") or "N/A"
            body += f"  - {name}: {total} findings\n"

        msg.attach(MIMEText(body, "plain"))#attaches the text body as the main email text.

        report_json = json.dumps(self.merged, indent=4)
        attachment = MIMEBase("application", "octet-stream")
        attachment.set_payload(report_json.encode())
        encoders.encode_base64(attachment)
        attachment.add_header(
            "Content-Disposition",
            "attachment",
            filename="final_report.json"
        )
        msg.attach(attachment)

        print_success("Email message built successfully.")
        return msg

    def _save_email_to_file(self, msg):
        """Save the email message to a .eml file so it can be inspected."""
        eml_path = "reports/alert_email.eml"
        with open(eml_path, "w") as f:
            f.write(msg.as_string())
        print_success(f"Email saved to: {eml_path}")

    def run(self):
        """Main entry point — merge reports, build email, save results."""
        print_info("Starting report generation...")

        self._merge_reports()

        if not self.merged:
            print_error("Nothing to report.")
            return

        msg = self._build_email()

        if msg:
            self._save_email_to_file(msg)

        self._save_results()

    def _save_results(self):
        report = {
            "tool": "report_manager",
            "timestamp": get_timestamp(),
            "hostname": self._get_hostname(),
            "reports_merged": list(self.merged.keys()),
            "total_reports": len(self.merged),
            "data": self.merged
        }
        save_report(report, self.output)
        print_success("Final report saved.")