"""Вычисления на этапе трансляции: константы и [имя].

Константы объявляются по порядку: имя is значение;. Запись [имя]
заменяется значением константы - числом, строкой или словарём.
"""

from dataclasses import dataclass, field
from typing import Dict, List

from src.errors import TranslationError
from src.syntax import Declaration, Reference, where

RESERVED = ("is",)


@dataclass
class Result:
    """Итог трансляции: значения верхнего уровня по порядку."""

    values: List[object] = field(default_factory=list)


class Evaluator:
    """Хранит таблицу констант и вычисляет значения."""

    def __init__(self) -> None:
        """Создаёт пустую таблицу констант."""
        self.constants: Dict[str, object] = {}

    def value(self, item: object) -> object:
        """Значение с подставленными константами (с вложенностью)."""
        if isinstance(item, Reference):
            return self.constant(item)
        if isinstance(item, dict):
            return {key: self.value(element) for key, element in item.items()}
        return item

    def constant(self, reference: Reference) -> object:
        """Значение константы по имени."""
        name = str(reference.name)
        if name not in self.constants:
            raise TranslationError(
                f"{where(reference.name)}: constant '{name}' is not declared"
            )
        return self.constants[name]

    def declare(self, declaration: Declaration) -> None:
        """Объявляет константу; повторное объявление - ошибка."""
        name = str(declaration.name)
        if name in RESERVED:
            raise TranslationError(
                f"{where(declaration.name)}: '{name}' is a reserved word"
            )
        if name in self.constants:
            raise TranslationError(
                f"{where(declaration.name)}: constant '{name}' "
                "is already declared"
            )
        self.constants[name] = self.value(declaration.value)


def evaluate(statements: List[object]) -> Result:
    """Объявляет константы и вычисляет значения по порядку."""
    evaluator = Evaluator()
    result = Result()
    for statement in statements:
        if isinstance(statement, Declaration):
            evaluator.declare(statement)
        else:
            result.values.append(evaluator.value(statement))
    return result
