from __future__ import annotations

import json
import os
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from keynode import KeyNodeClient
from keynode.exceptions import KeynodeError

app = typer.Typer(help="KeyNode CLI")
run_app = typer.Typer(help="Manage runs")
auth_app = typer.Typer(help="Authentication")
dataset_app = typer.Typer(help="Manage datasets")
source_app = typer.Typer(help="Manage sources")
secret_app = typer.Typer(help="Manage secrets")

app.add_typer(run_app, name="run")
app.add_typer(auth_app, name="auth")
app.add_typer(dataset_app, name="dataset")
app.add_typer(source_app, name="source")
app.add_typer(secret_app, name="secret")

console = Console()
CONFIG_DIR = Path.home() / ".keynode"
CONFIG_FILE = CONFIG_DIR / "config.json"


def load_config() -> dict:
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {}


def save_config(data: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(data, indent=2))


def get_client() -> KeyNodeClient:
    cfg = load_config()
    base_url = cfg.get("base_url") or os.getenv("KEYNODE_BASE_URL") or "https://api.keynode.es"
    api_key = cfg.get("api_key") or os.getenv("KEYNODE_API_KEY")

    if not api_key:
        raise typer.BadParameter("No API key configured. Run: keynode auth login")

    return KeyNodeClient(base_url=base_url, api_key=api_key)


@auth_app.command("login")
def auth_login(
    api_key: str = typer.Option(..., prompt=True, hide_input=True),
    base_url: str = typer.Option("https://api.keynode.es"),
):
    save_config({
        "api_key": api_key,
        "base_url": base_url,
    })
    console.print("[green]KeyNode API key saved.[/green]")


@auth_app.command("whoami")
def auth_whoami():
    try:
        with get_client() as client:
            client.runs.list()
            cfg = load_config()
            console.print("[green]KeyNode authentication OK[/green]")
            console.print(f"Base URL: {cfg.get('base_url')}")
            console.print("API key valid: yes")
    except Exception as e:
        console.print(f"[red]Authentication failed:[/red] {e}")
        raise typer.Exit(code=1)


@run_app.command("list")
def run_list():
    try:
        with get_client() as client:
            data = client.runs.list()
            rows = data.get("rows", [])

            table = Table(title="KeyNode Runs")
            table.add_column("Run ID")
            table.add_column("Name")
            table.add_column("Status")
            table.add_column("Image")

            for r in rows:
                table.add_row(
                    str(r.get("run_id")),
                    str(r.get("name") or "—"),
                    str(r.get("status") or "—"),
                    str(r.get("image") or "—"),
                )

            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@run_app.command("get")
def run_get(run_id: int):
    try:
        with get_client() as client:
            data = client.runs.get(run_id)
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@run_app.command("cancel")
def run_cancel(run_id: int):
    try:
        with get_client() as client:
            data = client.runs.cancel(run_id)
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@run_app.command("retry")
def run_retry(run_id: int):
    try:
        with get_client() as client:
            data = client.runs.retry_now(run_id)
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@run_app.command("create")
def run_create(
    file: str = typer.Option(..., "--file", "-f", help="JSON payload file"),
):
    try:
        payload = json.loads(Path(file).read_text())

        with get_client() as client:
            data = client.runs.create(payload)
            console.print_json(json.dumps(data))
    except FileNotFoundError:
        console.print(f"[red]File not found: {file}[/red]")
        raise typer.Exit(code=1)
    except json.JSONDecodeError as e:
        console.print(f"[red]Invalid JSON in {file}: {e}[/red]")
        raise typer.Exit(code=1)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    
