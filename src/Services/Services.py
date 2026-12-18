from Models.Models import BaseModel, Account, Transaction
from Repository.BaseRepository import BaseRepository
from Schemas.Schemas import BaseModel as BaseSchemas
from Mapper.Mapper import Mapper
from typing import Generic, TypeVar
from sqlalchemy import select, func
from datetime import datetime, timezone
from fastapi import HTTPException

Base = TypeVar('Base', bound=BaseModel)

class BaseService:
    def __init__(self, base_type: type[Base], db):
        self.db = db
        self.base_type = base_type
        self.repo = BaseRepository(base_type, db)

    def create(self, dto_instance: BaseSchemas, target_dto: type[BaseSchemas]) -> BaseSchemas:
        instance = Mapper.to_model(dto_instance, self.base_type)
        instance = self.repo.create(instance)
        return Mapper.to_dto(instance, target_dto)

    def all(self, target_dto: type[BaseSchemas]) -> list[BaseSchemas]:
        instances = self.repo.all()

        return [
            Mapper.to_dto(instance, target_dto)
            for instance in instances
        ]

    def find(self, id: int, target_dto: type[BaseSchemas]):
        instance = self.repo.find(id)

        if instance is None:
            return None

        return Mapper.to_dto(instance, target_dto)

    def update( self, id: int, dto_instance: BaseSchemas, target_dto: type[BaseSchemas]):
        instance = self.repo.update(id, dto_instance)

        if instance is None:
            return None

        return Mapper.to_dto(instance, target_dto)

    def delete(self, id: int) -> bool:
        return self.repo.delete(id)


class AccountService(BaseService):
    def check_daily_limit(self, account_id: int, account_type: str, transaction_amount: int) -> bool:

        if (account_type == 'current' and transaction_amount > 2000) or (account_type == 'saving' and transaction_amount > 500): return False

        today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        stmt = select(func.sum(Transaction.amount)).join(Account, )

        total = self.db.scalar(stmt) or 0
        total += transaction_amount

        if (account_type == 'current' and total > 5000) or (account_type == 'saving' and total > 1000): return False
        return True

    
class TransactionService(AccountService):
    def create(self, dto_instance: BaseSchemas, target_dto: type[BaseSchemas]) -> BaseSchemas:

        account_repo = BaseRepository(Account, self.db)
        account = account_repo.find(dto_instance.account_id, [Account.owner])

        if not self.check_daily_limit(account.id, account.type, dto_instance.amount): raise HTTPException(status_code=422, detail="You can't do this transaction, revise your account daily max")

        instance = Mapper.to_model(dto_instance, self.base_type)
        instance = self.repo.create(instance)
        return Mapper.to_dto(instance, target_dto)