"""Тесты синтаксического разбора."""

import unittest

from src.errors import TranslationError
from src.syntax import Declaration, Reference, parse


class ValueTest(unittest.TestCase):
    """Проверяет числа, строки, словари и комментарии."""

    def test_binary_numbers(self) -> None:
        """Числа двоичные, буква b большая или маленькая."""
        self.assertEqual(parse("0b0 0b1010 0B11 0b0001"), [0, 10, 3, 1])

    def test_strings(self) -> None:
        """Строка без кавычек; знаки языка внутри строки - просто текст."""
        self.assertEqual(parse("'web server'"), ["web server"])
        self.assertEqual(parse("''"), [""])
        self.assertEqual(parse("'a :: b (* c *) { d => [e] }'"),
                         ["a :: b (* c *) { d => [e] }"])
        self.assertEqual(parse("'Привет'"), ["Привет"])

    def test_comments(self) -> None:
        """Однострочные и многострочные комментарии пропускаются."""
        text = ":: head\n0b1 :: tail\n(* many\nlines *) 0b10 (**)\n:: end"
        self.assertEqual(parse(text), [1, 2])
        self.assertEqual(parse(""), [])

    def test_dicts(self) -> None:
        """Словари: пустые, с запятой в конце, многострочные."""
        self.assertEqual(parse("{ }"), [{}])
        self.assertEqual(parse("{ a => 0b1, b_2 => 'x', }"),
                         [{"a": 1, "b_2": "x"}])
        text = "{\n    host => 'h',\n    Port => 0b1\n}"
        self.assertEqual(parse(text), [{"host": "h", "Port": 1}])

    def test_nesting(self) -> None:
        """Словарь в словаре на любую глубину."""
        text = "{ a => { b => { c => { d => 'deep' } } } }"
        self.assertEqual(parse(text), [{"a": {"b": {"c": {"d": "deep"}}}}])

    def test_keys_keep_order(self) -> None:
        """Ключи словаря идут в порядке записи."""
        keys = list(parse("{ z => 0b1, a => 0b10, m => 0b11 }")[0])
        self.assertEqual(keys, ["z", "a", "m"])


class StatementTest(unittest.TestCase):
    """Проверяет объявления и вычисление констант."""

    def test_declaration(self) -> None:
        """Объявление константы."""
        statement = parse("max_Size2 is { a => 0b1 };")[0]
        self.assertIsInstance(statement, Declaration)
        self.assertEqual(str(statement.name), "max_Size2")
        self.assertEqual(statement.value, {"a": 1})

    def test_reference(self) -> None:
        """[имя] - вычисление константы, в том числе внутри словаря."""
        reference = parse("{ a => [port] }")[0]["a"]
        self.assertIsInstance(reference, Reference)
        self.assertEqual(str(reference.name), "port")

    def test_names_like_keyword(self) -> None:
        """Слово is внутри имени - обычное имя."""
        names = [str(item.name) for item in parse(
            "island is 0b1; is_on is 0b0; this is 0b1;"
        )]
        self.assertEqual(names, ["island", "is_on", "this"])


class SyntaxErrorTest(unittest.TestCase):
    """Проверяет сообщения о синтаксических ошибках."""

    def assert_error(self, text: str, message: str) -> None:
        """Проверяет, что текст отклонён с данным сообщением."""
        with self.assertRaises(TranslationError) as caught:
            parse(text)
        self.assertIn(message, str(caught.exception))

    def test_numbers_and_names(self) -> None:
        """Десятичные и неверные двоичные числа, неверные имена."""
        self.assert_error("x is 17;", "decimal number '17' is not")
        self.assert_error("x is 0b102;", "invalid binary number '0b102'")
        self.assert_error("0b", "invalid binary number '0b'")
        self.assert_error("{ 1a => 0b1 }", "invalid name '1a'")
        self.assert_error("_x is 0b1;", "invalid name '_x'")

    def test_unclosed(self) -> None:
        """Незакрытые строка, комментарий, словарь."""
        self.assert_error("x is 'abc;", "string is not closed")
        self.assert_error("'a\nb'", "string is not closed")
        self.assert_error("(* text", "comment is not closed")
        self.assert_error("{ a => 0b1", "line 1, column 11: unexpected end")

    def test_structure(self) -> None:
        """Запятые, стрелки, точка с запятой, скобки, знаки."""
        self.assert_error("{ a => 0b1 b => 0b0 }",
                          "unexpected 'b', expected ',', '}'")
        self.assert_error("{ a 0b1 }", "expected '=>'")
        self.assert_error("x is 0b1", "unexpected end of input, expected ';'")
        self.assert_error("x is 0b1\ny is 0b0;", "line 2, column 1")
        self.assert_error("{ a => x }", "unexpected 'x'")
        self.assert_error("x is [0b1];", "expected name")
        self.assert_error("x is 0b1 + 0b1;", "unexpected character '+'")
        self.assert_error("{ a => 0b1,, }", "unexpected ','")

    def test_context(self) -> None:
        """Сообщение показывает строку и стрелку под местом ошибки."""
        with self.assertRaises(TranslationError) as caught:
            parse("0b1\n{ a 0b1 }")
        message = str(caught.exception)
        self.assertIn("line 2, column 5", message)
        self.assertIn("{ a 0b1 }\n    ^", message)

    def test_repeated_key(self) -> None:
        """Повторный ключ в словаре."""
        self.assert_error("{ a => 0b1, a => 0b0 }",
                          "line 1, column 13: key 'a' is repeated")
