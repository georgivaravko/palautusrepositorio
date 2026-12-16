"""Parse the small player query language into existing matcher objects."""

import re

from querybuilder import QueryBuilder


_TOKEN_PATTERN = re.compile(r"\s*(>=|<|=|\(|\)|[A-Za-z_][A-Za-z_0-9]*|\d+)")


class _Parser:
    def __init__(self, query):
        self._tokens = self._tokenize(query)
        self._position = 0

    @staticmethod
    def _tokenize(query):
        query = query.strip()
        tokens = []
        position = 0
        while position < len(query):
            match = _TOKEN_PATTERN.match(query, position)
            if not match:
                raise ValueError(f"Invalid query near: {query[position:]!r}")
            tokens.append(match.group(1))
            position = match.end()
        if not tokens:
            raise ValueError("Query cannot be empty")
        return tokens

    def _peek(self):
        if self._position >= len(self._tokens):
            return None
        return self._tokens[self._position]

    def _take(self, expected=None):
        token = self._peek()
        if token is None or (expected is not None and token != expected):
            wanted = f" {expected!r}" if expected is not None else ""
            raise ValueError(f"Expected{wanted}, got {token!r}")
        self._position += 1
        return token

    def parse(self):
        builder = self._parse_or()
        if self._peek() is not None:
            raise ValueError(f"Unexpected token {self._peek()!r}")
        return builder.build()

    def _parse_or(self):
        alternatives = [self._parse_and()]
        while self._peek() == "or":
            self._take("or")
            alternatives.append(self._parse_and())
        if len(alternatives) == 1:
            return alternatives[0]
        # QueryBuilder.one_of combines its alternatives with OR.
        return QueryBuilder().one_of(*alternatives)

    def _parse_and(self):
        builder = self._parse_condition()
        while self._peek() == "and":
            self._take("and")
            condition = self._parse_condition()
            builder = builder.and_query(condition)
        return builder

    def _parse_condition(self):
        attribute = self._take()
        operator = self._take()
        value = self._take()

        if attribute == "team" and operator == "=":
            return QueryBuilder().plays_in(value)
        if attribute != "team" and operator == ">=":
            if not value.isdigit():
                raise ValueError(f"Expected a number, got {value!r}")
            return QueryBuilder().has_at_least(int(value), attribute)
        if attribute != "team" and operator == "<":
            if not value.isdigit():
                raise ValueError(f"Expected a number, got {value!r}")
            return QueryBuilder().has_fewer_than(int(value), attribute)
        raise ValueError(f"Unsupported condition: {attribute} {operator} {value}")


def parse(query):
    """Return a matcher for a query string, with ``and`` binding before ``or``."""
    return _Parser(query).parse()
