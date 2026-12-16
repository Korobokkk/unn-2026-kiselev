# Echo Bot

Синхронный Telegram-бот: возвращает текстовые сообщения и стикеры в тот же чат.
Другие типы обновлений игнорируются. Модуль работает без базы данных и aiogram.

[Основной README](../README.md)

## Make и запуск

Все команды выполняются из корня репозитория. Для локального запуска нужны
Python 3.14+, uv и Make.

```bash
make install
TELEGRAM_TOKEN='ваш токен' TELEGRAM_BASE_URL=https://api.telegram.org uv run python -m echo_bot
```

Для конфигурации через файл создайте `echo_bot/.env`:

```dotenv
TELEGRAM_TOKEN=123456:replace_with_bot_token
TELEGRAM_BASE_URL=https://api.telegram.org
```

```bash
uv run --env-file echo_bot/.env python -m echo_bot
```

Остановка локального процесса — `Ctrl+C`.
Корневые `make build`, `make run`, `make logs` и `make stop` сейчас относятся
к контейнеру `aiogram_async`. Отдельной Docker-цели для эхо-бота нет;
изменение `IMAGE` не переключает запускаемый модуль.

### Проверки через Make

| Команда | Назначение |
| --- | --- |
| `make ruff-cs-check` | Форматирование Python-файлов всех ботов и тестов. |
| `make ruff-linter-check` | Проверка линтером. |
| `make mypy-check` | Проверка типов. |
| `make test` | Запуск всех тестов репозитория. |
| `make pre-commit` | Последовательный запуск всех перечисленных проверок. |

## Конфигурация

| Переменная | Обязательна | Назначение |
| --- | --- | --- |
| `TELEGRAM_TOKEN` | Да | Токен бота от BotFather. |
| `TELEGRAM_BASE_URL` | Да | Адрес Bot API, например `https://api.telegram.org`, без `/botTOKEN/method`. |

В этом модуле у `TELEGRAM_BASE_URL` нет значения по умолчанию.
Завершающий `/` допускается. Файл `.env` загружается командой uv с `--env-file`;
сам модуль читает уже переданные переменные окружения.

## Стек

- Python 3.14+.
- Telegram Bot API: `getUpdates`, `sendMessage`, `sendSticker`.
- Стандартная библиотека: `urllib.request`, `json`, `logging`, `time`.
- Общие инструменты разработки: uv, pytest/unittest, Ruff, mypy.

## Принцип работы

1. Бот вызывает `getUpdates` с `timeout=30`, `limit=67` и `allowed_updates=["message"]`.
2. Диспетчер последовательно перебирает обработчики текста и стикеров.
3. Обработчик отправляет ответ в чат из обновления и возвращает `STOP`.
4. После обработки пачки начинается следующий запрос с обновлённым `offset`.

Текст возвращается без изменений. Для стикера используется его `file_id`:
скачивать и заново загружать файл не требуется. Начальный `offset` равен нулю,
далее используется максимальный принятый `update_id + 1`.

HTTP-вызовы блокирующие: пока отправляется ответ, следующий шаг обработки
не выполняется. При ошибке цикл записывает исключение в лог и повторяет polling
через пять секунд. Таймаут HTTP-запроса — 40 секунд.

## Архитектура

```mermaid
flowchart TD
    Main[__main__.py: конфигурация] --> Poll[long_polling.py]
    Poll --> Dispatcher[dispatcher.py]
    Dispatcher --> Text[MessageTextHandler]
    Dispatcher --> Sticker[MessageStickerHandler]
    Text --> Interface[Messenger]
    Sticker --> Interface
    Interface --> HTTP[TelegramMessenger: urllib]
    HTTP --> API[Telegram Bot API]
```

Обработчики организованы как **Chain of Responsibility**: `can_handle`
проверяет применимость, `handle` выполняет действие, а `HandlerStatus`
управляет продолжением цепочки. Зависимость от интерфейса `Messenger`
позволяет подменять отправку сообщений в тестах.

| Файл | Ответственность |
| --- | --- |
| `__main__.py` | Чтение окружения, создание компонентов, запуск polling. |
| `long_polling.py` | Приём обновлений, offset и повтор после ошибки. |
| `dispatcher.py` | Перебор обработчиков и остановка цепочки. |
| `messenger.py` | Абстрактный интерфейс Telegram-операций. |
| `telegram_messenger.py` | HTTP POST с JSON в Bot API. |
| `handlers/` | Интерфейс обработчика, обработчики текста и стикеров. |

## Тесты модуля

В [tests](../tests/) проверяются маршрутизация, порядок обработчиков,
статусы `CONTINUE`/`STOP`, возврат текста и расчёт offset.
Вместо реального Telegram используются подмены `Messenger`.
