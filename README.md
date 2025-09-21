# FastWallet

FastWallet — учебный сервис кошелька на FastAPI и PostgreSQL. Позволяет создавать пользователя с кошельком, пополнять баланс, выполнять списания и смотреть историю транзакций. Проект ориентирован на демонстрацию production-подходов: типизированный код, миграции Alembic, аккуратные схемы Pydantic, атомарные операции с блокировкой строк, минимальный тестовый набор и базовая JWT-аутентификация.

## Содержание

- [Архитектура и основные идеи](#архитектура-и-основные-идеи)
- [Функциональность](#функциональность)
- [Технологический стек](#технологический-стек)
- [Требования](#требования)
- [Установка и запуск локально](#установка-и-запуск-локально)
- [Переменные окружения](#переменные-окружения)
- [Миграции базы данных](#миграции-базы-данных)
- [Запуск в Docker](#запуск-в-docker)
- [Аутентификация](#аутентификация)
- [Тестирование](#тестирование)
- [API: краткая спецификация](#api-краткая-спецификация)
- [Примеры запросов](#примеры-запросов)
- [Структура проекта](#структура-проекта)

## Архитектура и основные идеи

- Слой моделей на SQLAlchemy с явными ограничениями на уровне БД: CHECK для сумм и баланса, индексы по горячим полям.
- Pydantic v2 для входных/выходных схем, примеры для OpenAPI встроены в схемы.
- Миграции Alembic, автогенерация на основе метаданных моделей.
- Работа с денежными значениями через Decimal и Numeric(20,2) в БД; единая функция нормализации и округления.
- Атомарные операции пополнения/списания под блокировкой SELECT FOR UPDATE.
- Транзакционный менеджмент: коммит/роллбек в зависимости FastAPI (get_db()).
- JWT-аутентификация (OAuth2 Password Flow) и защита кошельковых маршрутов.

## Функциональность

- Регистрация пользователя с паролем и созданием кошелька.
- Выдача JWT-токена по логину/паролю.
- Получение состояния кошелька (только для владельца).
- Пополнение баланса (только для владельца).
- Списание средств (только для владельца).
- История транзакций с пагинацией (только для владельца).

## Технологический стек

- Python 3.13, FastAPI
- SQLAlchemy 2.x, Alembic
- PostgreSQL 16+
- Pydantic v2
- Uvicorn
- Pytest
- python-jose, passlib[bcrypt]

## Требования

- Python 3.11+ (разрабатывалось и тестировалось на 3.13)
- PostgreSQL 16+ (для локального запуска можно использовать более ранние поддерживаемые версии)
- Linux/MacOS/WSL. Для Docker-запуска достаточно Docker Engine и Docker Compose.

## Установка и запуск локально

```bash
git clone <repo_url> fastwallet
cd fastwallet

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Если зависимости для аутентификации ещё не добавлены, установите:
```bash
pip install "python-jose[cryptography]" passlib[bcrypt] python-multipart
pip freeze > requirements.txt
```

Создайте БД и пользователя в PostgreSQL (пример через psql):

```sql
CREATE USER fastwallet WITH PASSWORD 'fastwallet';
CREATE DATABASE fastwallet OWNER fastwallet;
GRANT ALL PRIVILEGES ON DATABASE fastwallet TO fastwallet;
```

Создайте файл `.env` в корне проекта (см. раздел «Переменные окружения»), затем примените миграции и запустите сервер:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

Интерфейс OpenAPI/Swagger доступен по адресу:  
`http://127.0.0.1:8000/docs`

## Переменные окружения

Файл `.env`:

```env
FASTWALLET_APP_DEBUG=true
FASTWALLET_POSTGRES_HOST=localhost
FASTWALLET_POSTGRES_PORT=5432
FASTWALLET_POSTGRES_DB=fastwallet
FASTWALLET_POSTGRES_USER=fastwallet
FASTWALLET_POSTGRES_PASSWORD=fastwallet

# JWT
FASTWALLET_JWT_SECRET_KEY=devsecret_please_change
FASTWALLET_ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Эти значения читаются через pydantic-settings. В контейнерной среде допускается задавать их переменными окружения.

## Миграции базы данных

Инициализация (выполняется один раз при создании проекта):

```bash
alembic init migrations
```

Автогенерация и применение (например, при добавлении password_hash у пользователя):

```bash
PYTHONPATH=. alembic revision --autogenerate -m "описание_изменений"
PYTHONPATH=. alembic upgrade head
```

Откат:

```bash
alembic downgrade -1
```

## Запуск в Docker

В проект включены Dockerfile и docker-compose.yml.

```bash
docker compose up --build
```

Приложение: http://127.0.0.1:8000

База данных доступна с **хоста** по адресу `localhost:5433` (порт 5432 на хосте может быть занят локальным PostgreSQL).  
Параметры подключения к БД с хоста:
- хост: `localhost`
- порт: `5433`
- база: `fastwallet`
- пользователь: `fastwallet`
- пароль: `fastwallet`

**Внутри Docker-сети** приложение подключается к БД по `db:5432` (это уже настроено в `docker-compose.yml`).

При старте контейнера приложения автоматически выполняется `alembic upgrade head`.

### Примеры подключения к БД с хоста

- `psql`:
  ```bash
  psql -h localhost -p 5433 -U fastwallet -d fastwallet
  ```
- DBeaver: Host `localhost`, Port `5433`, Database `fastwallet`, User `fastwallet`, Password `fastwallet`.

## Аутентификация

Используется OAuth2 Password Flow с выдачей JWT-токена.
- Регистрация: `POST /api/auth/register` — создаёт пользователя с паролем и кошелёк.
- Получение токена: `POST /api/auth/token` — форма `application/x-www-form-urlencoded` с полями `username` (email) и `password`. В ответе — `access_token` и `token_type="bearer"`.
- Доступ к защищённым маршрутам — через заголовок `Authorization: Bearer <token>`.

Защищены маршруты: `/api/wallets/*` — доступен только собственный кошелёк по `user_id`.

## Тестирование

Рекомендуется отдельная тестовая БД:

```sql
CREATE DATABASE fastwallet_test OWNER fastwallet;
GRANT ALL PRIVILEGES ON DATABASE fastwallet_test TO fastwallet;
```

Запуск тестов:

```bash
pytest -q
```

Фикстуры в `tests/conftest.py` создают/очищают таблицы и переопределяют зависимость get_db, направляя запросы в тестовую БД.

## API: краткая спецификация

Базовый префикс: `/api`

### Аутентификация
- `POST /api/auth/register` — регистрация пользователя (email, password, full_name?, currency). Ответ: `UserOut`.
- `POST /api/auth/token` — получение JWT. Тело: `application/x-www-form-urlencoded` с полями `username`, `password`. Ответ: `TokenOut`.

### Пользователи
- `POST /api/users` — создать пользователя с кошельком (без пароля; демонстрационный маршрут). Ответ: `UserOut`.

### Кошельки (требуется `Authorization: Bearer <token>`)
- `GET /api/wallets/{user_id}` — получить кошелёк пользователя. Ответ: `WalletOut`
- `POST /api/wallets/{user_id}/deposit` — пополнение. Тело: `OperationIn { amount: Decimal(>0), description?: str }`. Ответ: `OperationResult`
- `POST /api/wallets/{user_id}/withdraw` — списание. Тело: `OperationIn`. Ответ: `OperationResult`
- `GET /api/wallets/{user_id}/transactions?limit=&offset=` — список транзакций по убыванию даты. Ответ: `TransactionOut[]`

Коды ошибок:
- `400 Bad Request` — неверные данные, отрицательная/нулевая сумма, недостаточно средств, неверные учётные данные.
- `401 Unauthorized` — отсутствует/невалидный токен.
- `404 Not Found` — кошелёк не найден или попытка доступа к чужому ресурсу.

Подробные примеры входных и выходных схем доступны в Swagger UI.

## Примеры запросов

Регистрация:
```bash
curl -s -X POST http://127.0.0.1:8000/api/auth/register   -H "Content-Type: application/json"   -d '{"email":"user@example.com","password":"secret123","full_name":"User","currency":"RUB"}'
```

Получение токена:
```bash
curl -s -X POST http://127.0.0.1:8000/api/auth/token   -H "Content-Type: application/x-www-form-urlencoded"   -d 'username=user@example.com&password=secret123'
# {"access_token":"<JWT>","token_type":"bearer"}
```

Доступ к кошельку (подставьте корректные `user_id` и токен):
```bash
TOKEN="<JWT>"
USER_ID=1
curl -s http://127.0.0.1:8000/api/wallets/$USER_ID   -H "Authorization: Bearer $TOKEN"
```

Пополнение:
```bash
curl -s -X POST http://127.0.0.1:8000/api/wallets/$USER_ID/deposit   -H "Authorization: Bearer $TOKEN"   -H "Content-Type: application/json"   -d '{"amount":"100.00","description":"demo"}'
```

История транзакций:
```bash
curl -s "http://127.0.0.1:8000/api/wallets/$USER_ID/transactions?limit=20&offset=0"   -H "Authorization: Bearer $TOKEN"
```

## Структура проекта

```
app/
  api/
    routes/
      auth.py         # регистрация и выдача JWT
      users.py        # базовый маршрут создания пользователя (без пароля)
      wallets.py      # защищённые маршруты кошелька
    deps.py           # зависимости FastAPI (current_user из JWT)
  core/
    config.py         # конфигурация приложения
    security.py       # bcrypt и создание/проверка JWT
  crud/               # слой доступа к данным/бизнес-операции
    transaction.py
    user.py
    wallet.py
  db/
    base.py           # базовая метадата ORM
    session.py        # engine, sessionmaker, зависимость get_db
  models/             # ORM-модели (User, Wallet, Transaction)
    transaction.py
    user.py
    wallet.py
  schemas/            # Pydantic-схемы запросов/ответов
    auth.py
    transaction.py
    user.py
    wallet.py
  tests/              # тесты и фикстуры
    conftest.py
    test_wallet.py
    test_auth.py
  main.py             # создание приложения и подключение роутеров
migrations/           # Alembic (env.py, версии)
requirements.txt
alembic.ini
Dockerfile
docker-compose.yml
```
