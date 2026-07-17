from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.engine import Engine
from app.infrastructure.db.models import Base


class _SessionConfig:
    factory = None


def init_session(engine: Engine) -> None:
    Base.metadata.create_all(bind=engine)
    _SessionConfig.factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    if _SessionConfig.factory is None:
        raise RuntimeError("La session DB n'est pas initialisée. Appelez init_session() au démarrage.")
    db: Session = _SessionConfig.factory()
    try:
        yield db
    finally:
        db.close()
