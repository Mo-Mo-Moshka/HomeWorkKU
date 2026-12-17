# Транслятор учебного конфигурационного языка в YAML

Инструмент командной строки. Читает текст на учебном конфигурационном
языке из стандартного ввода, проверяет синтаксис, вычисляет константы
и записывает результат в формате YAML в файл, путь к которому задан
ключом `-o`.

Текущее состояние: **этап 4** — примеры конфигураций из двух предметных
областей.

## 1. Общее описание

Обработка идёт в три шага:

1. **Синтаксический разбор** (`src/syntax.py`). Грамматика языка записана
   в файле `src/config.lark`. По ней специализированный инструмент
   синтаксического разбора — библиотека [Lark](https://github.com/lark-parser/lark)
   (парсер LALR) — строит дерево разбора. Класс `ToSyntax` превращает
   дерево в объекты Python: число — `int`, строка — `str`, словарь —
   `dict`, объявление — `Declaration`, вычисление константы — `Reference`.
2. **Вычисления на этапе трансляции** (`src/evaluator.py`). Константы
   объявляются по порядку, `[имя]` заменяется значением константы.
3. **Запись YAML** (`src/yaml_writer.py`) библиотекой PyYAML.

При синтаксической ошибке программа печатает номер строки и столбца,
что ожидалось, и строку текста со стрелкой `^` под местом ошибки.
Код завершения при ошибке — 1, выходной файл при этом не создаётся.

### Синтаксис языка

| Конструкция | Запись | Пример |
|---|---|---|
| Однострочный комментарий | `:: текст` до конца строки | `:: настройки` |
| Многострочный комментарий | `(* текст *)`, может занимать несколько строк | `(* порт *)` |
| Число | `0[bB][01]+` (двоичное) | `0b1010` = 10, `0B11` = 3 |
| Строка | `'текст'` | `'mail.example.org'` |
| Словарь | `{ имя => значение, имя => значение, ... }` | `{ host => 'h', port => 0b11001 }` |
| Имя | `[a-zA-Z][_a-zA-Z0-9]*` | `max_size2` |
| Значение | число, строка, словарь или `[имя]` | |
| Объявление константы | `имя is значение;` | `port is 0b11001;` |
| Вычисление константы | `[имя]` | `[port]` |

- Словари вкладываются друг в друга на любую глубину. Пары разделяются
  запятыми, запятая после последней пары разрешена. Пустой словарь — `{ }`.
- Ключи словаря не повторяются; в YAML они идут в порядке записи.
- Строка — любые символы между одинарными кавычками в пределах одной
  строки, кроме самой кавычки. Знаки языка внутри строки — просто текст:
  `'a :: b'` — строка, а не комментарий.
- Константа может хранить любое значение: число, строку, словарь.
  Константа существует только на этапе трансляции и в YAML не попадает.
- Слово `is` зарезервировано и не может быть именем константы.

### Формат YAML

Каждое значение верхнего уровня (не объявление) становится документом
YAML. Обычно в файле одно значение — словарь с настройками. Если значений
несколько, документы разделяются строкой `---`. Файл только из объявлений
даёт пустой YAML. Строки, которые YAML понял бы иначе (`'12'`, `'yes'`,
`'21:00'`), и такие же ключи записываются в кавычках и остаются строками.

## 2. Функции и настройки

| Ключ | Значение |
|---|---|
| `-o ФАЙЛ`, `--output ФАЙЛ` | путь к выходному файлу YAML (обязательный); папки создаются сами |
| `-h`, `--help` | справка |

Входной текст — стандартный ввод: `run.bat -o out.yaml < файл.conf`.
Без перенаправления `<` программа ждёт текст с клавиатуры; ввод
заканчивается `Ctrl+Z` и `Enter` (Windows) или `Ctrl+D` (Linux, macOS).

| Модуль | Функция | Назначение |
|---|---|---|
| `src/config.lark` | — | грамматика языка для Lark |
| `src/syntax.py` | `parse` | разбирает текст, возвращает объявления и значения |
| | `ToSyntax` | превращает дерево Lark в объекты Python, проверяет повтор ключей |
| | `syntax_error`, `describe`, `bad_place` | понятное сообщение о синтаксической ошибке |
| `src/evaluator.py` | `evaluate` | объявляет константы и вычисляет значения по порядку |
| | `Evaluator.declare` | объявляет константу, проверяет повтор и зарезервированное слово |
| | `Evaluator.value`, `Evaluator.constant` | подставляют значения констант |
| `src/yaml_writer.py` | `to_yaml` | текст YAML |
| `src/main.py` | `run` | ключ `-o`, трансляция, запись, код завершения |
| | `read_input`, `decode` | читают стандартный ввод (UTF-8 или кодировка системы) |
| `src/errors.py` | `TranslationError` | ошибка, которую видит пользователь |

Сообщения об ошибках (примеры в `examples/errors/`):

| Ошибка | Сообщение |
|---|---|
| Десятичное число | `decimal number '25' is not allowed, numbers are binary like 0b101` |
| Неверное двоичное число | `invalid binary number '0b102', digits must be 0 or 1` |
| Имя не с буквы | `invalid name '1port', a name starts with a letter` |
| Незакрытая строка | `string is not closed, ' is missing on the same line` |
| Незакрытый комментарий | `comment is not closed, *) is missing` |
| Нет запятой в словаре | `unexpected 'port', expected ',', '}'` |
| Нет `=>` | `unexpected '0b1', expected '=>'` |
| Нет `;` | `unexpected 'host', expected ';'` |
| Имя без `[ ]` | `unexpected 'title', expected '[', '{', number, string` |
| Недопустимый символ | `unexpected character '+'` |
| Повтор ключа | `key 'port' is repeated in dictionary` |
| Константа не объявлена | `constant 'base' is not declared` |
| Повторное объявление | `constant 'port' is already declared` |
| Зарезервированное слово | `'is' is a reserved word` |

Каждое сообщение начинается с номера строки и столбца.

## 3. Установка, запуск и тесты

Нужен Python 3.9 или новее и библиотеки из `requirements.txt`
(Lark и PyYAML).

| Действие | Windows | Linux, macOS |
|---|---|---|
| Установить библиотеки | `install.bat` | `./install.sh` |
| Тесты | `test.bat` | `./test.sh` |
| Перевести файл | `run.bat -o out.yaml < examples\library.conf` | `./run.sh -o out.yaml < examples/library.conf` |
| Все примеры | `examples\demo.bat` | `sh examples/demo.sh` |
| Все ошибки | `examples\errors.bat` | `sh examples/errors.sh` |

Тесты (`tests/`) покрывают каждую конструкцию языка и их вложенность,
все сообщения об ошибках, формат YAML (результат читается обратно
PyYAML) и все примеры.

## 4. Примеры использования

`examples/basics.conf` — все конструкции языка в одном файле.

### Почтовый сервер (`examples/mail_server.conf`)

```text
:: Почтовый сервер: адреса, порты, шифрование, ограничения.
(*
   Порты в двоичной записи:
   0b11001 = 25, 0b111010001 = 465, 0b1001001101 = 589.
*)
domain is 'mail.example.org';
admin is 'postmaster@example.org';
tls is {
    enabled => 0b1,
    certificate => '/etc/ssl/mail.pem',
    min_version => '1.2',
};

{
    server => {
        hostname => [domain],
        smtp_port => 0b11001,
        smtps_port => 0b111010001,
        submission_port => 0b1001001101,
        tls => [tls],
    },
    limits => {
        max_message_mb => 0b11001,
        max_recipients => 0b1100100,
    },
    contacts => { abuse => [admin], postmaster => [admin] },
}
```

```text
> run.bat -o output\mail_server.yaml < examples\mail_server.conf
saved: output\mail_server.yaml
```

```yaml
server:
  hostname: mail.example.org
  smtp_port: 25
  smtps_port: 465
  submission_port: 589
  tls:
    enabled: 1
    certificate: /etc/ssl/mail.pem
    min_version: '1.2'
limits:
  max_message_mb: 25
  max_recipients: 100
contacts:
  abuse: postmaster@example.org
  postmaster: postmaster@example.org
```

### Библиотека (`examples/library.conf`)

```text
:: Электронная библиотека: правила выдачи книг и залы.
(* 0b1110 = 14 дней, 0b11 = 3 продления, 0b101 = 5 книг. *)
loan_days is 0b1110;
renewals is 0b11;
student is { max_books => 0b101, loan_days => [loan_days] };
teacher is { max_books => 0b10100, loan_days => 0b11110 };

{
    library => {
        name => 'Научная библиотека',
        open => '09:00',
        close => '21:00',
    },
    loans => {
        renewals => [renewals],
        student => [student],
        teacher => [teacher],
    },
    halls => {
        reading => { seats => 0b1111000, quiet => 0b1 },
        computer => { seats => 0b101000, quiet => 0b0 },
    },
}
```

```yaml
library:
  name: Научная библиотека
  open: 09:00
  close: '21:00'
loans:
  renewals: 3
  student:
    max_books: 5
    loan_days: 14
  teacher:
    max_books: 20
    loan_days: 30
halls:
  reading:
    seats: 120
    quiet: 1
  computer:
    seats: 40
    quiet: 0
```

### Ошибка

```text
> run.bat -o output\error.yaml < examples\errors\missing_comma.conf
error: syntax error at line 1, column 15: unexpected 'port', expected ',', '}'
{ host => 0b1 port => 0b10 }
              ^
```
