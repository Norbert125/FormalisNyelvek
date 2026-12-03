import argparse
import sys
from dataclasses import fields, is_dataclass

from interpreter import run
from parser import TurtleError, parse
from renderer import draw


def show(node, depth=0):
    """Print the AST as an indented tree (--ast)."""
    values = [getattr(node, f.name) for f in fields(node) if f.name != "line"]
    plain = [repr(v) for v in values if not is_dataclass(v) and not isinstance(v, list) and v is not None]
    print("  " * depth + f"{type(node).__name__}({', '.join(plain)})")
    for v in values:
        for child in v if isinstance(v, list) else [v]:
            if is_dataclass(child):
                show(child, depth + 1)


def main():
    ap = argparse.ArgumentParser(description="Run a turtle (.trt) program.")
    ap.add_argument("file")
    ap.add_argument("--ast", action="store_true", help="print the AST before drawing")
    args = ap.parse_args()
    try:
        with open(args.file) as f:
            program = parse(f.read())
        if args.ast:
            show(program)
        segments = run(program)
    except TurtleError as e:
        sys.exit(str(e))
    draw(segments)


if __name__ == "__main__":
    main()
