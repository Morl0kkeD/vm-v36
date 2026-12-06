"""Execution engine for the variant 36 educational virtual machine."""

from .codec import decode_instruction, instruction_size
from .memory import UnifiedMemory
from .spec import (
    DEFAULT_MAX_STEPS, DEFAULT_MEMORY_SIZE, MIN_POSITIVE_VALUE, OPCODE_MASK,
    OPCODE_TO_OPERATION, OPERATION_SPECS, REGISTER_COUNT,
)


class ExecutionError(RuntimeError):
    """Report an invalid instruction or execution failure."""


class VirtualMachine:
    """Execute a binary program with registers and unified code/data memory."""

    def __init__(
        self,
        program: bytes,
        memory_size: int = DEFAULT_MEMORY_SIZE,
        max_steps: int = DEFAULT_MAX_STEPS,
    ) -> None:
        if not program:
            raise ExecutionError("program must not be empty")
        if type(memory_size) is not int or memory_size < MIN_POSITIVE_VALUE:
            raise ExecutionError("memory_size must be a positive integer")
        if type(max_steps) is not int or max_steps < MIN_POSITIVE_VALUE:
            raise ExecutionError("max_steps must be a positive integer")
        self.memory = UnifiedMemory(max(memory_size, len(program)))
        self.memory.load_program(program)
        self.program_size = len(program)
        self.registers = [0] * REGISTER_COUNT
        self.max_steps = max_steps
        self.steps = 0
        self.program_counter = 0

    def _execute(self, instruction) -> None:
        """Apply one decoded instruction to registers and unified memory."""
        fields = instruction.fields
        if instruction.operation == "load_const":
            self.registers[fields["destination"]] = fields["value"]
            return
        if instruction.operation == "load":
            address = self.registers[fields["base"]] + fields["offset"]
            value = self.memory.read_i64(address)
            self.registers[fields["destination"]] = value
            return
        if instruction.operation == "store":
            address = self.registers[fields["base"]] + fields["offset"]
            self.memory.write_i64(address, self.registers[fields["source"]])
            return
        if instruction.operation == "neg":
            from .alu import execute_unary_negation

            execute_unary_negation(self.registers, self.memory, fields)
            return
        raise ExecutionError(f"unsupported operation: {instruction.operation}")

    def run(self) -> int:
        """Execute sequentially until the end of the loaded program."""
        pc = 0
        steps = 0
        while pc < self.program_size:
            if steps >= self.max_steps:
                raise ExecutionError("maximum instruction count exceeded")
            opcode = self.memory.read_bytes(pc, 1)[0] & OPCODE_MASK
            operation = OPCODE_TO_OPERATION.get(opcode)
            if operation is None:
                raise ExecutionError(f"unknown opcode {opcode} at byte {pc}")
            size = instruction_size(opcode)
            if pc + size > self.program_size:
                raise ExecutionError(f"truncated instruction at byte {pc}")
            encoded = self.memory.read_bytes(pc, size)
            try:
                instruction = decode_instruction(encoded)
            except ValueError as error:
                message = f"invalid instruction at byte {pc}: {error}"
                raise ExecutionError(message) from error
            self._execute(instruction)
            pc += OPERATION_SPECS[operation].size
            steps += 1
        self.steps = steps
        self.program_counter = pc
        return steps
