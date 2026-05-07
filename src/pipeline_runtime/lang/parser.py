from __future__ import annotations

from dataclasses import dataclass

from .ast import Binary, Call, Expr, Lit, Name, Unary
from .tokenize import Token, TokenKind, tokenize


class ParseError(ValueError):
    pass


@dataclass
class _P:
    tokens: list[Token]
    i: int = 0

    def cur(self) -> Token:
        return self.tokens[self.i]

    def eat(self, kind: TokenKind | None = None, text: str | None = None) -> Token:
        t = self.cur()
        if kind is not None and t.kind != kind:
            raise ParseError(f"expected {kind} at {t.pos}")
        if text is not None and t.text != text:
            raise ParseError(f"expected {text!r} at {t.pos}")
        self.i += 1
        return t


def parse_expr(src: str) -> Expr:
    p = _P(tokenize(src))
    e = _parse_or(p)
    if p.cur().kind != TokenKind.EOF:
        raise ParseError(f"unexpected token at {p.cur().pos}")
    return e


def _parse_or(p: _P) -> Expr:
    e = _parse_and(p)
    while p.cur().kind == TokenKind.OP and p.cur().text == "or":
        op = p.eat(TokenKind.OP).text
        rhs = _parse_and(p)
        e = Binary(op, e, rhs)
    return e


def _parse_and(p: _P) -> Expr:
    e = _parse_cmp(p)
    while p.cur().kind == TokenKind.OP and p.cur().text == "and":
        op = p.eat(TokenKind.OP).text
        rhs = _parse_cmp(p)
        e = Binary(op, e, rhs)
    return e


def _parse_cmp(p: _P) -> Expr:
    e = _parse_add(p)
    while p.cur().kind == TokenKind.OP and p.cur().text in {"==", "!=", ">", "<", ">=", "<="}:
        op = p.eat(TokenKind.OP).text
        rhs = _parse_add(p)
        e = Binary(op, e, rhs)
    return e


def _parse_add(p: _P) -> Expr:
    e = _parse_mul(p)
    while p.cur().kind == TokenKind.OP and p.cur().text in {"+", "-"}:
        op = p.eat(TokenKind.OP).text
        rhs = _parse_mul(p)
        e = Binary(op, e, rhs)
    return e


def _parse_mul(p: _P) -> Expr:
    e = _parse_unary(p)
    while p.cur().kind == TokenKind.OP and p.cur().text in {"*", "/"}:
        op = p.eat(TokenKind.OP).text
        rhs = _parse_unary(p)
        e = Binary(op, e, rhs)
    return e


def _parse_unary(p: _P) -> Expr:
    if p.cur().kind == TokenKind.OP and p.cur().text in {"-", "not"}:
        op = p.eat(TokenKind.OP).text
        return Unary(op, _parse_unary(p))
    return _parse_atom(p)


def _parse_atom(p: _P) -> Expr:
    t = p.cur()
    if t.kind == TokenKind.INT:
        p.eat(TokenKind.INT)
        return Lit(int(t.text))
    if t.kind == TokenKind.STR:
        p.eat(TokenKind.STR)
        return Lit(t.text)
    if t.kind == TokenKind.NAME:
        name = p.eat(TokenKind.NAME).text
        if p.cur().kind == TokenKind.LPAREN:
            p.eat(TokenKind.LPAREN)
            args: list[Expr] = []
            if p.cur().kind != TokenKind.RPAREN:
                args.append(_parse_or(p))
                while p.cur().kind == TokenKind.COMMA:
                    p.eat(TokenKind.COMMA)
                    args.append(_parse_or(p))
            p.eat(TokenKind.RPAREN)
            return Call(name, tuple(args))
        return Name(name)
    if t.kind == TokenKind.LPAREN:
        p.eat(TokenKind.LPAREN)
        e = _parse_or(p)
        p.eat(TokenKind.RPAREN)
        return e
    raise ParseError(f"unexpected token at {t.pos}")

