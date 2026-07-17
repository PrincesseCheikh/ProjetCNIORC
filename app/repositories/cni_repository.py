from typing import Protocol
from sqlalchemy.orm import Session
from app.domain.models import CNIRectoData, CNIVersoData
from app.infrastructure.db.models import CNIRectoORM, CNIVersoORM


class CNIRepository(Protocol):
    """Contrat de persistance — indépendant de toute technologie."""

    def save(self, recto: CNIRectoData, verso: CNIVersoData) -> None:
        ...


class SQLAlchemyCNIRepository:
    """Implémentation SQLAlchemy du CNIRepository."""

    def __init__(self, db: Session):
        self._db = db

    def save(self, recto: CNIRectoData, verso: CNIVersoData) -> None:
        recto_row = self._db.query(CNIRectoORM).filter_by(numero_cni=recto.numero_cni).first()
        if recto_row:
            for k, v in vars(recto).items():
                if k != "numero_cni" and v is not None:
                    setattr(recto_row, k, v)
        else:
            recto_row = CNIRectoORM(**vars(recto))
            self._db.add(recto_row)
        self._db.flush()

        verso_row = self._db.query(CNIVersoORM).filter_by(numero_cni=verso.numero_cni).first()
        if verso_row:
            for k, v in vars(verso).items():
                if k != "numero_cni" and v is not None:
                    setattr(verso_row, k, v)
        else:
            verso_row = CNIVersoORM(**vars(verso))
            self._db.add(verso_row)
        self._db.commit()
