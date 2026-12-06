"""Tests for memory bounds and CSV output."""

import csv

import pytest

from vm36.memory import MemoryAccessError, UnifiedMemory


def test_memory_reads_and_writes_signed_values():
    """Memory stores negative values as signed little-endian 64-bit words."""
    memory = UnifiedMemory(64)
    memory.write_i64(16, -123456)
    assert memory.read_i64(16) == -123456


def test_memory_rejects_out_of_bounds_access():
    """An access outside the allocated unified memory is rejected."""
    memory = UnifiedMemory(16)
    with pytest.raises(MemoryAccessError):
        memory.read_i64(12)


def test_memory_dump_is_csv(tmp_path):
    """The dump contains address and value columns in CSV format."""
    memory = UnifiedMemory(64)
    memory.write_i64(8, -5)
    destination = tmp_path / "dump.csv"
    memory.dump_csv(destination, 8, 16)
    with destination.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream))
    assert rows == [["address", "value"], ["8", "-5"], ["16", "0"]]
