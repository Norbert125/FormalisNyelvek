from pathlib import Path

from lark import Lark, Transformer, UnexpectedCharacters, UnexpectedInput, v_args

from ast_nodes import *


class TurtleError(Exception):
    """Any error in a .trt program. category: LexicalError, SyntaxError or SemanticError."""

    def __init__(self, category, message, line, column=None):
        super().__init__(message)
        self.category, self.message, self.line, self.column = category, message, line, column

    def __str__(self):
        where = f"line {self.line}" + (f", column {self.column}" if self.column else "")
        return f"{self.category} at {where}: {self.message}"


_lark = Lark(
    Path(__file__).with_name("grammar.lark").read_text(),
    parser="lalr",
    lexer="basic",  # basic lexer makes keywords reserved: 'forward' is never a NAME
    propagate_positions=True,  # fills meta.line, used for semantic errors
)


@v_args(inline=True, meta=True)
class ToAst(Transformer):
    def start(self, meta, *stmts): return Program(list(stmts))
    def block(self, meta, *stmts): return Block(list(stmts))
    def let_stmt(self, meta, name, expr): return Let(str(name), expr)
    def move_stmt(self, meta, direction, expr): return Move(str(direction), expr)
    def turn_stmt(self, meta, direction, expr): return Turn(str(direction), expr)
    def pen_stmt(self, meta, _pen, state): return Pen(str(state))
    def color_stmt(self, meta, name): return Color(str(name), meta.line)
    def repeat_stmt(self, meta, count, block): return Repeat(count, block, meta.line)
    def if_stmt(self, meta, cond, then, other=None): return If(cond, then, other)
    def cond(self, meta, left, op, right): return Cond(left, str(op), right)
    def add(self, meta, a, b): return BinOp("+", a, b, meta.line)
    def sub(self, meta, a, b): return BinOp("-", a, b, meta.line)
    def mul(self, meta, a, b): return BinOp("*", a, b, meta.line)
    def div(self, meta, a, b): return BinOp("/", a, b, meta.line)
    def number(self, meta, tok): return Num(float(tok))
    def var(self, meta, tok): return Var(str(tok), meta.line)


def parse(text):
    """Source text -> Program AST. Raises TurtleError on lexical/syntax errors."""
    try:
        return ToAst().transform(_lark.parse(text))
    except UnexpectedCharacters as e:
        raise TurtleError("LexicalError", f"unknown character {e.char!r}", e.line, e.column) from None
    except UnexpectedInput as e:  # UnexpectedToken / UnexpectedEOF
        token = getattr(e, "token", None)
        got = repr(token.value) if token and token.type != "$END" else "end of file"
        expected = ", ".join(sorted(e.expected))
        raise TurtleError("SyntaxError", f"unexpected {got}, expected one of: {expected}", e.line, e.column) from None
