from dataclasses import dataclass


@dataclass
class Program:
    stmts: list


@dataclass
class Block:
    stmts: list


@dataclass
class Let:
    name: str
    expr: object


@dataclass
class Move:
    direction: str  # forward / back
    expr: object


@dataclass
class Turn:
    direction: str  # left / right
    expr: object


@dataclass
class Pen:
    state: str  # up / down


@dataclass
class Color:
    name: str
    line: int


@dataclass
class Repeat:
    count: object
    block: Block
    line: int


@dataclass
class If:
    cond: object
    then_block: Block
    else_block: Block | None


@dataclass
class Cond:
    left: object
    op: str
    right: object


@dataclass
class BinOp:
    op: str
    left: object
    right: object
    line: int


@dataclass
class Num:
    value: float


@dataclass
class Var:
    name: str
    line: int
