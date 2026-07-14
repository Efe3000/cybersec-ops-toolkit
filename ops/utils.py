#contains functions all other modules will 


import json
import os
import base64
from datetime import datetime
from pathlib import Path
from rich.console import Console

console = Console()


def get_timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)


def save_report(data, filepath):
    with open(filepath, "w") as f:
        json.dump(data, f, indent=4)
    console.print(f"[green]✔ Report saved:[/green] {filepath}")


def load_report(filepath):
    if not Path(filepath).exists():
        console.print(f"[red]✘ File not found:[/red] {filepath}")
        return {}
    with open(filepath, "r") as f:
        return json.load(f)


def encode_base64(text):
    return base64.b64encode(text.encode()).decode()


def decode_base64(encoded):
    return base64.b64decode(encoded.encode()).decode()


def print_success(msg: str):
    console.print(f"[bold green]✔[/bold green] {msg}")


def print_error(msg: str):
    console.print(f"[bold red]✘[/bold red] {msg}")


def print_warning(msg: str):
    console.print(f"[bold yellow]⚠[/bold yellow] {msg}")


def print_info(msg: str):
    console.print(f"[bold cyan]ℹ[/bold cyan] {msg}")