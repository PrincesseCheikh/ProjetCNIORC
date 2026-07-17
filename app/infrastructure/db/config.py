import os
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from dotenv import load_dotenv

load_dotenv(encoding="utf-8")


def build_engine() -> Engine:
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise EnvironmentError(
            "La variable d'environnement DATABASE_URL est requise.\n"
            "Exemple : set DATABASE_URL=postgresql://user:pass@localhost:5432/cni_db"
        )
    return create_engine(url, pool_pre_ping=True)
