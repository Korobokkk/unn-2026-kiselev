# Telegram Bots

Три самостоятельных Telegram-бота на Python: эхо-бот, синхронный бот заказа
пиццы и его асинхронная реализация на aiogram. Модули не импортируют код друг
друга; инструменты разработки, тесты и конфигурация зависимостей общие.

## Сборка и запуск через Make

Корневые `Makefile` и `Dockerfile` собирают и запускают **`aiogram_async`**.
Для работы с контейнером нужны Make и запущенный Docker Engine.
Все команды ниже выполняются из корня репозитория.

Создайте `aiogram_async/.env` и укажите токен бота от BotFather и адрес API:

```dotenv
TELEGRAM_TOKEN=123456:replace_with_bot_token
TELEGRAM_BASE_URL=https://api.telegram.org
```

Для проверки на платформе замените `TELEGRAM_BASE_URL` на выданный ею адрес.
Адрес задаётся без `/botTOKEN/method`. Если переменная не передана процессу,
асинхронный бот использует `https://api.telegram.org`.

```bash
make build  # собрать образ aiogram_async:latest
make run    # пересоздать и запустить контейнер в фоне
make logs   # смотреть логи
```

`Ctrl+C` при просмотре логов завершает только просмотр. Для остановки бота:

```bash
make stop
```

### Команды Make

| Команда | Что делает |
| --- | --- |
| `make install` | Устанавливает зависимости приложения и разработки через `uv sync --dev`. |
| `make build` | Собирает Docker-образ из корневого `Dockerfile`. |
| `make run` | Сначала выполняет `stop`, затем запускает контейнер с `.env` и политикой `unless-stopped`. |
| `make stop` | Останавливает и удаляет контейнер с настроенным именем. |
| `make logs` | Показывает логи контейнера с ожиданием новых записей. |
| `make ruff-cs-check` | Форматирует Python-файлы через `ruff format`; команда изменяет файлы. |
| `make ruff-linter-check` | Проверяет Python-код через `ruff check`. |
| `make mypy-check` | Проверяет типы во всех трёх модулях ботов. |
| `make test` | Запускает тесты из `tests/` через pytest. |
| `make pre-commit` | Выполняет форматирование, линтер, проверку типов и тесты. |

Для команд разработки нужны Python **3.14+**, uv и Make. Docker устанавливает
зависимости внутри образа; предварительный `make install` для сборки не нужен.

### Параметры контейнера

| Параметр Make | Значение по умолчанию |
| --- | --- |
| `IMAGE` | `aiogram_async:latest` |
| `CONTAINER` | `aiogram_async` |
| `ENV` | `aiogram_async/.env` |

Примеры переопределения:

```bash
make run ENV=/path/to/bot.env
make build IMAGE=aiogram_async:dev
make run IMAGE=aiogram_async:dev CONTAINER=aiogram_async_dev
make logs CONTAINER=aiogram_async_dev
make stop CONTAINER=aiogram_async_dev
```

Параметры задаются для каждого вызова Make отдельно. Изменение `IMAGE` меняет
имя образа, а запускаемый модуль задаётся в `Dockerfile`.
После изменения кода выполните `make build` и `make run`.
После изменения `.env` достаточно `make run`.
Файлы `.env` исключены из Docker-контекста; значения передаются при запуске.

## Модули

| Модуль | Назначение | Обработка | Хранение состояния |
| --- | --- | --- | --- |
| [echo_bot](echo_bot/README.md) | Возвращает отправленный текст или стикер. | Синхронная, собственный диспетчер. | Состояние диалога не требуется. |
| [pizza_bot](pizza_bot/README.md) | Оформляет заказ: пицца → размер → напиток → итог. | Синхронная, цепочка обработчиков. | SQLite: профиль, текущий заказ, входящие обновления. |
| [aiogram_async](aiogram_async/README.md) | Оформляет такой же заказ с конкурентной обработкой запросов. | `asyncio`, aiogram, изоляция по пользователю. | FSM `MemoryStorage`, в памяти процесса. |

## Локальный запуск

```bash
make install
```

Запустите нужный модуль, передав переменные окружения:

```bash
TELEGRAM_TOKEN='ваш токен' TELEGRAM_BASE_URL=https://api.telegram.org uv run python -m echo_bot
TELEGRAM_TOKEN='ваш токен' uv run python -m pizza_bot
TELEGRAM_TOKEN='ваш токен' uv run python -m aiogram_async
```

Каждая строка запускает отдельный процесс. Для загрузки переменных из файла:

```bash
uv run --env-file aiogram_async/.env python -m aiogram_async
```