@run_app.command("manifest")
def run_manifest(run_id: int):
    try:
        with get_client() as client:
            data = client.runs.manifest(run_id)
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    
@run_app.command("artifacts")
def run_artifacts(
    run_id: int,
    base: str = typer.Option("out", help="Artifact base path"),
):
    try:
        with get_client() as client:
            data = client.runs.artifacts(run_id, base=base)
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    
@run_app.command("download-manifest")
def run_download_manifest(
    run_id: int,
    output: str | None = typer.Option(None, "--output", "-o"),
):
    try:
        with get_client() as client:
            path = client.runs.download_manifest(run_id, output_path=output)
            console.print(f"[green]Manifest downloaded to:[/green] {path}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    
@run_app.command("resume")
def run_resume(run_id: int):
    try:
        with get_client() as client:
            data = client.runs.resume(run_id)
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    
@run_app.command("clone-retry")
def run_clone_retry(run_id: int):
    try:
        with get_client() as client:
            data = client.runs.clone_retry(run_id)
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    
@dataset_app.command("list")
def dataset_list():
    try:
        with get_client() as client:
            rows = client.datasets.list()

            table = Table(title="KeyNode Datasets")
            table.add_column("ID")
            table.add_column("Name")
            table.add_column("Original filename")
            table.add_column("Size")
            table.add_column("Created")

            for d in rows:
                table.add_row(
                    str(d.get("id", "—")),
                    str(d.get("name", "—")),
                    str(d.get("original_filename", "—")),
                    str(d.get("size_bytes", "—")),
                    str(d.get("created_at", "—")),
                )

            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)

@dataset_app.command("upload")
def dataset_upload(
    file: str = typer.Argument(..., help="Path to dataset file"),
    name: str | None = typer.Option(None, "--name", "-n", help="Dataset name"),
):
    try:
        with get_client() as client:
            data = client.datasets.upload(file, dataset_name=name)
            console.print_json(json.dumps(data))
    except FileNotFoundError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)

@dataset_app.command("download")
def dataset_download(
    dataset_id: int,
    output: str | None = typer.Option(None, "--output", "-o"),
):
    try:
        with get_client() as client:
            path = client.datasets.download(dataset_id, output_path=output)
            console.print(f"[green]Dataset downloaded to:[/green] {path}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)

@dataset_app.command("delete")
def dataset_delete(dataset_id: int):
    try:
        with get_client() as client:
            client.datasets.delete(dataset_id)
            console.print(f"[green]Dataset deleted:[/green] {dataset_id}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)

@source_app.command("list")
def source_list():
    try:
        with get_client() as client:
            rows = client.sources.list()

            table = Table(title="KeyNode Sources")
            table.add_column("ID")
            table.add_column("Filename")
            table.add_column("Size")
            table.add_column("Created")

            for s in rows:
                table.add_row(
                    str(s.get("id", "—")),
                    str(s.get("filename", "—")),
                    str(s.get("size_bytes", "—")),
                    str(s.get("created_at", "—")),
                )

            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    
@source_app.command("upload")
def source_upload(
    file: str = typer.Argument(..., help="Path to source archive"),
):
    try:
        with get_client() as client:
            data = client.sources.upload(file)
            console.print_json(json.dumps(data))
    except FileNotFoundError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)   

@source_app.command("delete")
def source_delete(source_id: int):
    try:
        with get_client() as client:
            client.sources.delete(source_id)
            console.print(f"[green]Source deleted:[/green] {source_id}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    
@run_app.command("download-artifacts")
def run_download_artifacts(
    run_id: int,
    output: str | None = typer.Option(None, "--output", "-o"),
    base: str = typer.Option("out", "--base", help="Artifact base path"),
):
    try:
        with get_client() as client:
            path = client.runs.download_artifacts(run_id, output_path=output, base=base)
            console.print(f"[green]Artifacts downloaded to:[/green] {path}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)

@secret_app.command("list")
def secret_list():
    try:
        with get_client() as client:
            rows = client.secrets.list()

            table = Table(title="KeyNode Secrets")
            table.add_column("ID")
            table.add_column("Name")
            table.add_column("Created")
            table.add_column("Updated")

            for s in rows:
                table.add_row(
                    str(s.get("id", "—")),
                    str(s.get("name", "—")),
                    str(s.get("created_at", "—")),
                    str(s.get("updated_at", "—")),
                )

            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)

@secret_app.command("create")
def secret_create(
    name: str = typer.Option(..., "--name"),
    value: str = typer.Option(..., "--value", prompt=True, hide_input=True),
    description: str | None = typer.Option(None, "--description"),
):
    try:
        with get_client() as client:
            data = client.secrets.create(name=name, value=value, description=description)
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)

@secret_app.command("delete")
def secret_delete(secret_id: int):
    try:
        with get_client() as client:
            client.secrets.delete(secret_id)
            console.print(f"[green]Secret deleted:[/green] {secret_id}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)