"""CLI for open-dataroom-context-graph."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from dataroom_context_graph.builder import build_context_graph
from dataroom_context_graph.reporting import write_outputs

app = typer.Typer(
    name="dataroom-context-graph",
    help="Build evidence-backed context graphs from business datarooms.",
    no_args_is_help=True,
)


@app.callback()
def root() -> None:
    """Build evidence-backed context graphs from business datarooms."""


@app.command()
def build(
    input: Annotated[Path, typer.Option("--input", "-i", help="Input dataroom directory.")],
    output: Annotated[Path, typer.Option("--output", "-o", help="Output artifact directory.")] = Path(
        "context-graph"
    ),
) -> None:
    """Build a context graph from a dataroom directory."""

    if not input.exists() or not input.is_dir():
        typer.secho(f"Input dataroom does not exist: {input}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=2)
    try:
        graph, evidence = build_context_graph(input)
    except FileNotFoundError as exc:
        typer.secho(str(exc), fg=typer.colors.RED, err=True)
        raise typer.Exit(code=2) from exc
    write_outputs(graph, evidence, output)
    typer.secho(
        f"Built graph with {graph.summary.node_count} nodes and {graph.summary.edge_count} edges at {output}",
        fg=typer.colors.GREEN,
    )


def main() -> None:
    app()
