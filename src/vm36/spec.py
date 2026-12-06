"""Instruction-set constants and field layouts for variant 36."""

from dataclasses import dataclass
from typing import Final

MIN_UNSIGNED_VALUE: Final = 0
MIN_POSITIVE_VALUE: Final = 1
MIN_ADDRESS: Final = 0
MIN_LENGTH: Final = 0
OPCODE_BITS: Final = 7
OPCODE_MASK: Final = (1 << OPCODE_BITS) - 1
REGISTER_BITS: Final = 6
REGISTER_COUNT: Final = 1 << REGISTER_BITS
WORD_BYTES: Final = 8
DEFAULT_MEMORY_SIZE: Final = 16 * 1024
DEFAULT_MAX_STEPS: Final = 100_000


@dataclass(frozen=True)
class OperationSpec:
    """Describe one encoded VM operation."""

    opcode: int
    fields: tuple[tuple[str, int], ...]
    size: int
    description: str

    @property
    def bit_width(self) -> int:
        """Return the number of meaningful bits in the instruction."""
        return OPCODE_BITS + sum(width for _, width in self.fields)


OPERATION_SPECS: Final = {
    "load_const": OperationSpec(
        50, (("value", 30), ("destination", REGISTER_BITS)), 6,
        "Load a constant into a register",
    ),
    "load": OperationSpec(
        93,
        (
            ("base", REGISTER_BITS),
            ("destination", REGISTER_BITS),
            ("offset", 9),
        ),
        4,
        "Read a signed 64-bit value from memory",
    ),
    "store": OperationSpec(
        80,
        (("source", REGISTER_BITS), ("offset", 9), ("base", REGISTER_BITS)),
        4,
        "Write a register value to memory",
    ),
    "neg": OperationSpec(
        123,
        (("source_base", REGISTER_BITS), ("destination_base", REGISTER_BITS)),
        3,
        "Write the unary negation of a memory value",
    ),
}

OPCODE_TO_OPERATION: Final = {
    spec.opcode: name for name, spec in OPERATION_SPECS.items()
}
MAX_INSTRUCTION_SIZE: Final = max(
    spec.size for spec in OPERATION_SPECS.values()
)
