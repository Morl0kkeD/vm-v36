"""End-to-end tests for unified memory and basic VM execution."""

import json
from pathlib import Path

from vm36.assembler import assemble_document
from vm36.codec import encode_program
from vm36.interpreter import ExecutionError, VirtualMachine


PROJECT_ROOT = Path(__file__).parents[1]


def _run_example(name, memory_size=16 * 1024):
    """Assemble and execute one JSON example program."""
    source = PROJECT_ROOT / "examples" / name
    document = json.loads(source.read_text(encoding="utf-8"))
    binary = encode_program(assemble_document(document))
    machine = VirtualMachine(binary, memory_size=memory_size)
    machine.run()
    return machine


def _read_vector(machine, start, count):
    """Read a sequence of signed 64-bit values from unified memory."""
    return [
        machine.memory.read_i64(start + index * 8)
        for index in range(count)
    ]


def test_copy_program_copies_array_to_destination():
    """Stage three program copies all source values into the target area."""
    machine = _run_example("copy_array.json")
    assert _read_vector(machine, 1024, 4) == [3, 6, 9, 12]
    assert _read_vector(machine, 2048, 4) == [3, 6, 9, 12]


def test_code_and_data_share_the_same_memory_array():
    """Program bytes and data values are both stored in UnifiedMemory."""
    machine = _run_example("copy_array.json")
    assert machine.memory.read_bytes(0, 1)
    assert machine.memory.read_i64(1024) == 3


def test_interpreter_rejects_truncated_instruction():
    """The interpreter must not fetch instruction bytes beyond the program."""
    machine = VirtualMachine(bytes.fromhex("32 2A 01"))
    try:
        machine.run()
    except ExecutionError as error:
        assert "truncated instruction" in str(error)
    else:
        raise AssertionError("truncated instruction was accepted")
