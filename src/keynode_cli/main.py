from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Optional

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
backup_app = typer.Typer(help="Manage backups")
gpu_app = typer.Typer(help="Browse GPU catalog")
apikey_app = typer.Typer(help="Manage API keys")
image_app = typer.Typer(help="Browse pre-built images")
inference_app = typer.Typer(help="Manage inference endpoints")
models_app = typer.Typer(help="Manage private model registry")
billing_app = typer.Typer(help="Billing & credit info")

app.add_typer(run_app, name="run")
app.add_typer(auth_app, name="auth")
app.add_typer(dataset_app, name="dataset")
app.add_typer(source_app, name="source")
app.add_typer(secret_app, name="secret")
app.add_typer(backup_app, name="backup")
app.add_typer(gpu_app, name="gpu")
app.add_typer(apikey_app, name="apikey")
app.add_typer(image_app, name="image")
app.add_typer(inference_app, name="inference")
app.add_typer(models_app, name="models")
app.add_typer(billing_app, name="billing")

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


@run_app.command("metrics")
def run_metrics(
    run_id: int,
    step: int = typer.Option(5, "--step", help="Aggregation step in seconds"),
):
    try:
        with get_client() as client:
            data = client.runs.metrics(run_id, step_s=step)
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@run_app.command("wait")
def run_wait(
    run_id: int,
    timeout: float | None = typer.Option(None, "--timeout", help="Max seconds to wait"),
    poll: float = typer.Option(5.0, "--poll", help="Poll interval in seconds"),
):
    """Wait until a run reaches a terminal state."""
    try:
        with get_client() as client:
            console.print(f"Waiting for run [bold]{run_id}[/bold]...")
            run = client.runs.wait(run_id, poll_interval=poll, timeout=timeout)
            status = run.get("status", "unknown")
            color = "green" if status == "completed" else "red"
            console.print(f"Run {run_id} finished with status: [{color}]{status}[/{color}]")
    except TimeoutError as e:
        console.print(f"[yellow]{e}[/yellow]")
        raise typer.Exit(code=1)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    
@run_app.command("logs")
def run_logs(
    run_id: int,
    follow: bool = typer.Option(False, "-f", "--follow", help="Stream logs in real time"),
    tail: int = typer.Option(200, "--tail", help="Number of lines to show"),
):
    """Show run logs. Use -f to stream in real time."""
    try:
        with get_client() as client:
            if not follow:
                data = client.runs.logs(run_id, tail=tail)
                for line in data.get("lines", []):
                    console.print(line, highlight=False)
            else:
                console.print(f"[dim]Streaming logs for run {run_id} (Ctrl+C to stop)...[/dim]")
                try:
                    for line in client.runs.logs_follow(run_id, tail=tail):
                        console.print(line, highlight=False)
                except KeyboardInterrupt:
                    console.print("\n[dim]Log streaming stopped.[/dim]")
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


# ---------------------------------------------------------------------------
# backup commands
# ---------------------------------------------------------------------------

@backup_app.command("list")
def backup_list(
    run_id: int | None = typer.Option(None, "--run-id", help="Filter by run ID"),
    status: str | None = typer.Option(None, "--status", help="Filter by status"),
):
    try:
        with get_client() as client:
            rows = client.backups.list(run_id=run_id, status=status)

            table = Table(title="KeyNode Backups")
            table.add_column("ID")
            table.add_column("Name")
            table.add_column("Run ID")
            table.add_column("Status")
            table.add_column("Size")
            table.add_column("Created")
            table.add_column("Expires")

            for b in rows:
                table.add_row(
                    str(b.get("id", "—")),
                    str(b.get("name") or "—"),
                    str(b.get("run_id") or "—"),
                    str(b.get("status") or "—"),
                    str(b.get("size_bytes") or "—"),
                    str(b.get("created_at") or "—"),
                    str(b.get("expires_at") or "—"),
                )

            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@backup_app.command("delete")
