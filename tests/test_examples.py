"""Tests for the three stage-five demonstration programs."""

import json
from pathlib import Path

import pytest

from vm36.assembler import assemble_document
from vm36.codec import encode_program
from vm36.interpreter import VirtualMachine


PROJECT_ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize(
    ("filename", "start", "expected"),
    [
        ("negate_vector.json", 1024, [-3, -6, -9, -12, -15, -18]),
        ("negate_example_2.json", 2048, [0, -1, -7, -63]),
        ("negate_example_3.json", 3072, [-2, -10, -100, -1000, -65535]),
    ],
)
def test_negation_examples(filename, start, expected):
    """Each sample changes the sign of every element in its source vector."""
    source = PROJECT_ROOT / "examples" / filename
    document = json.loads(source.read_text(encoding="utf-8"))
    binary = encode_program(assemble_document(document))
    machine = VirtualMachine(binary)
    machine.run()
    actual = [
        machine.memory.read_i64(start + index * 8)
        for index in range(len(expected))
    ]
    assert actual == expected
