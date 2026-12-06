"""Tests for JSON parsing and assembler validation."""

import pytest

from vm36.assembler import AssemblyError, assemble_document


def test_assembler_accepts_all_operations():
    """The JSON language supports every operation in the specification."""
    document = {
        "instructions": [
            {"op": "load_const", "value": 10, "destination": 1},
            {"op": "load", "base": 1, "destination": 2, "offset": 8},
            {"op": "store", "source": 2, "offset": 8, "base": 1},
            {"op": "neg", "source_base": 1, "destination_base": 1},
        ]
    }
    assert len(assemble_document(document)) == 4


def test_assembler_rejects_missing_fields():
    """An instruction must provide every field from its layout."""
    document = {"instructions": [{"op": "load_const", "value": 10}]}
    with pytest.raises(AssemblyError, match="fields must be"):
        assemble_document(document)


def test_assembler_rejects_out_of_range_fields():
    """Field values must fit the number of bits from the specification."""
    document = {
        "instructions": [
            {"op": "load_const", "value": 1 << 30, "destination": 1}
        ]
    }
    with pytest.raises(AssemblyError, match="must be in"):
        assemble_document(document)


def test_assembler_rejects_boolean_as_integer():
    """JSON booleans are not accepted as numeric operands."""
    document = {
        "instructions": [{"op": "load_const", "value": True, "destination": 1}]
    }
    with pytest.raises(AssemblyError, match="must be an integer"):
        assemble_document(document)
