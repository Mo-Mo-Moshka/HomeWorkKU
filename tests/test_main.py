"""Тесты запуска: файл YAML, сообщения об ошибках, примеры."""

import io
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

import yaml

from src.main import decode, run

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(ROOT, "examples")


def read(path: str) -> str:
    """Текст файла в UTF-8."""
    with open(path, encoding="utf-8") as source:
        return source.read()


class MainTest(unittest.TestCase):
    """Проверяет программу целиком."""

    def output_path(self) -> str:
        """Путь к файлу во временной папке."""
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        return os.path.join(folder, "out", "result.yaml")

    def launch(self, text: str, path: str) -> tuple:
        """Запускает трансляцию; возвращает код, вывод и ошибки."""
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = run(["-o", path], text)
        return code, out.getvalue(), err.getvalue()

    def test_writes_file(self) -> None:
        """YAML записывается в файл, папки создаются."""
        path = self.output_path()
        code, out, _ = self.launch("{ a => 0b1010 }", path)
        self.assertEqual(code, 0)
        self.assertIn("saved:", out)
        self.assertEqual(read(path), "a: 10\n")

    def test_error(self) -> None:
        """Ошибка: код 1, сообщение в потоке ошибок, файла нет."""
        path = self.output_path()
        code, _, err = self.launch("{ a => [b] }", path)
        self.assertEqual(code, 1)
        self.assertIn("error: line 1", err)
        self.assertFalse(os.path.exists(path))

    def test_decode(self) -> None:
        """UTF-8 с BOM и без него."""
        self.assertEqual(decode(":: привет\n".encode("utf-8")), ":: привет\n")
        self.assertEqual(decode(b"\xef\xbb\xbf0b1"), "0b1")

    def test_examples(self) -> None:
        """Все примеры переводятся в словарь YAML."""
        names = [name for name in os.listdir(EXAMPLES)
                 if name.endswith(".conf")]
        self.assertGreaterEqual(len(names), 3)
        for name in names:
            path = self.output_path()
            text = read(os.path.join(EXAMPLES, name))
            code, _, err = self.launch(text, path)
            self.assertEqual(code, 0, err)
            self.assertIsInstance(yaml.safe_load(read(path)), dict)

    def translated(self, name: str) -> dict:
        """Результат трансляции примера из examples."""
        path = self.output_path()
        self.launch(read(os.path.join(EXAMPLES, name + ".conf")), path)
        return yaml.safe_load(read(path))

    def test_domain_values(self) -> None:
        """Два примера из разных областей дают ожидаемые значения."""
        server = self.translated("mail_server")["server"]
        self.assertEqual((server["smtp_port"], server["smtps_port"]),
                         (25, 465))
        self.assertEqual(server["hostname"], "mail.example.org")
        self.assertEqual(server["tls"]["min_version"], "1.2")
        loans = self.translated("library")["loans"]
        self.assertEqual(loans["student"], {"max_books": 5, "loan_days": 14})
        self.assertEqual(loans["renewals"], 3)

    def test_error_examples(self) -> None:
        """Каждый пример из examples/errors даёт ошибку."""
        folder = os.path.join(EXAMPLES, "errors")
        names = sorted(os.listdir(folder))
        self.assertTrue(names)
        for name in names:
            text = read(os.path.join(folder, name))
            code, _, err = self.launch(text, self.output_path())
            self.assertEqual(code, 1, name)
            self.assertIn("error:", err)
