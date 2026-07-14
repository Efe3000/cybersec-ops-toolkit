

import json
import os
import glob
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from ops.utils import (
    get_timestamp, print_success,
    print_error, print_info, load_report
)


class DashboardHandler(BaseHTTPRequestHandler):

    def _load_all_reports(self):
        #Find and load all JSON reports from the reports/ folder.
        report_files = glob.glob("reports/*.json")
        reports = {}

        for filepath in report_files:
            name = Path(filepath).stem
            reports[name] = load_report(filepath)

        return reports

    def _serve_html(self, reports):
        #Builds a simple HTML page showing all reports.
        rows = ""

        for name, data in reports.items():
            rows += f"""
            <tr>
                <td>{name}</td>
                <td><pre>{json.dumps(data, indent=2)}</pre></td>
            </tr>
            """

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>CyberSec Ops Dashboard</title>
            <style>
                body    {{ font-family: monospace; background: #0d0d0d; color: #00ff99; padding: 20px; }}
                h1      {{ color: #00ccff; }}
                table   {{ width: 100%; border-collapse: collapse; }}
                td      {{ border: 1px solid #333; padding: 10px; vertical-align: top; }}
                pre     {{ white-space: pre-wrap; word-wrap: break-word; color: #ffffff; }}
                td:first-child {{ color: #00ccff; width: 200px; }}
            </style>
        </head>
        <body>
            <h1>CyberSec Ops Toolkit  Report Dashboard</h1>
            <p>Generated: {get_timestamp()}</p>
            <table>
                <tr><th>Report</th><th>Content</th></tr>
                {rows}
            </table>
        </body>
        </html>
        """

        return html

    def do_GET(self):
        try:
            if self.path == "/":
                reports = self._load_all_reports()
                html = self._serve_html(reports)
                self._respond(200, "text/html", html.encode())

            elif self.path == "/api":
                reports = self._load_all_reports()
                raw = json.dumps(reports, indent=4)
                self._respond(200, "application/json", raw.encode())

            else:
                self._respond(404, "text/plain", b"404 - Not found")

        except Exception as e:
            print_error(f"Request error: {e}")
            self._respond(500, "text/plain", b"500 - Internal server error")

    def _respond(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print_info(f"Request: {args[0]}")


class DashboardServer:

    def __init__(self, port=8080):
        self.port = port

    def run(self):
        server = HTTPServer(("", self.port), DashboardHandler)
        print_success(f"Dashboard running at http://localhost:{self.port}")
        print_info("Press Ctrl+C to stop.")

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print_info("Server stopped.")