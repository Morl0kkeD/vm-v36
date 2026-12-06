"""Tests for the unary arithmetic instruction."""

from vm36.assembler import assemble_document
from vm36.codec import encode_program
from vm36.interpreter import VirtualMachine


def test_unary_minus_reads_and_writes_through_register_addresses():
    """The unary minus writes the negated value to the destination address."""
    document = {
        "instructions": [
            {"op": "load_const", "value": 1024, "destination": 0},
            {"op": "load_const", "value": 2048, "destination": 1},
            {"op": "load_const", "value": 75, "destination": 2},
            {"op": "store", "source": 2, "offset": 0, "base": 0},
            {"op": "neg", "source_base": 0, "destination_base": 1},
        ]
    }
    binary = encode_program(assemble_document(document))
    machine = VirtualMachine(binary)
    machine.run()
    assert machine.memory.read_i64(1024) == 75
    assert machine.memory.read_i64(2048) == -75
