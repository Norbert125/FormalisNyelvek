"""Runs tests/good and tests/bad. Each .trt starts with '# expect: <result>'."""
import sys
from pathlib import Path

from interpreter import run
from parser import TurtleError, parse


def actual(text):
    try:
        return f"{len(run(parse(text)))} segments"
    except TurtleError as e:
        return f"{e.category} line {e.line}"


files = sorted(Path(__file__).parent.glob("tests/*/*.trt"))
failed = 0
print(f"{'test':34} {'expected':24} {'actual':24} result")
for f in files:
    text = f.read_text()
    expected = text.splitlines()[0].removeprefix("# expect:").strip()
    got = actual(text)
    failed += got != expected
    print(f"{f.parent.name + '/' + f.name:34} {expected:24} {got:24} {'PASS' if got == expected else 'FAIL'}")
print(f"\n{len(files) - failed}/{len(files)} passed")
sys.exit(failed > 0)
