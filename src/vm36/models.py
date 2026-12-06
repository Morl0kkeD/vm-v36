"""Small immutable models shared by the assembler and interpreter."""

from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class Instruction:
    """Represent one instruction using its mnemonic and named fields."""

    operation: str
    fields: Mapping[str, int]

    def as_dict(self) -> dict[str, int | str]:
        """Return a JSON-friendly representation of the instruction."""
        return {"op": self.operation, **dict(self.fields)}
