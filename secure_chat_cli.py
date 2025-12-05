import os
import subprocess
import sys
import time
from rich.console import Console
from rich.panel import Panel
import typer

console = Console()
app = typer.Typer(help="Manage Secure Chat System")

# Use the directory where this script is located
LIBRECHAT_DIR = os.path.dirname(os.path.abspath(__file__))

def run_docker_compose(command, detached=False):
    """Run docker compose command in the correct directory."""
    cmd = ["docker", "compose", "up", "-d"] if command == "up" else ["docker", "compose", command]
    
    try:
        subprocess.run(cmd, cwd=LIBRECHAT_DIR, check=True)
        return True
    except subprocess.CalledProcessError as e:
        console.print(f"[bold red]Error running docker compose {command}: {e}[/bold red]")
        return False

@app.command()
def start():
    """Starts the Secure Chat stack."""
    console.print(Panel("Starting Secure Chat Stack (LibreChat + SearXNG)...", title="Secure Chat"))
    
    # Check if Docker is running
    try:
        subprocess.run(["docker", "info"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    except subprocess.CalledProcessError:
        console.print("[bold red]Docker is not running. Please start Docker Desktop.[/bold red]")
        return

    if run_docker_compose("up", detached=True):
        console.print("[bold green]Stack started successfully![/bold green]")
        console.print("Access LibreChat at: [link=http://localhost:3080]http://localhost:3080[/link]")
        console.print("Access SearXNG at: [link=http://localhost:8080]http://localhost:8080[/link]")

@app.command()
def stop():
    """Stops the Secure Chat stack."""
    console.print(Panel("Stopping Secure Chat Stack...", title="Secure Chat"))
    run_docker_compose("down")
    console.print("[bold green]Stack stopped.[/bold green]")

@app.command()
def status():
    """Checks the status of the stack."""
    try:
        result = subprocess.run(["docker", "compose", "ps"], cwd=LIBRECHAT_DIR, capture_output=True, text=True)
        console.print(result.stdout)
    except Exception as e:
        console.print(f"[red]Error checking status: {e}[/red]")

@app.command()
def audit():
    """Audits Docker logs for potential leaks."""
    console.print(Panel("Auditing Docker Logs for Plaintext Prompts...", title="Security Audit"))
    
    # Get logs from librechat container
    try:
        result = subprocess.run(["docker", "logs", "LibreChat"], capture_output=True, text=True)
        logs = result.stdout + result.stderr
        
        # Simple heuristic: look for "prompt" or user messages in logs
        # This is noisy, but a start.
        suspicious = []
        for line in logs.splitlines():
            if "prompt" in line.lower() or "message" in line.lower():
                # Filter out system messages if possible
                if len(line) < 500: # Only show short snippets
                    suspicious.append(line)
        
        if suspicious:
            console.print(f"[yellow]Found {len(suspicious)} potentially suspicious log lines:[/yellow]")
            for line in suspicious[:10]:
                console.print(f"  - {line}")
            console.print("[yellow]... (check full logs for more)[/yellow]")
        else:
            console.print("[green]No obvious plaintext prompts found in recent logs.[/green]")
            
    except Exception as e:
        console.print(f"[red]Error reading logs: {e}[/red]")

if __name__ == "__main__":
    app()
