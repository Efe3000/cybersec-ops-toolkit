
import paramiko
import subprocess
import json
import os
from datetime import datetime
from dotenv import load_dotenv
from ops.utils import (
    save_report, get_timestamp, print_success,
    print_error, print_warning, print_info
)

load_dotenv()


class SSHAutomation:

    def __init__(self, host=None, user=None, password=None, cmd="whoami"):
        self.host = host or os.getenv("SSH_HOST")
        self.user = user or os.getenv("SSH_USER")
        self.password = password or os.getenv("SSH_PASSWORD")
        self.cmd = cmd
        self.results = []

    def _connect(self):
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        try:
            client.connect(
                hostname=self.host,
                username=self.user,
                password=self.password,
                timeout=10
            )
            print_success(f"Connected to {self.host} as {self.user}")
            return client

        except paramiko.AuthenticationException:
            print_error("Authentication failed — wrong username or password.")
            return None

        except paramiko.SSHException as e:
            print_error(f"SSH error: {e}")
            return None

        except Exception as e:
            print_error(f"Could not connect: {e}")
            return None

    def _run_remote_command(self, client, cmd):
        print_info(f"Running remote command: {cmd}")

        try:
            stdin, stdout, stderr = client.exec_command(cmd)
            output = stdout.read().decode().strip()
            error = stderr.read().decode().strip()

            if output:
                print_success(f"Output:\n{output}")

            if error:
                print_warning(f"Stderr:\n{error}")

            return {"command": cmd, "output": output, "error": error}

        except Exception as e:
            print_error(f"Failed to run command: {e}")
            return {"command": cmd, "output": "", "error": str(e)}

    def _run_local_command(self, cmd):
        print_info(f"Running local command: {cmd}")

        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=15
            )

            output = result.stdout.strip()
            error = result.stderr.strip()

            if output:
                print_success(f"Output:\n{output}")

            if error:
                print_warning(f"Stderr:\n{error}")

            return {"command": cmd, "output": output, "error": error}

        except subprocess.TimeoutExpired:
            print_error("Local command timed out.")
            return {"command": cmd, "output": "", "error": "timeout"}

        except Exception as e:
            print_error(f"Failed to run local command: {e}")
            return {"command": cmd, "output": "", "error": str(e)}

    def run(self):
        whois_result = self._run_local_command(f"whois {self.host}")
        self.results.append({"type": "local", "result": whois_result})

        client = self._connect()

        if client:
            result = self._run_remote_command(client, self.cmd)
            self.results.append({"type": "remote", "result": result})
            client.close()
            print_info("SSH connection closed.")
        else:
            print_error("Skipping remote commands — connection failed.")

        self._save_results()

    def _save_results(self):
        report = {
            "tool": "ssh_automation",
            "timestamp": get_timestamp(),
            "host": self.host,
            "user": self.user,
            "results": self.results
        }
        save_report(report, "reports/ssh_report.json")
        print_success("SSH automation complete.")