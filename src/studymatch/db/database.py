from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from studymatch.core.config import get_settings


settings = get_settings()

DATABASE_URL = settings.database_url.get_secret_value()

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


class Base(DeclarativeBase):
    pass


SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False,
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()