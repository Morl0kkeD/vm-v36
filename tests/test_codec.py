"""Tests for instruction bit layouts and specification byte sequences."""

from pathlib import Path
import json

import pytest

from vm36.assembler import assemble_document
from vm36.codec import decode_instruction, encode_instruction, encode_program


def _specification_instructions():
    """Load the four byte-level test instructions from the examples folder."""
    path = Path(__file__).parents[1] / "examples" / "specification_vectors.json"
    return assemble_document(json.loads(path.read_text(encoding="utf-8")))


def test_specification_byte_sequences_match_exactly():
    """All four encodings must match the byte sequences in variant 36."""
    expected = [
        bytes.fromhex("32 2A 01 00 00 02"),
        bytes.fromhex("DD C5 50 0C"),
        bytes.fromhex("D0 05 BE 0E"),
        bytes.fromhex("7B 86 06"),
    ]
    instructions = _specification_instructions()
    actual = [encode_instruction(item) for item in instructions]
    assert actual == expected


def test_instruction_round_trip():
    """Encoding and decoding preserve each named field."""
    for instruction in _specification_instructions():
        encoded = encode_instruction(instruction)
        assert decode_instruction(encoded) == instruction


def test_program_encoding_concatenates_instruction_bytes():
    """A program is the concatenation of its encoded instructions."""
    instructions = _specification_instructions()
    binary = encode_program(instructions)
    assert len(binary) == 17
    assert binary.startswith(bytes.fromhex("32 2A 01 00 00 02"))


def test_decoder_rejects_non_zero_reserved_bits():
    """Unused high bits in an instruction must be zero."""
    invalid = bytes.fromhex("32 2A 01 00 00 82")
    with pytest.raises(ValueError, match="reserved"):
        decode_instruction(invalid)