`echo_bot` требует обе переменные: `TELEGRAM_TOKEN` и `TELEGRAM_BASE_URL`.
У обоих ботов заказа пиццы адрес API имеет значение по умолчанию.
Дополнительные настройки SQLite описаны в [README синхронного бота](pizza_bot/README.md).

## Технологический стек

| Технология | Использование |
| --- | --- |
| Python 3.14+ | Язык всех модулей. |
| Telegram Bot API | Получение обновлений и отправка ответов по HTTP. |
| `urllib.request`, `json` | HTTP-клиент и сериализация в синхронных ботах; стандартная библиотека Python. |
| aiogram 3, aiohttp | Маршрутизация, FSM и асинхронный HTTP-транспорт в `aiogram_async`. |
| `asyncio` | Цикл событий, задачи и конкурентное ожидание запросов. |
| SQLite, `sqlite3` | Хранение данных синхронного `pizza_bot`. |
| uv, `pyproject.toml`, `uv.lock` | Зависимости и зафиксированные версии пакетов. |
| Docker, Make | Упаковка приложения и команды управления. |
| pytest, unittest | Модульные тесты и HTTP-тесты с управляемыми ответами API. |
| Ruff, mypy, pre-commit | Форматирование, линтер и проверка типов. |
| GitHub Actions | Проверки кода, сборка образа и публикация в GHCR при push в `master`. |

## Принципы работы и архитектура

Все боты получают обновления через **long polling**: отправляют `getUpdates`,
обрабатывают ответ и повторяют запрос со сдвинутым `offset`.
Входящий HTTP-сервер для работы самих ботов не требуется.

### Синхронные боты

```mermaid
flowchart LR
    Poll[Long polling] --> Dispatch[Dispatcher]
    Dispatch --> Chain[Цепочка обработчиков]
    Chain --> Messenger[TelegramMessenger]
    Messenger --> API[Telegram Bot API]
    Chain --> Storage[Storage: только pizza_bot]
```

Диспетчер перебирает обработчики в заданном порядке: `can_handle` определяет,
подходит ли обновление, а `HandlerStatus.CONTINUE` или `STOP` управляет
продолжением цепочки. Это паттерн **Chain of Responsibility**.
Интерфейс `Messenger` отделяет обработчики от HTTP-клиента;
в `pizza_bot` интерфейс `Storage` также отделяет логику заказа от SQLite.
Следующий poll начинается после обработки текущей пачки и завершения её ответов.

### Асинхронный бот

```mermaid
flowchart LR
    Poll[Один активный getUpdates] --> Tasks[Задача asyncio для каждого update]
    Tasks --> Lock[Изоляция событий по from.id]
    Lock --> Router[Dispatcher и Router aiogram]
    Router <--> FSM[MemoryStorage: шаг и выбор]
    Router --> Replies[Три запроса через asyncio.gather]
    Replies --> API[Telegram Bot API]
```

Задачи отдают управление циклу событий во время `await`, позволяя выполнять
другие операции, пока HTTP-ответ ещё в пути. Polling принимает следующую пачку,
не ожидая завершения обработчиков. Шаги разных пользователей выполняются
конкурентно; блокировка по `from.id` сохраняет порядок шагов одного человека.
Три запроса на нажатие запускаются совместно через `asyncio.gather`.

FSM хранит выбранные значения и текущий шаг диалога. Состояние `aiogram_async`
исчезает после остановки процесса; данные `pizza_bot` остаются в файле SQLite.
Подробные схемы и состав файлов приведены в README каждого модуля.

## Структура репозитория

```text
echo_bot/          Синхронный эхо-бот
pizza_bot/         Синхронный бот заказа пиццы с SQLite
aiogram_async/     Асинхронный бот заказа пиццы на aiogram
migrations/        SQL-миграции для pizza_bot
tests/             Тесты диспетчера, обработчиков, polling и конкурентности
Dockerfile         Образ aiogram_async
Makefile           Команды сборки, запуска и проверки
pyproject.toml     Зависимости и настройки Ruff/mypy
uv.lock            Зафиксированные версии зависимостей
.github/workflows/ CI/CD
```

## Проверки

```bash
make pre-commit
```

Тесты асинхронного бота поднимают локальный HTTP-сервер, который задерживает
ответы Bot API. Это позволяет проверить реально отправленные запросы,
последовательность шагов одного пользователя и конкурентность разных
пользователей. Дополнительно проверяются все 75 сочетаний каталога и сброс заказа.
Настоящий токен Telegram для тестов не требуется.
