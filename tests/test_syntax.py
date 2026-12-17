"""Тесты синтаксического разбора."""

import unittest

from src.errors import TranslationError
from src.syntax import parse


class ValueTest(unittest.TestCase):
    """Проверяет числа, строки и комментарии."""

    def test_binary_numbers(self) -> None:
        """Числа двоичные, буква b большая или маленькая."""
        self.assertEqual(parse("0b0 0b1010 0B11 0b0001"), [0, 10, 3, 1])

    def test_strings(self) -> None:
        """Строка без кавычек; знаки языка внутри строки - просто текст."""
        self.assertEqual(parse("'web server'"), ["web server"])
        self.assertEqual(parse("''"), [""])
        self.assertEqual(parse("'a :: b (* c *)'"), ["a :: b (* c *)"])
        self.assertEqual(parse("'Привет'"), ["Привет"])

    def test_comments(self) -> None:
        """Однострочные и многострочные комментарии пропускаются."""
        text = ":: head\n0b1 :: tail\n(* many\nlines *) 0b10 (**)\n:: end"
        self.assertEqual(parse(text), [1, 2])
        self.assertEqual(parse(""), [])


class SyntaxErrorTest(unittest.TestCase):
    """Проверяет сообщения о синтаксических ошибках."""

    def assert_error(self, text: str, message: str) -> None:
        """Проверяет, что текст отклонён с данным сообщением."""
        with self.assertRaises(TranslationError) as caught:
            parse(text)
        self.assertIn(message, str(caught.exception))

    def test_numbers_and_names(self) -> None:
        """Десятичные и неверные двоичные числа."""
        self.assert_error("17", "decimal number '17' is not")
        self.assert_error("0b102", "invalid binary number '0b102'")
        self.assert_error("0b", "invalid binary number '0b'")

    def test_unclosed(self) -> None:
        """Незакрытые строка и комментарий."""
        self.assert_error("'abc", "string is not closed")
        self.assert_error("'a\nb'", "string is not closed")
        self.assert_error("(* text", "comment is not closed")

    def test_structure(self) -> None:
        """Недопустимые знаки и слова."""
        self.assert_error("x", "unexpected character 'x'")
        self.assert_error("{ }", "unexpected character '{'")
        self.assert_error("0b1 + 0b1", "unexpected character '+'")

    def test_context(self) -> None:
        """Сообщение показывает строку и стрелку под местом ошибки."""
        with self.assertRaises(TranslationError) as caught:
            parse("0b1\n'a' 0b2")
        message = str(caught.exception)
        self.assertIn("line 2, column 5", message)
        self.assertIn("'a' 0b2\n    ^", message)
