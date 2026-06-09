import json

from typer.testing import CliRunner

from dataroom_context_graph.cli import app


def test_cli_help_displays_build_command():
    result = CliRunner().invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "build" in result.output


def test_build_command_writes_graph_artifacts(mini_dataroom, tmp_path):
    output = tmp_path / "graph"

    result = CliRunner().invoke(
        app, ["build", "--input", str(mini_dataroom), "--output", str(output)]
    )

    assert result.exit_code == 0, result.output
    assert (output / "graph.json").exists()
    assert (output / "evidence_index.json").exists()
    assert (output / "report.md").exists()
    assert (output / "graph.html").exists()
    graph = json.loads((output / "graph.json").read_text())
    assert graph["summary"]["node_count"] >= 6
    assert graph["summary"]["edge_count"] >= 5
