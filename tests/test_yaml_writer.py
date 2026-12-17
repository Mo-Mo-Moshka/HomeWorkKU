"""Тесты записи результата в YAML."""

import unittest

import yaml

from src.syntax import parse
from src.yaml_writer import to_yaml


def text_of(source: str) -> str:
    """Текст YAML для исходного текста."""
    return to_yaml(parse(source))


class YamlTest(unittest.TestCase):
    """Проверяет YAML, читая его обратно библиотекой PyYAML."""

    def test_round_trip(self) -> None:
        """YAML читается обратно в те же данные."""
        self.assertEqual(yaml.safe_load(text_of("0b1010")), 10)
        self.assertEqual(yaml.safe_load(text_of("'text'")), "text")

    def test_strings_stay_strings(self) -> None:
        """Строки, похожие на числа, логические значения и время."""
        for text in ("12", "yes", "null", "21:00", "Привет"):
            self.assertEqual(yaml.safe_load(text_of(f"'{text}'")), text)

    def test_documents(self) -> None:
        """Несколько значений - несколько документов; пусто - пустой файл."""
        documents = list(yaml.safe_load_all(text_of("0b1 'x'")))
        self.assertEqual(documents, [1, "x"])
        self.assertEqual(text_of(":: only comment"), "")
