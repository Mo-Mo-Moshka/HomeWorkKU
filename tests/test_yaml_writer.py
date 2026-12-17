"""Тесты записи результата в YAML."""

import unittest

import yaml

from src.evaluator import evaluate
from src.syntax import parse
from src.yaml_writer import to_yaml


def text_of(source: str) -> str:
    """Текст YAML для исходного текста."""
    return to_yaml(evaluate(parse(source)).values)


class YamlTest(unittest.TestCase):
    """Проверяет YAML, читая его обратно библиотекой PyYAML."""

    def test_round_trip(self) -> None:
        """YAML читается обратно в те же данные."""
        source = "{ a => 0b1, s => 'text', d => { e => { } } }"
        self.assertEqual(yaml.safe_load(text_of(source)),
                         {"a": 1, "s": "text", "d": {"e": {}}})

    def test_layout(self) -> None:
        """Ключи в порядке записи, вложенный словарь с отступом."""
        self.assertEqual(text_of("{ z => 0b1, a => { b => 'x' } }"),
                         "z: 1\na:\n  b: x\n")

    def test_strings_stay_strings(self) -> None:
        """Строки, похожие на числа, логические значения и время."""
        source = ("{ a => '12', b => 'yes', c => 'null', d => '21:00', "
                  "e => 'Привет' }")
        self.assertEqual(
            yaml.safe_load(text_of(source)),
            {"a": "12", "b": "yes", "c": "null", "d": "21:00",
             "e": "Привет"},
        )

    def test_special_keys_quoted(self) -> None:
        """Ключи вроде on, yes, null остаются строками."""
        source = "{ on => 0b1, yes => 0b10, null => 0b11 }"
        self.assertEqual(list(yaml.safe_load(text_of(source))),
                         ["on", "yes", "null"])

    def test_documents(self) -> None:
        """Несколько значений - несколько документов; пусто - пустой файл."""
        documents = list(yaml.safe_load_all(text_of("0b1 'x'")))
        self.assertEqual(documents, [1, "x"])
        self.assertEqual(text_of("a is 0b1;"), "")
