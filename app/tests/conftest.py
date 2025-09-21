import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

# Импортируем приложение и базу моделей
from app.main import app
from app.db.base import Base
from app.db.session import get_db


@pytest.fixture(scope="session")
def test_engine():
    """
    Отдельный engine на тестовую БД.
    """
    dsn = (
        f"postgresql+psycopg://{os.getenv('FASTWALLET_POSTGRES_USER', 'fastwallet')}:"
        f"{os.getenv('FASTWALLET_POSTGRES_PASSWORD', 'fastwallet')}@"
        f"{os.getenv('FASTWALLET_POSTGRES_HOST', 'localhost')}:"
        f"{int(os.getenv('FASTWALLET_POSTGRES_PORT', 5432))}/fastwallet_test"
    )
    engine = create_engine(dsn, future=True)
    # Создаём чистые таблицы для тестов
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    # После всех тестов можно дропнуть, если хочется
    Base.metadata.drop_all(engine)


@pytest.fixture()
def db_session(test_engine):
    """
    Сессия БД с откатом после каждого теста.
    """
    TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False, future=True)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


@pytest.fixture()
def client(db_session):
    """
    TestClient с переопределённой зависимостью get_db, чтобы все запросы
    ходили в тестовую БД в рамках одной сессии.
    """
    def _override_get_db():
        try:
            yield db_session
            db_session.commit()
        except Exception:
            db_session.rollback()
            raise

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
