"""Command-line interface for assembling and running VM programs."""

import argparse
from pathlib import Path
import sys

from .assembler import assemble_file
from .codec import encode_instruction, encode_program
from .interpreter import VirtualMachine
from .spec import DEFAULT_MAX_STEPS, DEFAULT_MEMORY_SIZE


def _build_parser() -> argparse.ArgumentParser:
    """Create the command-line parser and its subcommands."""
    parser = argparse.ArgumentParser(
        prog="vm36", description="Assembler and interpreter for VM variant 36"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    assemble = commands.add_parser("assemble", help="assemble JSON source")
    assemble.add_argument("source", help="path to JSON assembly source")
    assemble.add_argument("-o", "--output", required=True, help="binary output")
    assemble.add_argument(
        "--test", action="store_true",
        help="print intermediate representation and machine-code bytes",
    )
    run = commands.add_parser("run", help="execute a binary program")
    run.add_argument("binary", help="path to assembled binary program")
    run.add_argument("--dump", required=True, help="CSV memory dump path")
    run.add_argument("--start", type=int, default=0, help="first dump address")
    run.add_argument("--end", type=int, default=128, help="last dump address")
    run.add_argument(
        "--memory-size", type=int, default=DEFAULT_MEMORY_SIZE,
        help="unified memory size in bytes",
    )
    run.add_argument(
        "--max-steps", type=int, default=DEFAULT_MAX_STEPS,
        help="maximum number of executed instructions",
    )
    return parser


def _assemble_command(args: argparse.Namespace) -> int:
    """Assemble a JSON file and save its binary representation."""
    instructions = assemble_file(args.source)
    binary = encode_program(instructions)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(binary)
    if args.test:
        for index, instruction in enumerate(instructions, start=1):
            print(f"IR {index}: {instruction.as_dict()}")
            encoded = encode_instruction(instruction)
            print("  bytes: " + " ".join(f"0x{byte:02X}" for byte in encoded))
    print(
        f"Assembled {len(instructions)} instruction(s), "
        f"{len(binary)} byte(s)."
    )
    print(f"Output: {output}")
    return 0


def _run_command(args: argparse.Namespace) -> int:
    """Execute a binary file and write the requested CSV dump."""
    program = Path(args.binary).read_bytes()
    machine = VirtualMachine(
        program, memory_size=args.memory_size, max_steps=args.max_steps
    )
    steps = machine.run()
    machine.memory.dump_csv(args.dump, args.start, args.end)
    print(f"Executed {steps} instruction(s).")
    print(f"Memory dump: {args.dump}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and convert expected failures into readable errors."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "assemble":
            return _assemble_command(args)
        return _run_command(args)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
