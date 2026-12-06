"""Bit-level encoder and decoder for variant 36 instructions."""

from .models import Instruction
from .spec import (
    MIN_UNSIGNED_VALUE, OPCODE_BITS, OPCODE_MASK, OPCODE_TO_OPERATION,
    OPERATION_SPECS,
)


def _pack_fields(values: tuple[int, ...], widths: tuple[int, ...]) -> bytes:
    """Pack unsigned fields into a little-endian byte sequence."""
    packed = 0
    shift = 0
    for value, width in zip(values, widths):
        if type(value) is not int:
            raise ValueError(f"field value {value!r} must be an integer")
        if value < MIN_UNSIGNED_VALUE or value >= (1 << width):
            raise ValueError(
                f"field value {value!r} does not fit in {width} bits"
            )
        packed |= value << shift
        shift += width
    byte_count = (shift + 7) // 8
    return packed.to_bytes(byte_count, byteorder="little")


def _unpack_fields(data: bytes, widths: tuple[int, ...]) -> tuple[int, ...]:
    """Unpack unsigned fields and reject non-zero reserved high bits."""
    bit_width = sum(widths)
    byte_count = (bit_width + 7) // 8
    if len(data) != byte_count:
        raise ValueError(
            f"instruction has {len(data)} bytes; expected {byte_count}"
        )
    packed = int.from_bytes(data, byteorder="little")
    if packed >> bit_width:
        raise ValueError("reserved high bits must be zero")
    values = []
    shift = 0
    for width in widths:
        values.append((packed >> shift) & ((1 << width) - 1))
        shift += width
    return tuple(values)


def encode_instruction(instruction: Instruction) -> bytes:
    """Encode one validated instruction into its machine representation."""
    spec = OPERATION_SPECS.get(instruction.operation)
    if spec is None:
        raise ValueError(f"unknown operation: {instruction.operation}")
    expected = {name for name, _ in spec.fields}
    actual = set(instruction.fields)
    if actual != expected:
        raise ValueError(
            f"{instruction.operation} fields must be {sorted(expected)}"
        )
    values = [spec.opcode]
    widths = [OPCODE_BITS]
    for name, width in spec.fields:
        values.append(instruction.fields[name])
        widths.append(width)
    encoded = _pack_fields(tuple(values), tuple(widths))
    if len(encoded) != spec.size:
        raise ValueError("instruction layout does not match its specified size")
    return encoded


def decode_instruction(data: bytes) -> Instruction:
    """Decode exactly one instruction from its encoded bytes."""
    if not data:
        raise ValueError("cannot decode an empty instruction")
    opcode = data[0] & OPCODE_MASK
    operation = OPCODE_TO_OPERATION.get(opcode)
    if operation is None:
        raise ValueError(f"unknown opcode: {opcode}")
    spec = OPERATION_SPECS[operation]
    if len(data) != spec.size:
        raise ValueError(
            f"{operation} instruction requires {spec.size} bytes"
        )
    widths = (OPCODE_BITS,) + tuple(width for _, width in spec.fields)
    values = _unpack_fields(data, widths)
    fields = {
        name: value
        for (name, _), value in zip(spec.fields, values[1:])
    }
    return Instruction(operation, fields)


def encode_program(instructions: list[Instruction]) -> bytes:
    """Encode a sequence of instructions into one binary program."""
    return b"".join(encode_instruction(item) for item in instructions)


def instruction_size(opcode: int) -> int:
    """Return the encoded size for an opcode."""
    operation = OPCODE_TO_OPERATION.get(opcode)
    if operation is None:
        raise ValueError(f"unknown opcode: {opcode}")
    return OPERATION_SPECS[operation].size
