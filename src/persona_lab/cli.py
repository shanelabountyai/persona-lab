"""``persona-lab``: the command-line entry point.

Phase 0 is a stub: ``persona-lab version`` only. The check, score, calibrate and report commands are
specified in ``docs/persona-lab/PRD.md`` section 10 and are not built yet.
"""

from __future__ import annotations

import typer

from persona_lab import __version__

STATEMENT = (
    "Synthetic personas are not real customers. Results are not a substitute for testing with real people. "
    "Synthetic data only. No model call. Not deployed."
)

app = typer.Typer(
    help=f"persona-lab: synthetic persona message tester. {STATEMENT}",
    no_args_is_help=True,
    add_completion=False,
)


@app.callback()
def main() -> None:
    """Keep ``persona-lab`` a command group while it has one command."""


@app.command()
def version() -> None:
    """Print the version and the synthetic-personas statement."""
    typer.echo(f"persona-lab {__version__}")
    typer.echo(STATEMENT)
