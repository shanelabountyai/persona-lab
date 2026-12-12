"""``persona-lab``: the command-line entry point.

``check``, ``score``, ``calibrate`` and ``report`` (``docs/persona-lab/PRD.md`` section 10).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, NoReturn

import typer

from persona_lab import STATEMENT, __version__
from persona_lab.calibration import Calibration, calibrate, lines
from persona_lab.canonical import dumps, file_hashes, results_json
from persona_lab.errors import InputError
from persona_lab.judge import FakeJudge
from persona_lab.load import (
    load_judge,
    load_labels,
    load_personas,
    load_prompt,
    load_rubric,
    load_variants,
)
from persona_lab.models import JudgeFile, Persona, Rubric, Variant
from persona_lab.report import load_results, render
from persona_lab.scoring import PersonaResult, score_all

app = typer.Typer(
    help=f"persona-lab: synthetic persona message tester. {STATEMENT}",
    no_args_is_help=True,
    add_completion=False,
)


PERSONAS = Path("fixtures/personas")
VARIANTS = Path("fixtures/variants")
RUBRIC = Path("fixtures/rubric.yaml")
PROMPT = Path("fixtures/judge/prompt.txt")
RESPONSES = Path("fixtures/judge/responses.yaml")
LABELS = Path("fixtures/calibration/labels.yaml")

PersonasOpt = Annotated[Path, typer.Option(help="Directory of persona YAML files.")]
VariantsOpt = Annotated[Path, typer.Option(help="Directory of variant set YAML files.")]
RubricOpt = Annotated[Path, typer.Option(help="The rubric YAML file.")]
PromptOpt = Annotated[Path, typer.Option(help="The judge prompt template.")]
ResponsesOpt = Annotated[Path, typer.Option(help="Recorded fake-judge responses.")]
LabelsOpt = Annotated[Path, typer.Option(help="Synthetic calibration labels.")]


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
    personas: PersonasOpt = PERSONAS,
    variants: VariantsOpt = VARIANTS,
    rubric: RubricOpt = RUBRIC,
    prompt: PromptOpt = PROMPT,
    responses: ResponsesOpt = RESPONSES,
    labels: LabelsOpt = LABELS,
) -> None:
    """Validate every input file. Exit 0 if all are valid, 2 with the file and key if not.

    It loads the same six inputs as ``score`` with the same loaders, so an input that ``score`` refuses is
    refused here too (PRD 10: "validate all inputs").
    """
    typer.echo(STATEMENT)
    try:
        loaded_personas = load_personas(personas)
        loaded_variants = load_variants(variants)
        load_rubric(rubric)
        load_prompt(prompt)
        judge_file = load_judge(responses, loaded_personas, loaded_variants)
        label_file = load_labels(labels, loaded_personas, loaded_variants)
    except InputError as exc:
        _fail(exc)
    typer.echo(f"{len(loaded_personas)} personas, {len(loaded_variants)} variants, rubric valid.")
    typer.echo(
        f"Judge prompt valid, {len(judge_file.responses)} judge responses, "
        f"{len(label_file.labels)} synthetic labels."
    )


def _fail(exc: InputError) -> NoReturn:
    typer.echo(f"error: {exc}", err=True)
    raise typer.Exit(2) from None


def _not_a_directory(out: Path) -> None:
    if out.is_dir():
        _fail(InputError(out.as_posix(), "(file)", "is a directory; --out needs a file path"))


@dataclass(frozen=True)
class _Run:
    personas: list[Persona]
    variants: list[Variant]
    rubric: Rubric
    judge_file: JudgeFile
    results: tuple[PersonaResult, ...]
    calibration: Calibration
    inputs: dict[str, str]


def _run(personas: Path, variants: Path, rubric: Path, prompt: Path, responses: Path, labels: Path) -> _Run:
    """Load, score and calibrate. Any invalid input exits 2 before anything is written (PL-09)."""
    try:
        loaded_personas = load_personas(personas)
        loaded_variants = load_variants(variants)
        loaded_rubric = load_rubric(rubric)
        judge_file = load_judge(responses, loaded_personas, loaded_variants)
        label_file = load_labels(labels, loaded_personas, loaded_variants)
        judge = FakeJudge(load_prompt(prompt), judge_file)
    except InputError as exc:
        _fail(exc)
    files = [*sorted(personas.glob("*.yaml")), *sorted(variants.glob("*.yaml")), rubric, prompt, responses,
             labels]  # fmt: skip
    return _Run(
        loaded_personas,
        loaded_variants,
        loaded_rubric,
        judge_file,
        score_all(loaded_personas, loaded_variants, loaded_rubric, judge),
        calibrate(label_file, loaded_personas, loaded_variants, judge),
        file_hashes(files),
    )


@app.command()
def score(
    out: Annotated[Path, typer.Option(help="Where to write the results JSON.")],
    personas: PersonasOpt = PERSONAS,
    variants: VariantsOpt = VARIANTS,
    rubric: RubricOpt = RUBRIC,
    prompt: PromptOpt = PROMPT,
    responses: ResponsesOpt = RESPONSES,
    labels: LabelsOpt = LABELS,
) -> None:
    """Score every variant against every persona and write canonical JSON."""
    typer.echo(STATEMENT)
    _not_a_directory(out)
    run = _run(personas, variants, rubric, prompt, responses, labels)
    text = dumps(results_json(run.results, run.calibration, run.judge_file, run.inputs))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    for result in run.results:
        ranked = "; ".join(
            f"{r.rank} {r.variant} ({r.total}{', tied' if r.tied else ''}{', blocked' if r.blocked else ''})"
            for r in result.ranking
        )
        skipped = f"; not scored: {', '.join(result.not_scored)}" if result.not_scored else ""
        typer.echo(f"{result.persona.id}: {ranked or 'no variants on its channels'}{skipped}")
    typer.echo(f"Wrote {out.as_posix()}.")


@app.command(name="calibrate")
def calibrate_command(
    personas: PersonasOpt = PERSONAS,
    variants: VariantsOpt = VARIANTS,
    rubric: RubricOpt = RUBRIC,
    prompt: PromptOpt = PROMPT,
    responses: ResponsesOpt = RESPONSES,
    labels: LabelsOpt = LABELS,
) -> None:
    """Compare the fake judge with the synthetic labels. Synthetic labels only."""
    typer.echo(STATEMENT)
    for line in lines(_run(personas, variants, rubric, prompt, responses, labels).calibration):
        typer.echo(line)


@app.command()
def report(
    results: Annotated[Path, typer.Option(help="The results JSON written by `score`.")],
    out: Annotated[Path, typer.Option(help="Where to write the static HTML report.")],
) -> None:
    """Render one static HTML page from a results JSON. No script, no external request."""
    typer.echo(STATEMENT)
    _not_a_directory(out)
    try:
        page = render(load_results(results))
    except InputError as exc:
        _fail(exc)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    typer.echo(f"Wrote {out.as_posix()}.")
