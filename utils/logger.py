from rich.console import Console
from rich.text import Text
from datetime import datetime

console = Console()

LEVEL_STYLES = {
    "info": "bold cyan",
    "warn": "bold yellow",
    "error": "bold red",
    "success": "bold green",
}


def log(tag: str, message: str, level: str = "info"):
    style = LEVEL_STYLES.get(level, "white")
    time = datetime.now().strftime("%H:%M:%S")
    console.print(f"[dim]{time}[/dim] [{style}]{tag.upper()}[/{style}] {message}")
