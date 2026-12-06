"""Unified byte-addressed memory shared by code and data."""

import csv
from pathlib import Path

from .spec import MIN_ADDRESS, MIN_LENGTH, MIN_POSITIVE_VALUE, WORD_BYTES


class MemoryAccessError(ValueError):
    """Report an invalid memory access."""


class UnifiedMemory:
    """Store program bytes and signed 64-bit data in one memory array."""

    def __init__(self, size: int) -> None:
        if type(size) is not int or size < MIN_POSITIVE_VALUE:
            raise MemoryAccessError("memory size must be a positive integer")
        self._data = bytearray(size)

    @property
    def size(self) -> int:
        """Return memory size in bytes."""
        return len(self._data)

    def _check_range(self, address: int, length: int) -> None:
        """Validate a byte range before reading or writing it."""
        if type(address) is not int or type(length) is not int:
            raise MemoryAccessError(
                "memory address and length must be integers"
            )
        invalid_start = address < MIN_ADDRESS or length < MIN_LENGTH
        invalid_end = address + length > self.size
        if invalid_start or invalid_end:
            raise MemoryAccessError(
                f"memory range {address}:{address + length} is outside "
                f"0:{self.size}"
            )

    def read_bytes(self, address: int, length: int) -> bytes:
        """Read a range of bytes from unified memory."""
        self._check_range(address, length)
        return bytes(self._data[address:address + length])

    def write_bytes(self, address: int, data: bytes) -> None:
        """Write bytes into unified memory."""
        self._check_range(address, len(data))
        self._data[address:address + len(data)] = data

    def load_program(self, program: bytes) -> None:
        """Load machine code at byte address zero."""
        self.write_bytes(0, program)

    def read_i64(self, address: int) -> int:
        """Read one signed 64-bit little-endian value."""
        raw = self.read_bytes(address, WORD_BYTES)
        return int.from_bytes(raw, byteorder="little", signed=True)

    def write_i64(self, address: int, value: int) -> None:
        """Write one signed 64-bit little-endian value."""
        if type(value) is not int:
            raise MemoryAccessError("memory values must be integers")
        try:
            raw = value.to_bytes(WORD_BYTES, byteorder="little", signed=True)
        except OverflowError as error:
            raise MemoryAccessError(
                "value does not fit in signed 64 bits"
            ) from error
        self.write_bytes(address, raw)

    def dump_csv(self, destination: str | Path, start: int, end: int) -> None:
        """Write signed 64-bit memory values in the requested address range."""
        if start < MIN_ADDRESS or end < start:
            raise MemoryAccessError("dump range must satisfy 0 <= start <= end")
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("address", "value"))
            for address in range(start, end + 1, WORD_BYTES):
                writer.writerow((address, self.read_i64(address)))
