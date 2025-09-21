from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings

# Синхронный engine для psycopg3
engine = create_engine(settings.SQLALCHEMY_DATABASE_URI, future=True)

# Фабрика сессий
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db() -> Generator[Session, None, None]:
    """
    Выдаёт сессию БД на время запроса.
    - После успешной обработки запроса выполняется commit.
    - При исключении выполняется rollback.
    - В конце сессия закрывается.
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
