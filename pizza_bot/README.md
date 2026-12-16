# Pizza Bot

Синхронный Telegram-бот заказа пиццы с inline-клавиатурами и хранением данных
в SQLite. Заказ проходит шаги `/start → Пицца → Размер → Напиток → Итог`.
Это самостоятельный модуль со своим диспетчером и HTTP-клиентом.

[Основной README](../README.md)

## Make и запуск

Все команды выполняются из корня репозитория. Для локального запуска нужны
Python 3.14+, uv и Make.

```bash
make install
TELEGRAM_TOKEN='ваш токен' uv run python -m pizza_bot
```

Для конфигурации через файл создайте `pizza_bot/.env`:

```dotenv
TELEGRAM_TOKEN=123456:replace_with_bot_token
TELEGRAM_BASE_URL=https://api.telegram.org
```

```bash
uv run --env-file pizza_bot/.env python -m pizza_bot
```

Остановка локального процесса — `Ctrl+C`.
При старте применяются SQL-миграции из [migrations](../migrations/);
в текущем рабочем каталоге создаётся `database.sqlite`, если файла ещё нет.

Корневые `make build`, `make run`, `make logs` и `make stop` сейчас обслуживают
контейнер `aiogram_async`. Отдельной Docker-цели для синхронного бота нет;
переопределение `IMAGE` меняет только имя образа.

### Проверки через Make

| Команда | Назначение |
| --- | --- |
| `make ruff-cs-check` | Форматирование Python-файлов всех ботов и тестов. |
| `make ruff-linter-check` | Проверка линтером. |
| `make mypy-check` | Проверка типов, включая интерфейсы хранилища и обработчиков. |
| `make test` | Запуск существующих тестов репозитория. |
| `make pre-commit` | Форматирование, линтер, типы и тесты. |

## Конфигурация

| Переменная | По умолчанию | Назначение |
| --- | --- | --- |
| `TELEGRAM_TOKEN` | Нет, обязательна | Токен бота от BotFather. |
| `TELEGRAM_BASE_URL` | `https://api.telegram.org/` | Адрес Bot API без `/botTOKEN/method`. |
| `DATABASE_PATH` | `database.sqlite` | Путь к SQLite-файлу. |
| `MIGRATIONS_DIR` | `migrations` | Каталог SQL-миграций. |

Достаточно передать токен; остальные настройки можно оставить по умолчанию.
Чтобы выбрать отдельный файл БД:

```bash
TELEGRAM_TOKEN='ваш токен' DATABASE_PATH=pizza_bot/database/database.sqlite uv run python -m pizza_bot
```

Относительные пути считаются от рабочего каталога процесса.
Сам модуль не загружает `.env`: для файла используется `uv run --env-file`.

## Стек

- Python 3.14+ и Telegram Bot API.
- `urllib.request` и `json` для синхронных HTTP-запросов.
- SQLite и стандартный модуль `sqlite3` для хранения данных.
- `dataclasses` для модели пользователя, `abc` для интерфейсов.
- Общие инструменты разработки: uv, pytest/unittest, Ruff, mypy.

## Сценарий заказа

```mermaid
flowchart LR
    Start["/start"] --> Pizza[Пицца]
    Pizza --> Size[Размер]
    Size --> Drink[Напиток]
    Drink --> Summary[Итог заказа]
```

Повторный `/start` на любом шаге очищает выбор и открывает меню пицц.
Каталог содержит пять пицц, три размера и пять вариантов напитка, включая
«Без напитка»: всего 75 сочетаний. В итог подставляются подписи выбранных кнопок.

Текущее состояние и заказ привязаны к Telegram `from.id`, а ответы отправляются
в чат текущего обновления. На нажатие бот отвечает на callback, удаляет сообщение
с клавиатурой и отправляет следующий шаг. Эти запросы выполняются последовательно.
Неверный выбор повторяет меню текущего шага.

Polling запрашивает `message` и `callback_query`, использует `timeout=30`
и `limit=10`. Следующая пачка принимается после обработки текущей.
При ошибке цикл повторяет попытку через пять секунд.

## Архитектура

```mermaid
flowchart TD
    Main[__main__.py: сборка компонентов] --> Poll[Long polling]
    Poll --> Dispatcher[Dispatcher: чтение текущего состояния]
    Dispatcher --> Logger[UpdateLoggerHandler]
    Logger --> Ensure[EnsureUserHandler]
    Ensure --> Steps[Обработчики пиццы, размера и напитка]
    Logger --> Storage[Storage / SqliteStorage]
    Ensure --> Storage
    Steps --> Storage
    Steps --> Messenger[Messenger / TelegramMessenger]
    Storage --> DB[(SQLite)]
    Messenger --> API[Telegram Bot API]
```

Диспетчер использует **Chain of Responsibility**. Сначала обработчик журнала
сохраняет обновление, затем `EnsureUserHandler` создаёт или обновляет профиль.
Подходящий обработчик шага изменяет заказ и завершает цепочку через `STOP`.

Логика заказа зависит от интерфейсов `Messenger`, `Storage` и `Clock`:
HTTP, работа с SQLite и получение времени вынесены в отдельные компоненты.
Все операции синхронные, включая запись в БД.

| Файл или каталог | Ответственность |
| --- | --- |
| `__main__.py` | Конфигурация и сборка компонентов. |
| `long_polling.py` | Получение обновлений и сдвиг offset. |
| `dispatcher.py` | Выбор обработчика по обновлению и состоянию. |
| `handlers/` | Журналирование, профиль, шаги заказа и вспомогательные ответы. |
| `catalog.py` | Callback-коды, подписи, клавиатуры и итог заказа. |
| `storage.py` | Модель `User` и интерфейс `Storage`. |
| `sqlite_storage.py` | SQL-запросы, JSON-представление заказа и применение миграций. |
| `messenger.py`, `telegram_messenger.py` | Интерфейс отправки и HTTP-реализация. |
| `clock.py` | Интерфейс времени и системные часы. |
| `telegram_update.py` | Извлечение пользователя, чата и данных callback. |
| `constants/` | Таймаут HTTP-запросов и задержка повторной попытки. |

## Хранение данных

В таблице `users` сохраняются профиль Telegram, состояние диалога и текущий
заказ в JSON. В `telegram_updates` — входящие обновления и время их получения.
Данные переживают перезапуск при сохранении того же файла SQLite.
Offset polling хранится в памяти и при новом запуске начинается с нуля.

Миграции выполняются при создании хранилища в порядке имён `.sql`-файлов.
Текущая схема создаёт таблицы через `CREATE TABLE IF NOT EXISTS`.
