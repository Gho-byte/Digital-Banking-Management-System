from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, update, delete
from abc import ABC, abstractmethod
from typing import TypeVar, Generic
from Models import Models
from Schemas import Schemas

Base = TypeVar('Base', bound=Models.BaseModel)

class BaseRepositoryInterface(ABC, Generic[Base]):

    @abstractmethod
    def create(self, instance: Base) -> Base:
        pass

    @abstractmethod
    def all(self) -> list[Base]:
        pass

    @abstractmethod
    def find(self, id: int) -> Base | None:
        pass

    @abstractmethod
    def update(self, id: int, update_dto: Models.BaseModel) -> Base | None:
        pass

    @abstractmethod
    def delete(self, id: int) -> bool:
        pass

class BaseRepository(BaseRepositoryInterface[Base], Generic[Base]):

    def __init__(self, model: type[Base], db: Session):
        self.db = db
        self.model = model

    def create(self, instance: Base) -> Base:
        self.db.add(instance)
        self.db.flush()
        self.db.refresh(instance)
        return instance

    def all(self) -> list[Base]:
        stmt = select(self.model)
        return list(self.db.scalars(stmt).all())

    def find(self, id: int, relations: list | None = None) -> Base | None:
        stmt = select(self.model).where(self.model.id == id)

        if relations:
            stmt = stmt.options(
                *[selectinload(relation) for relation in relations]
            )

        return self.db.scalars(stmt).first()

    def findBy(self, column: str, value: str):

        if not column in self.model.__table__.c:
            raise ValueError(f'Invalid column {column}')

        stmt = select(self.model).where(getattr(self.model, column) == value)
        return self.db.scalars(stmt).first()

    def update( self, id: int, update_dto: Models.BaseModel) -> Base | None:

        instance = self.find(id)

        if instance is None:
            return None

        update_data = update_dto.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(instance, key, value)

        self.db.flush()
        self.db.refresh(instance)

        return instance

    def delete(self, id: int) -> bool:
        instance = self.find(id)

        if instance is None:
            return False

        self.db.delete(instance)
        self.db.flush()

        return True