"""Тесты вычисления констант."""

import unittest

from src.errors import TranslationError
from src.evaluator import evaluate
from src.syntax import parse


def values(text: str) -> list:
    """Значения верхнего уровня после вычисления."""
    return evaluate(parse(text)).values


class ConstantTest(unittest.TestCase):
    """Проверяет объявления и [имя]."""

    def test_constants_not_in_output(self) -> None:
        """Константы существуют только на этапе трансляции."""
        self.assertEqual(values("a is 0b1; { x => [a] }"), [{"x": 1}])
        self.assertEqual(values("a is 0b1;"), [])

    def test_every_kind_of_value(self) -> None:
        """Константа - число, строка или словарь."""
        text = ("n is 0b11; s is 'text'; d is { k => 'v' }; "
                "{ n => [n], s => [s], d => [d] }")
        self.assertEqual(values(text),
                         [{"n": 3, "s": "text", "d": {"k": "v"}}])

    def test_nested(self) -> None:
        """Константа внутри константы и словарь в словаре."""
        text = ("port is 0b1010; server is { port => [port] }; "
                "all is { server => [server], extra => { s => [server] } }; "
                "[all]")
        server = {"port": 10}
        self.assertEqual(values(text),
                         [{"server": server, "extra": {"s": server}}])

    def test_top_level_reference(self) -> None:
        """[имя] на верхнем уровне - значение константы."""
        self.assertEqual(values("a is 'x'; [a] [a]"), ["x", "x"])

    def test_errors(self) -> None:
        """Повтор, зарезервированное и необъявленное имя."""
        cases = {
            "a is 0b1; a is 0b0;": "line 1, column 11: constant 'a' is "
                                   "already declared",
            "is is 0b1;": "'is' is a reserved word",
            "{ a => [b] }": "line 1, column 9: constant 'b' is not declared",
            "x is [y]; y is 0b1;": "'y' is not declared",
        }
        for text, message in cases.items():
            with self.assertRaises(TranslationError) as caught:
                values(text)
            self.assertIn(message, str(caught.exception))
