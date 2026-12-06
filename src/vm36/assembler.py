"""JSON source parser for the variant 36 assembler."""

import json
from pathlib import Path
from typing import Any

from .models import Instruction
from .spec import MIN_UNSIGNED_VALUE, OPERATION_SPECS


class AssemblyError(ValueError):
    """Report an invalid assembly source document."""


def _parse_instruction(raw: Any, index: int) -> Instruction:
    """Validate and convert one JSON instruction object."""
    if not isinstance(raw, dict):
        raise AssemblyError(f"instruction {index} must be a JSON object")
    operation = raw.get("op")
    if not isinstance(operation, str) or operation not in OPERATION_SPECS:
        raise AssemblyError(f"instruction {index} has an unknown operation")
    spec = OPERATION_SPECS[operation]
    expected = {name for name, _ in spec.fields}
    actual = set(raw) - {"op"}
    if actual != expected:
        raise AssemblyError(
            f"instruction {index} ({operation}) fields must be "
            f"{sorted(expected)}; got {sorted(actual)}"
        )
    fields = {}
    for name, width in spec.fields:
        value = raw[name]
        if type(value) is not int:
            raise AssemblyError(
                f"instruction {index}: {name} must be an integer"
            )
        if value < MIN_UNSIGNED_VALUE or value >= (1 << width):
            raise AssemblyError(
                f"instruction {index}: {name} must be in "
                f"0..{(1 << width) - 1}"
            )
        fields[name] = value
    return Instruction(operation, fields)


def assemble_document(document: Any) -> list[Instruction]:
    """Parse a JSON document into a validated intermediate representation."""
    if not isinstance(document, dict) or set(document) != {"instructions"}:
        raise AssemblyError("root JSON object must contain only 'instructions'")
    raw_instructions = document["instructions"]
    if not isinstance(raw_instructions, list):
        raise AssemblyError("'instructions' must be a JSON array")
    return [
        _parse_instruction(item, index)
        for index, item in enumerate(raw_instructions, start=1)
    ]


def assemble_file(source: str | Path) -> list[Instruction]:
    """Read and assemble a UTF-8 JSON source file."""
    path = Path(source)
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise AssemblyError(f"invalid JSON in {path}: {error}") from error
    except OSError as error:
        raise AssemblyError(f"cannot read {path}: {error}") from error
    return assemble_document(document)
