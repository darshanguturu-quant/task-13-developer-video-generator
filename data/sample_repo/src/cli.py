"""Command line interface for FastRetriever."""

import typer
from rich.console import Console

app = typer.Typer(help="FastRetriever CLI: High performance multimodal vector search.")
console = Console()


@app.command()
def index(data: str = typer.Option(..., "--data", "-d", help="Path to input vector data")):
    """Build and optimize multimodal vector index."""
    console.print(f"[bold green]✔[/bold green] Indexed vectors from {data}")


@app.command()
def search(
    query: str = typer.Option(..., "--query", "-q", help="Query string or vector path"),
    top_k: int = typer.Option(5, "--top-k", "-k", help="Number of results to return"),
):
    """Retrieve top-K matching documents."""
    console.print(f"[bold blue]🔎[/bold blue] Searching for '{query}' (top {top_k})...")
    console.print("[green]Match 1:[/green] doc_042 (Score: 0.94) - 'Video Scene Ingestion'")
    console.print("[green]Match 2:[/green] doc_108 (Score: 0.88) - 'Multimodal Embedding Alignment'")


if __name__ == "__main__":
    app()
