"""Arithmetic and logic operations for the variant 36 VM."""

from typing import Mapping

from .memory import UnifiedMemory


def execute_unary_negation(
    registers: list[int], memory: UnifiedMemory, fields: Mapping[str, int]
) -> None:
    """Negate a signed memory value and write it to the destination address."""
    source_address = registers[fields["source_base"]]
    destination_address = registers[fields["destination_base"]]
    source_value = memory.read_i64(source_address)
    memory.write_i64(destination_address, -source_value)
