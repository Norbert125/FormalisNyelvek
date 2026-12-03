import math
import operator

from ast_nodes import *
from parser import TurtleError

COLORS = {"black", "red", "green", "blue", "yellow", "orange", "purple"}
OPS = {
    "+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv,
    "==": operator.eq, "!=": operator.ne, "<": operator.lt, ">": operator.gt,
    "<=": operator.le, ">=": operator.ge,
}


class Interpreter:
    """Walks the AST and records line segments. No pygame here, so tests run headless."""

    def __init__(self):
        self.x, self.y = 0.0, 0.0
        self.angle = 90.0  # degrees, 90 = facing up
        self.pen_down = True
        self.color = "black"
        self.variables = {}
        self.segments = []  # ((x1, y1), (x2, y2), color)

    def execute(self, node):
        match node:
            case Program(stmts) | Block(stmts):
                for stmt in stmts:
                    self.execute(stmt)
            case Let(name, expr):
                self.variables[name] = self.evaluate(expr)
            case Move(direction, expr):
                dist = self.evaluate(expr) * (1 if direction == "forward" else -1)
                rad = math.radians(self.angle)
                nx, ny = self.x + dist * math.cos(rad), self.y + dist * math.sin(rad)
                if self.pen_down:
                    self.segments.append(((self.x, self.y), (nx, ny), self.color))
                self.x, self.y = nx, ny
            case Turn(direction, expr):
                self.angle += self.evaluate(expr) * (1 if direction == "left" else -1)
            case Pen(state):
                self.pen_down = state == "down"
            case Color(name, line):
                if name not in COLORS:
                    raise TurtleError("SemanticError", f"unknown color '{name}', use one of: {', '.join(sorted(COLORS))}", line)
                self.color = name
            case Repeat(count, block, line):
                n = self.evaluate(count)
                if n < 0 or n != int(n):
                    raise TurtleError("SemanticError", f"repeat count must be a whole number >= 0, got {n:g}", line)
                for _ in range(int(n)):
                    self.execute(block)
            case If(cond, then_block, else_block):
                if self.evaluate(cond):
                    self.execute(then_block)
                elif else_block is not None:
                    self.execute(else_block)

    def evaluate(self, node):
        match node:
            case Num(value):
                return value
            case Var(name, line):
                if name not in self.variables:
                    raise TurtleError("SemanticError", f"undefined variable '{name}'", line)
                return self.variables[name]
            case BinOp(op, left, right, line):
                a, b = self.evaluate(left), self.evaluate(right)
                if op == "/" and b == 0:
                    raise TurtleError("SemanticError", "division by zero", line)
                return OPS[op](a, b)
            case Cond(left, op, right):
                return OPS[op](self.evaluate(left), self.evaluate(right))


def run(program):
    """Run a parsed Program, return the list of drawn segments."""
    turtle = Interpreter()
    turtle.execute(program)
    return turtle.segments