def backup_delete(backup_id: int):
    try:
        with get_client() as client:
            client.backups.delete(backup_id)
            console.print(f"[green]Backup deleted:[/green] {backup_id}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


# ---------------------------------------------------------------------------
# gpu commands
# ---------------------------------------------------------------------------

@gpu_app.command("list")
def gpu_list(
    region: str | None = typer.Option(None, "--region", help="Filter by region"),
    model: str | None = typer.Option(None, "--model", help="Filter by model name (partial match)"),
    min_vram: int | None = typer.Option(None, "--min-vram", help="Minimum VRAM in GB"),
    max_price: float | None = typer.Option(None, "--max-price", help="Maximum price per hour (€)"),
    audited: bool | None = typer.Option(None, "--audited/--no-audited", help="Filter by audited providers"),
):
    try:
        with get_client() as client:
            rows = client.gpu.list(
                region=region,
                gpu_model=model,
                min_vram=min_vram,
                max_price=max_price,
                audited=audited,
            )

            table = Table(title="KeyNode GPU Catalog")
            table.add_column("Model")
            table.add_column("VRAM")
            table.add_column("Available")
            table.add_column("Price/hr")
            table.add_column("Regions")
            table.add_column("DL Score")
            table.add_column("Tags")

            for g in rows:
                price = g.get("min_price_per_hour")
                table.add_row(
                    str(g.get("model", "—")),
                    f"{g.get('vram_gb', '?')} GB",
                    str(g.get("units_available", 0)),
                    f"€{price:.3f}" if price is not None else "—",
                    ", ".join(g.get("regions") or []),
                    str(g.get("dl_score", "—")),
                    ", ".join(g.get("tags") or []),
                )

            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@gpu_app.command("pricing")
def gpu_pricing(
    tier: str | None = typer.Option(None, "--tier", help="Filter by tier: entry, mid, high, frontier"),
):
    """Show reference GPU pricing — per-second billing in EUR."""
    try:
        with get_client() as client:
            rows = client.gpu.pricing(tier=tier)

            table = Table(title="KeyNode GPU Pricing (EUR per GPU-second)")
            table.add_column("#", style="dim")
            table.add_column("GPU Model", style="bold")
            table.add_column("VRAM", justify="right")
            table.add_column("Architecture")
            table.add_column("EUR/hour", justify="right")
            table.add_column("EUR/second", justify="right", style="green")
            table.add_column("EUR/day", justify="right")
            table.add_column("Tier")
            table.add_column("Best for", style="dim")

            tier_colors = {"entry": "green", "mid": "cyan", "high": "yellow", "frontier": "magenta"}

            for i, g in enumerate(rows, 1):
                t = g.get("tier", "")
                tc = tier_colors.get(t, "white")
                table.add_row(
                    str(i),
                    g.get("model", "—"),
                    f"{g.get('vram_gb', '?')} GB",
                    g.get("architecture", "—"),
                    f"€{g['eur_per_hour']:.3f}",
                    f"€{g['eur_per_second']:.6f}",
                    f"€{g['eur_per_day']:.2f}",
                    f"[{tc}]{t}[/{tc}]",
                    g.get("best_for", ""),
                )

            console.print(table)
            console.print(f"\n[dim]All prices in EUR. Billed per GPU-second. Scale-to-zero endpoints stop billing when idle.[/dim]")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@gpu_app.command("stats")
def gpu_stats():
    try:
        with get_client() as client:
            data = client.gpu.stats()
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@gpu_app.command("detail")
def gpu_detail(
    model: str = typer.Argument(..., help="GPU model name"),
    vram_gb: int | None = typer.Option(None, "--vram", help="VRAM in GB"),
    region: str | None = typer.Option(None, "--region"),
):
    try:
        with get_client() as client:
            data = client.gpu.detail(model=model, vram_gb=vram_gb, region=region)
            console.print_json(json.dumps(data))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


# ---------------------------------------------------------------------------
# apikey commands
# ---------------------------------------------------------------------------

@apikey_app.command("list")
def apikey_list():
    try:
        with get_client() as client:
            rows = client.api_keys.list()

            table = Table(title="KeyNode API Keys")
            table.add_column("ID")
            table.add_column("Name")
            table.add_column("Prefix")
            table.add_column("Created")
            table.add_column("Last used")

            for k in rows:
                table.add_row(
                    str(k.get("api_key_id", "—")),
                    str(k.get("name", "—")),
                    str(k.get("key_prefix", "—")),
                    str(k.get("created_at", "—")),
                    str(k.get("last_used_at") or "never"),
                )

            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@apikey_app.command("create")
def apikey_create(
    name: str = typer.Option(..., "--name", "-n", help="Descriptive name for the key"),
    expires_in_days: int | None = typer.Option(None, "--expires-in-days", help="Key expiry in days"),
):
    try:
        with get_client() as client:
            data = client.api_keys.create(name=name, expires_in_days=expires_in_days)
            console.print(f"[yellow]Save this key now — it will not be shown again:[/yellow]")
            console.print(f"\n  [bold green]{data.get('api_key')}[/bold green]\n")
            console.print(f"Name: {data.get('name')}  |  Prefix: {data.get('key_prefix')}  |  ID: {data.get('api_key_id')}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@apikey_app.command("revoke")
def apikey_revoke(api_key_id: int):
    try:
        with get_client() as client:
            client.api_keys.revoke(api_key_id)
            console.print(f"[green]API key revoked:[/green] {api_key_id}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


# ═══════════════════════════ IMAGE ═══════════════════════════


@image_app.command("list")
def image_list(
    category: str = typer.Option(None, help="Filter: training, interactive"),
    gpu: bool = typer.Option(None, "--gpu/--no-gpu", help="Filter by GPU requirement"),
):
    """List available pre-built images."""
    try:
        with get_client() as client:
            images = client.images.list(category=category, gpu_required=gpu)
            if not images:
                console.print("[yellow]No images found[/yellow]")
                return
            table = Table(title="KeyNode Images")
            table.add_column("ID", style="cyan")
            table.add_column("Name", style="bold")
            table.add_column("Category")
            table.add_column("GPU")
            table.add_column("Description", max_width=50)
            for img in images:
                table.add_row(
                    img["id"],
                    img["name"],
                    img["category"],
                    "Yes" if img["gpu_required"] else "No",
                    img["description"][:50] + "..." if len(img["description"]) > 50 else img["description"],
                )
            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@image_app.command("detail")
def image_detail(image_id: str):
    """Show details for a specific image."""
    try:
        with get_client() as client:
            img = client.images.get(image_id)
            console.print(f"\n[bold cyan]{img['name']}[/bold cyan]  ({img['id']})")
            console.print(f"Image:    {img['image']}")
            console.print(f"Category: {img['category']}")
            console.print(f"GPU:      {'Required' if img['gpu_required'] else 'Not required'}")
            console.print(f"Python:   {img.get('python_version', 'N/A')}")
            console.print(f"CUDA:     {img.get('cuda_version') or 'N/A'}")
            console.print(f"\n{img['description']}")
            if img.get("use_cases"):
                console.print(f"\n[bold]Use cases:[/bold] {', '.join(img['use_cases'])}")
            if img.get("preinstalled"):
                console.print(f"\n[bold]Pre-installed:[/bold] {', '.join(img['preinstalled'])}")
            console.print()
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


# ── Inference commands ──────────────────────────────────────────


@inference_app.command("models")
def inference_models():
    """List available inference models."""
    try:
        with get_client() as client:
            models = client.inference.models()
            table = Table(title="Inference Models")
            table.add_column("ID", style="cyan")
            table.add_column("Name")
            table.add_column("Price/hr", justify="right")
            table.add_column("Min VRAM", justify="right")
            table.add_column("GPU Rec.")
            for m in models:
                table.add_row(
                    str(m["id"]),
                    m["name"],
                    f"${m['pricePerHour']:.2f}",
                    f"{m.get('minVram', '?')} GB",
                    m.get("recommendedGpu", "—"),
                )
            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


def _print_inference_create_result(result: dict):
    console.print(f"\n[green]Endpoint created![/green]")
    console.print(f"  ID:         {result['endpoint_id']}")
    console.print(f"  Name:       {result['name']}")
    console.print(f"  Source:     {result.get('source_type', 'catalog')}")
    if result.get("hf_model_id"):
        console.print(f"  HF Model:   {result['hf_model_id']}")
    if result.get("source_run_id"):
        console.print(f"  From Run:   #{result['source_run_id']}")
    console.print(f"  Status:     {result['status']}")
    console.print(f"  Price/hr:   ${result.get('price_per_hour', 0):.2f}")
    console.print(f"\n[bold yellow]API Key (save now, shown only once):[/bold yellow]")
    console.print(f"  {result['api_key']}")
    console.print()


@inference_app.command("create")
def inference_create(
    name: str = typer.Argument(..., help="Endpoint name (lowercase, hyphens, 3-48 chars)"),
    model_id: str = typer.Argument(..., help="Catalog model ID (e.g. llama3-8b). Use 'create-hf' for HuggingFace models"),
    gpu_qty: Optional[int] = typer.Option(None, "--gpus", help="Number of GPUs (1, 2, 4, 8)"),
    memory_gb: Optional[int] = typer.Option(None, "--memory", help="Pod RAM in GB"),
    min_vram_gb: Optional[int] = typer.Option(None, "--min-vram", help="Minimum GPU VRAM in GB (scheduler picks best-fit)"),
    region_pref: str = typer.Option("any", "--region", help="Region: any, eu-west, eu-central"),
    idle_timeout: int = typer.Option(120, "--idle-timeout", help="Scale-to-zero after N minutes idle (0 = never)"),
    max_spend: Optional[float] = typer.Option(None, "--max-spend", help="Max spend in EUR (auto-suspend when reached)"),
):
    """Create inference endpoint from catalog model."""
    try:
        with get_client() as client:
            result = client.inference.create_catalog(
                name=name,
                model_id=model_id,
                gpu_qty=gpu_qty,
                memory_gb=memory_gb,
                min_vram_gb=min_vram_gb,
                region_pref=region_pref,
                idle_timeout_minutes=idle_timeout,
                max_spend_eur=max_spend,
            )
            _print_inference_create_result(result)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@inference_app.command("create-hf")
def inference_create_hf(
    name: str = typer.Argument(..., help="Endpoint name (lowercase, hyphens, 3-48 chars)"),
    hf_model_id: str = typer.Argument(..., help="HuggingFace model ID (e.g. meta-llama/Llama-3.1-8B-Instruct)"),
    gpu_qty: int = typer.Option(1, "--gpus", help="Number of GPUs (1, 2, 4, 8)"),
    memory_gb: int = typer.Option(16, "--memory", help="Pod RAM in GB"),
    min_vram_gb: Optional[int] = typer.Option(None, "--min-vram", help="Minimum GPU VRAM in GB"),
    hf_token: Optional[str] = typer.Option(None, "--hf-token", envvar="HF_TOKEN", help="HuggingFace token (for gated models)"),
    region_pref: str = typer.Option("any", "--region", help="Region: any, eu-west, eu-central"),
    idle_timeout: int = typer.Option(120, "--idle-timeout", help="Scale-to-zero after N minutes idle (0 = never)"),
    max_spend: Optional[float] = typer.Option(None, "--max-spend", help="Max spend in EUR (auto-suspend when reached)"),
):
    """Deploy any HuggingFace model as inference endpoint."""
    try:
        with get_client() as client:
            result = client.inference.create_hf(
                name=name,
                hf_model_id=hf_model_id,
                gpu_qty=gpu_qty,
                memory_gb=memory_gb,
                min_vram_gb=min_vram_gb,
                hf_token=hf_token,
                region_pref=region_pref,
                idle_timeout_minutes=idle_timeout,
                max_spend_eur=max_spend,
            )
            _print_inference_create_result(result)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@inference_app.command("deploy-run")
def inference_deploy_run(
    name: str = typer.Argument(..., help="Endpoint name (lowercase, hyphens, 3-48 chars)"),
    run_id: int = typer.Argument(..., help="Training run ID to deploy"),
    gpu_qty: Optional[int] = typer.Option(None, "--gpus", help="Number of GPUs"),
    memory_gb: Optional[int] = typer.Option(None, "--memory", help="Pod RAM in GB"),
    min_vram_gb: Optional[int] = typer.Option(None, "--min-vram", help="Minimum GPU VRAM in GB"),
    region_pref: str = typer.Option("any", "--region", help="Region: any, eu-west, eu-central"),
    idle_timeout: int = typer.Option(120, "--idle-timeout", help="Scale-to-zero after N minutes idle (0 = never)"),
    max_spend: Optional[float] = typer.Option(None, "--max-spend", help="Max spend in EUR (auto-suspend when reached)"),
):
    """Deploy a fine-tuned model from a completed training run."""
    try:
        with get_client() as client:
            result = client.inference.deploy_from_run(
                name=name,
                run_id=run_id,
                gpu_qty=gpu_qty,
                memory_gb=memory_gb,
                min_vram_gb=min_vram_gb,
                region_pref=region_pref,
                idle_timeout_minutes=idle_timeout,
                max_spend_eur=max_spend,
            )
            _print_inference_create_result(result)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@inference_app.command("deployable-runs")
def inference_deployable_runs():
    """List completed training runs that can be deployed as inference endpoints."""
    try:
        with get_client() as client:
            runs = client.inference.deployable_runs()
            if not runs:
                console.print("[dim]No deployable runs found.[/dim]")
                return
            table = Table(title="Deployable Runs")
            table.add_column("Run ID", style="cyan")
            table.add_column("Name")
            table.add_column("GPU")
            table.add_column("VRAM")
            table.add_column("Finished")
            for r in runs:
                table.add_row(
                    str(r["id"]),
                    r.get("name", "—"),
                    r.get("assignedGpuModel") or "—",
                    f"{r.get('assignedGpuVramGb', '?')} GB",
                    r.get("finishedAt", "—"),
                )
            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@inference_app.command("list")
def inference_list():
    """List your inference endpoints."""
    try:
        with get_client() as client:
            endpoints = client.inference.list()
            if not endpoints:
                console.print("[dim]No inference endpoints.[/dim]")
                return
            table = Table(title="Inference Endpoints")
            table.add_column("ID", style="cyan")
            table.add_column("Name")
            table.add_column("Model")
            table.add_column("Status")
            table.add_column("URL")
            table.add_column("GPU")
            table.add_column("Tokens (P/C)", justify="right")
            for ep in endpoints:
                status = ep["status"]
                color = {"ready": "green", "provisioning": "yellow", "suspended": "dim", "failed": "red", "degraded": "red"}.get(status, "white")
                table.add_row(
                    str(ep["id"]),
                    ep["name"],
                    ep.get("modelId", "—"),
                    f"[{color}]{status}[/{color}]",
                    ep.get("endpointUrl") or "—",
                    ep.get("gpuModel") or "—",
                    f"{ep.get('totalPromptTokens', 0)}/{ep.get('totalGeneratedTokens', 0)}",
                )
            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@inference_app.command("get")
def inference_get(endpoint_id: int):
    """Get details of an inference endpoint."""
    try:
        with get_client() as client:
            ep = client.inference.get(endpoint_id)
            console.print_json(json.dumps(ep))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@inference_app.command("suspend")
def inference_suspend(endpoint_id: int):
    """Suspend an inference endpoint (stops billing, releases GPU)."""
    try:
        with get_client() as client:
            result = client.inference.suspend(endpoint_id)
            console.print(f"[green]Endpoint {endpoint_id} suspended.[/green]")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)
    
@inference_app.command("resume")
def inference_resume(endpoint_id: int):
    """Resume an inference endpoint (resume billing, retain GPU)."""
    try:
        with get_client() as client:
            result = client.inference.resume(endpoint_id)
            console.print(f"[green]Endpoint {endpoint_id} resumed.[/green]")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)



@inference_app.command("delete")
def inference_delete(endpoint_id: int):
    """Delete an inference endpoint permanently."""
    try:
        with get_client() as client:
            result = client.inference.delete(endpoint_id)
            console.print(f"[green]Endpoint {endpoint_id} deleted.[/green]")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@inference_app.command("logs")
def inference_logs(
    endpoint_id: int = typer.Argument(..., help="Endpoint ID"),
    tail: int = typer.Option(200, help="Number of lines to show"),
):
    """Show recent logs for an inference endpoint."""
    try:
        with get_client() as client:
            result = client.inference.logs(endpoint_id, tail=tail)
            lines = result.get("logs") or result.get("lines") or []
            if isinstance(lines, list):
                for line in lines:
                    console.print(line, highlight=False)
            elif isinstance(lines, str):
                console.print(lines, highlight=False)
            else:
                console.print_json(json.dumps(result))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@inference_app.command("analytics")
def inference_analytics(
    endpoint_id: int = typer.Argument(..., help="Endpoint ID"),
    period: str = typer.Option("24h", help="Period: 6h, 24h, 7d, 30d"),
):
    """Show analytics for an inference endpoint."""
    try:
        with get_client() as client:
            data = client.inference.analytics(endpoint_id, period=period)
            s = data.get("summary", {})

            console.print(f"\n[bold]Analytics for endpoint {endpoint_id}[/bold] (period: {period})\n")

            table = Table(show_header=False, box=None, padding=(0, 2))
            table.add_column("Metric", style="dim")
            table.add_column("Value", style="bold")

            table.add_row("Total Cost", f"€{s.get('totalCost', 0):.4f}")
            table.add_row("GPU-Seconds", f"{s.get('totalGpuSeconds', 0):.1f}")
            table.add_row("Requests", str(s.get("totalRequests", 0)))
            table.add_row("Failures", str(s.get("totalFailures", 0)))
            table.add_row("Avg Latency", f"{s.get('avgLatencyMs', 0):.0f} ms")
            table.add_row("Avg GPU Util", f"{s.get('avgGpuUtil', 0):.0f}%")
            table.add_row("Prompt Tokens", str(s.get("totalPromptTokens", 0)))
            table.add_row("Gen Tokens", str(s.get("totalGenTokens", 0)))
            table.add_row("Uptime", f"{s.get('uptimeMinutes', 0)} min")
            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@inference_app.command("spend-cap")
def inference_spend_cap(
    endpoint_id: int = typer.Argument(..., help="Endpoint ID"),
    max_spend: float = typer.Argument(..., help="Max spend in EUR"),
):
    """Set or update spend cap for an inference endpoint."""
    try:
        with get_client() as client:
            result = client.inference.update_spend_cap(endpoint_id, max_spend)
            console.print(f"[green]Spend cap for endpoint {endpoint_id} set to €{max_spend:.2f}.[/green]")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@inference_app.command("rotate-key")
def inference_rotate_key(endpoint_id: int = typer.Argument(..., help="Endpoint ID")):
    """Rotate the API key for an inference endpoint."""
    try:
        with get_client() as client:
            result = client.inference.rotate_api_key(endpoint_id)
            new_key = result.get("api_key") or result.get("new_api_key") or "—"
            console.print(f"[green]API key rotated for endpoint {endpoint_id}.[/green]")
            console.print(f"  New key: [cyan]{new_key}[/cyan]")
            console.print("[dim]Save this key — it won't be shown again.[/dim]")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


# ── Models (Private Registry) ─────────────────────────────────────────────────


@models_app.command("list")
def models_list():
    """List registered models in the private registry."""
    try:
        with get_client() as client:
            models = client.models.list()
            if not models:
                console.print("[dim]No registered models.[/dim]")
                return
            table = Table(title="Model Registry")
            table.add_column("ID", style="cyan")
            table.add_column("Name")
            table.add_column("Version", justify="right")
            table.add_column("Base Model")
            table.add_column("Engine")
            table.add_column("Modality")
            table.add_column("Status")
            table.add_column("Created")
            for m in models:
                status = m.get("verificationStatus", "—")
                color = {"verified": "green", "pending": "yellow", "failed": "red"}.get(status, "white")
                table.add_row(
                    str(m["id"]),
                    m["name"],
                    str(m.get("version", "—")),
                    m.get("baseModel") or "—",
                    m.get("servingEngine") or "—",
                    m.get("modality") or "—",
                    f"[{color}]{status}[/{color}]",
                    m.get("createdAt", "—")[:10] if m.get("createdAt") else "—",
                )
            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@models_app.command("get")
def models_get(model_id: int):
    """Get details of a registered model."""
    try:
        with get_client() as client:
            m = client.models.get(model_id)
            console.print_json(json.dumps(m))
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@models_app.command("upload")
def models_upload(
    file: str = typer.Argument(..., help="Path to .tar.gz artifact"),
    artifact_kind: str = typer.Option("lora_adapter", help="lora_adapter or full_model"),
    base_model: Optional[str] = typer.Option(None, help="Base model HF ID"),
    source_run_id: Optional[int] = typer.Option(None, help="Source training run ID"),
):
    """Upload a model artifact (.tar.gz) to the encrypted registry."""
    from pathlib import Path as P

    path = P(file)
    if not path.exists():
        console.print(f"[red]File not found: {file}[/red]")
        raise typer.Exit(code=1)

    try:
        with get_client() as client:
            result = client.models.upload(
                str(path),
                artifact_kind,
                base_model=base_model,
                source_run_id=source_run_id,
            )
            console.print(f"[green]Artifact uploaded successfully.[/green]")
            console.print(f"  Artifact ID: [cyan]{result['artifactId']}[/cyan]")
            console.print(f"  Kind: {result['artifactKind']}")
            console.print(f"  Status: {result['uploadStatus']}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@models_app.command("register")
def models_register(
    name: str = typer.Argument(..., help="Model name"),
    source_run_id: Optional[int] = typer.Option(None, help="Source training run ID"),
    artifact_id: Optional[int] = typer.Option(None, help="Uploaded artifact ID"),
    artifact_kind: str = typer.Option("lora_adapter", help="lora_adapter or full_model"),
    base_model: Optional[str] = typer.Option(None, help="Base model HF ID"),
    serving_engine: str = typer.Option("vllm", help="Serving engine"),
    modality: str = typer.Option("text", help="Model modality"),
):
    """Register a model in the private registry."""
    try:
        with get_client() as client:
            result = client.models.register(
                name,
                source_run_id=source_run_id,
                artifact_id=artifact_id,
                artifact_kind=artifact_kind,
                base_model=base_model,
                serving_engine=serving_engine,
                modality=modality,
            )
            if result.get("reused"):
                console.print(f"[yellow]Model already registered (ID: {result['id']}).[/yellow]")
            else:
                console.print(f"[green]Model registered (ID: {result['id']}, v{result['version']}).[/green]")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@models_app.command("deploy")
def models_deploy(
    model_id: int = typer.Argument(..., help="Model ID to deploy"),
    name: str = typer.Option("my-inference-api", help="Endpoint name"),
    gpu_qty: int = typer.Option(1, help="Number of GPUs"),
    memory_gb: int = typer.Option(8, help="Memory in GB"),
    min_vram_gb: int = typer.Option(4, help="Minimum VRAM in GB"),
):
    """Deploy a registered model as an inference endpoint."""
    try:
        with get_client() as client:
            result = client.models.deploy(
                model_id,
                name=name,
                gpu_qty=gpu_qty,
                memory_gb=memory_gb,
                min_vram_gb=min_vram_gb,
            )
            console.print(f"[green]Model {model_id} deployed as endpoint {result.get('endpoint_id', '?')}.[/green]")
            console.print(f"  Name: {result.get('name', '—')}")
            console.print(f"  Status: {result.get('status', '—')}")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@models_app.command("delete")
def models_delete(model_id: int):
    """Delete a registered model from the registry."""
    try:
        with get_client() as client:
            client.models.delete(model_id)
            console.print(f"[green]Model {model_id} deleted.[/green]")
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


# ── Billing ────────────────────────────────────────────────────────────────────


@billing_app.command("me")
def billing_me(
    period: str = typer.Option("7d", help="Period: 7d, 1m, 3m, 6m, 1y"),
):
    """Show your credit balance, spending, and GPU billing summary."""
    try:
        with get_client() as client:
            data = client.billing.me(period=period)

            console.print(f"\n[bold]Billing Summary[/bold] (period: {period})\n")

            # Credit & spending overview
            table = Table(show_header=False, box=None, padding=(0, 2))
            table.add_column("Metric", style="dim")
            table.add_column("Value", style="bold")
            table.add_row("Credit Balance", f"€{data.get('credit', 0):.2f}")
            table.add_row("Monthly Credits Added", f"€{data.get('current_month_credits', 0):.2f}")
            table.add_row("Compute Spending (30d)", f"€{data.get('estimated_spending', 0):.2f}")
            table.add_row("Inference Spending", f"€{data.get('inference_spending', 0):.4f}")
            console.print(table)

            # GPU billing
            gpu = data.get("gpu_billing", {})
            if gpu.get("monthly_gpu_seconds", 0) > 0:
                console.print(f"\n[bold]GPU Billing (this month)[/bold]\n")
                gpu_table = Table(show_header=False, box=None, padding=(0, 2))
                gpu_table.add_column("Metric", style="dim")
                gpu_table.add_column("Value", style="bold")
                gpu_table.add_row("GPU-Seconds", f"{gpu['monthly_gpu_seconds']:.1f}")
                gpu_table.add_row("GPU-Hours", f"{gpu['monthly_gpu_hours']:.2f}")
                gpu_table.add_row("GPU Cost", f"€{gpu['monthly_gpu_cost_eur']:.4f}")
                console.print(gpu_table)

                # Endpoint breakdown
                endpoints = gpu.get("endpoint_breakdown", [])
                if endpoints:
                    console.print(f"\n[bold]Endpoint Breakdown[/bold]\n")
                    ep_table = Table()
                    ep_table.add_column("ID", style="cyan")
                    ep_table.add_column("Name")
                    ep_table.add_column("Status")
                    ep_table.add_column("GPU-sec", justify="right")
                    ep_table.add_column("Requests", justify="right")
                    ep_table.add_column("Cost (EUR)", justify="right")
                    ep_table.add_column("Rate (EUR/s)", justify="right")
                    for ep in endpoints:
                        status = ep.get("status", "—")
                        color = {
                            "ready": "green", "starting": "yellow",
                            "suspended": "dim", "failed": "red",
                        }.get(status, "white")
                        ep_table.add_row(
                            str(ep["endpoint_id"]),
                            ep["name"],
                            f"[{color}]{status}[/{color}]",
                            f"{ep['gpu_seconds']:.1f}",
                            str(ep["requests"]),
                            f"{ep['cost_eur']:.4f}",
                            f"{ep['price_per_second']:.6f}",
                        )
                    console.print(ep_table)

            # Recent transactions (last 10)
            txns = data.get("transactions", [])[:10]
            if txns:
                console.print(f"\n[bold]Recent Transactions[/bold]\n")
                tx_table = Table()
                tx_table.add_column("Date")
                tx_table.add_column("Type")
                tx_table.add_column("Description")
                tx_table.add_column("Amount (EUR)", justify="right")
                for tx in txns:
                    amt = tx.get("amount", 0)
                    color = "green" if amt > 0 else "red"
                    tx_table.add_row(
                        tx.get("date", "—")[:16],
                        tx.get("type", "—"),
                        tx.get("description", "—"),
                        f"[{color}]{amt:+.4f}[/{color}]",
                    )
                console.print(tx_table)

    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)


@billing_app.command("plans")
def billing_plans():
    """List available billing plans."""
    try:
        with get_client() as client:
            plans = client.billing.plans()
            if not plans:
                console.print("[dim]No billing plans available.[/dim]")
                return
            table = Table(title="Billing Plans")
            table.add_column("Code", style="cyan")
            table.add_column("Name")
            table.add_column("Price (EUR/mo)", justify="right")
            table.add_column("Storage (GB)", justify="right")
            for p in plans:
                table.add_row(
                    p["code"],
                    p["name"],
                    f"€{p['price_eur_month']:.2f}",
                    str(p["storage_gb"]),
                )
            console.print(table)
    except KeynodeError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(code=1)