"""Strict loaders (PRD 4). Every failure is an :class:`InputError` naming the file and the key."""

from __future__ import annotations

import unicodedata
from pathlib import Path
from string import Template
from typing import Any

import yaml
from pydantic import BaseModel, ValidationError

from persona_lab.errors import InputError
from persona_lab.models import JudgeFile, LabelFile, Persona, Rubric, Variant, VariantSet


class _DuplicateKey(Exception):
    def __init__(self, key: str, line: int) -> None:
        super().__init__(key)
        self.key = key
        self.line = line


class _StrictLoader(yaml.SafeLoader):
    """SafeLoader that refuses a mapping with the same key twice (PyYAML keeps the last one silently)."""


def _mapping(loader: _StrictLoader, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
    seen: set[Any] = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            hash(key)
        except TypeError:
            raise yaml.constructor.ConstructorError(
                None, None, "a mapping key must be a plain value, not a list or mapping", key_node.start_mark
            ) from None
        if key in seen:
            raise _DuplicateKey(str(key), key_node.start_mark.line + 1)
        seen.add(key)
    return loader.construct_mapping(node, deep=deep)


_StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)


def _nfc(value: object) -> object:
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value)
    if isinstance(value, list):
        return [_nfc(v) for v in value]
    if isinstance(value, dict):
        return {_nfc(k): _nfc(v) for k, v in value.items()}
    return value


def read_yaml(path: Path) -> object:
    """Parse one YAML file, refusing duplicate keys, with every string NFC-normalised."""
    name = path.as_posix()
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(name, "(file)", f"cannot read: {exc}") from None
    try:
        data = yaml.load(raw, Loader=_StrictLoader)
    except _DuplicateKey as exc:
        raise InputError(name, exc.key, f"duplicate key (line {exc.line})") from None
    except yaml.YAMLError as exc:
        raise InputError(name, "(file)", f"not valid YAML: {exc}") from None
    return _nfc(data)


def _validate[M: BaseModel](model: type[M], data: object, path: Path) -> M:
    try:
        return model.model_validate(data)
    except ValidationError as exc:
        first = exc.errors()[0]
        key = ".".join(str(part) for part in first["loc"]) or "(root)"
        raise InputError(path.as_posix(), key, first["msg"]) from None


def load_persona(path: Path) -> Persona:
    persona = _validate(Persona, read_yaml(path), path)
    if persona.id != path.stem:
        raise InputError(path.as_posix(), "id", f"must equal the file name {path.stem!r}")
    persona._path = path.as_posix()
    return persona


def _yaml_files(directory: Path, what: str) -> list[Path]:
    files = sorted(directory.glob("*.yaml"))
    stray = sorted(p.name for p in directory.glob("*.yml"))
    if stray:
        raise InputError(directory.as_posix(), stray[0], "rename to .yaml; only *.yaml files are read")
    if not files:
        raise InputError(directory.as_posix(), "(directory)", f"no {what} files (*.yaml)")
    return files


def load_personas(directory: Path) -> list[Persona]:
    """Every persona in a directory, sorted by id (ids are file stems, so they are unique)."""
    return sorted((load_persona(p) for p in _yaml_files(directory, "persona")), key=lambda p: p.id)


def load_variant_set(path: Path) -> VariantSet:
    variant_set = _validate(VariantSet, read_yaml(path), path)
    variant_set._path = path.as_posix()
    for variant in variant_set.variants:
        variant._path = path.as_posix()
        variant._ref = f"{path.as_posix()}#variants.{variant.id}"
    return variant_set


def load_variants(directory: Path) -> list[Variant]:
    """Every variant in every set in a directory, sorted by id. Ids must be unique across sets."""
    found: dict[str, Variant] = {}
    for path in _yaml_files(directory, "variant set"):
        for i, variant in enumerate(load_variant_set(path).variants):
            if variant.id in found:
                raise InputError(
                    path.as_posix(),
                    f"variants.{i}.id",
                    f"duplicate variant id {variant.id!r} (also in {found[variant.id].path})",
                )
            found[variant.id] = variant
    return [found[k] for k in sorted(found)]


def load_rubric(path: Path) -> Rubric:
    rubric = _validate(Rubric, read_yaml(path), path)
    rubric._path = path.as_posix()
    return rubric


def _check_refs(
    path: Path, what: str, pairs: list[tuple[str, str]], personas: list[Persona], variants: list[Variant]
) -> None:
    persona_ids, variant_ids = {p.id for p in personas}, {v.id for v in variants}
    for i, (persona, variant) in enumerate(pairs):
        if persona not in persona_ids:
            raise InputError(path.as_posix(), f"{what}.{i}.persona", f"unknown persona {persona!r}")
        if variant not in variant_ids:
            raise InputError(path.as_posix(), f"{what}.{i}.variant", f"unknown variant {variant!r}")


def load_judge(path: Path, personas: list[Persona], variants: list[Variant]) -> JudgeFile:
    """Recorded judge replies. Each must name a loaded persona and variant."""
    judge = _validate(JudgeFile, read_yaml(path), path)
    _check_refs(path, "responses", [(r.persona, r.variant) for r in judge.responses], personas, variants)
    judge._path = path.as_posix()
    return judge


def load_labels(path: Path, personas: list[Persona], variants: list[Variant]) -> LabelFile:
    """Synthetic calibration labels. Each must name a loaded persona and variant."""
    labels = _validate(LabelFile, read_yaml(path), path)
    _check_refs(path, "labels", [(x.persona, x.variant) for x in labels.labels], personas, variants)
    labels._path = path.as_posix()
    return labels


PROMPT_FIELDS = frozenset({"persona", "channel", "text"})


def load_prompt(path: Path) -> Template:
    """The judge prompt: a ``string.Template`` using only ``$persona``, ``$channel`` and ``$text``."""
    name = path.as_posix()
    try:
        template = Template(unicodedata.normalize("NFC", path.read_text(encoding="utf-8")))
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(name, "(file)", f"cannot read: {exc}") from None
    if not template.is_valid():
        raise InputError(name, "(file)", "not a valid template (a lone '$'? write '$$')")
    unknown = sorted(set(template.get_identifiers()) - PROMPT_FIELDS)
    if unknown:
        raise InputError(name, "(file)", f"unknown placeholder(s) {unknown}; allowed {sorted(PROMPT_FIELDS)}")
    return template
