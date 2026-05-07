from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class TokenKind(str, Enum):
    INT = "INT"
    STR = "STR"
    NAME = "NAME"
    OP = "OP"
    LPAREN = "("
    RPAREN = ")"
    COMMA = ","
    EOF = "EOF"


@dataclass(frozen=True)
class Token:
    kind: TokenKind
    text: str
    pos: int


OPS = {"==", "!=", ">=", "<=", ">", "<", "+", "-", "*", "/", "and", "or", "not"}


def tokenize(src: str) -> list[Token]:
    out: list[Token] = []
    i = 0

    def _peek(n: int = 0) -> str:
        j = i + n
        return src[j] if 0 <= j < len(src) else ""

    while i < len(src):
        c = src[i]
        if c.isspace():
            i += 1
            continue

        if c.isdigit():
            j = i + 1
            while j < len(src) and src[j].isdigit():
                j += 1
            out.append(Token(TokenKind.INT, src[i:j], i))
            i = j
            continue

        if c == '"' or c == "'":
            q = c
            j = i + 1
            buf = []
            while j < len(src):
                ch = src[j]
                if ch == "\\" and j + 1 < len(src):
                    buf.append(src[j + 1])
                    j += 2
                    continue
                if ch == q:
                    break
                buf.append(ch)
                j += 1
            if j >= len(src) or src[j] != q:
                raise ValueError(f"unterminated string at {i}")
            out.append(Token(TokenKind.STR, "".join(buf), i))
            i = j + 1
            continue

        if c.isalpha() or c == "_":
            j = i + 1
            while j < len(src) and (src[j].isalnum() or src[j] == "_"):
                j += 1
            text = src[i:j]
            if text in {"and", "or", "not"}:
                out.append(Token(TokenKind.OP, text, i))
            else:
                out.append(Token(TokenKind.NAME, text, i))
            i = j
            continue

        if c == "(":
            out.append(Token(TokenKind.LPAREN, "(", i))
            i += 1
            continue
        if c == ")":
            out.append(Token(TokenKind.RPAREN, ")", i))
            i += 1
            continue
        if c == ",":
            out.append(Token(TokenKind.COMMA, ",", i))
            i += 1
            continue

        two = c + _peek(1)
        if two in {"==", "!=", ">=", "<="}:
            out.append(Token(TokenKind.OP, two, i))
            i += 2
            continue
        if c in {"+", "-", "*", "/", ">", "<"}:
            out.append(Token(TokenKind.OP, c, i))
            i += 1
            continue

        raise ValueError(f"unexpected character {c!r} at {i}")

    out.append(Token(TokenKind.EOF, "", len(src)))
    return out

