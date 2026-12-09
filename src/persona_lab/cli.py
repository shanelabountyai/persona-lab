"""``persona-lab``: the command-line entry point.

Phase 1 adds ``check``. The score, calibrate and report commands are specified in
``docs/persona-lab/PRD.md`` section 10 and are not built yet.
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from persona_lab import __version__
from persona_lab.errors import InputError
from persona_lab.load import load_personas, load_rubric, load_variants

STATEMENT = (
    "Synthetic personas are not real customers. Results are not a substitute for testing with real people. "
    "Synthetic data only. No model call. Not deployed."
)

app = typer.Typer(
    help=f"persona-lab: synthetic persona message tester. {STATEMENT}",
    no_args_is_help=True,
    add_completion=False,
)


PERSONAS = Path("fixtures/personas")
VARIANTS = Path("fixtures/variants")
RUBRIC = Path("fixtures/rubric.yaml")


@app.callback()
def main() -> None:
    """Score message variants against synthetic personas."""


@app.command()
def version() -> None:
    """Print the version and the synthetic-personas statement."""
    typer.echo(f"persona-lab {__version__}")
    typer.echo(STATEMENT)


@app.command()
def check(
    personas: Annotated[Path, typer.Option(help="Directory of persona YAML files.")] = PERSONAS,
    variants: Annotated[Path, typer.Option(help="Directory of variant set YAML files.")] = VARIANTS,
    rubric: Annotated[Path, typer.Option(help="The rubric YAML file.")] = RUBRIC,
) -> None:
    """Validate every input file. Exit 0 if all are valid, 2 with the file and key if not."""
    typer.echo(STATEMENT)
    try:
        loaded_personas = load_personas(personas)
        loaded_variants = load_variants(variants)
        load_rubric(rubric)
    except InputError as exc:
        typer.echo(f"error: {exc}", err=True)
        raise typer.Exit(2) from None
    typer.echo(f"{len(loaded_personas)} personas, {len(loaded_variants)} variants, rubric valid.")
