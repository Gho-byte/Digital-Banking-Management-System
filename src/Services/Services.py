from Models.Models import BaseModel, Account, Transaction, Withdrawal, Transfer, Deposit
from Repository.BaseRepository import BaseRepository
from Schemas.Schemas import BaseModel as BaseSchemas, AccountCreate
from Mapper.Mapper import Mapper
from typing import Generic, TypeVar
from sqlalchemy import select, func, exists
from datetime import datetime, timezone
from fastapi import HTTPException
from uuid import uuid4

Base = TypeVar('Base', bound=BaseModel)

class BaseService:
    def __init__(self, base_type: type[Base], db):
        self.db = db
        self.base_type = base_type
        self.repo = BaseRepository(base_type, db)

    def create(self, dto_instance: BaseSchemas, target_dto: type[BaseSchemas]) -> BaseSchemas:
        try:
            instance = Mapper.to_model(dto_instance, self.base_type)
            instance = self.repo.create(instance)
            self.db.commit()
            return Mapper.to_dto(instance, target_dto)

        except Exception:
            self.db.rollback()
            raise

    def all(self, target_dto: type[BaseSchemas]) -> list[BaseSchemas]:
        instances = self.repo.all()

        return [
            Mapper.to_dto(instance, target_dto)
            for instance in instances
        ]

    def find(self, id: int, target_dto: type[BaseSchemas]):
        print('you are in the find method' , type(id))
        instance = self.repo.find(id)
        
        for key, value in instance.__dict__.items():
            print(key, value)

        if instance is None:
            return None

        return Mapper.to_dto(instance, target_dto)

    def update( self, id: int, dto_instance: BaseSchemas, target_dto: type[BaseSchemas]):
        try:
            instance = self.repo.update(id, dto_instance)

            if instance is None:
                return None

            return Mapper.to_dto(instance, target_dto)
        except Exception:
            self.db.rollback()
            raise

    def delete(self, id: int) -> bool:
        try:
            return self.repo.delete(id)
        except Exception:
            self.db.rollback()
            raise

class AccountService(BaseService):
    def create(self, dto_instance: BaseSchemas, target_dto: type[BaseSchemas]) -> BaseSchemas:
        stmt = select(
            exists().where(self.base_type.owner_id == dto_instance.owner_id).where(self.base_type.type == dto_instance.type)
        )

        check = self.db.scalar(stmt)
        if check: raise ValueError(f"You can't create a new {dto_instance.type} account")

        data = dto_instance.model_dump(mode='json', exclude_unset=True, exclude_none=True)
        data['account_number'] = str(uuid4())

        dto_instance = AccountCreate(**data)
        return super().create(dto_instance, target_dto)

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

        self.save_transaction_type(dto_instance, instance.id, account.id)
        return Mapper.to_dto(instance, target_dto)

    def save_transaction_type(self, dto_instance: BaseSchemas, transaction_id: int, account_id: int):
        try:
            types = {
                'withdrawal' : Withdrawal,
                'transfer' : Transfer,
                'deposit' : Deposit
            }

            repo = BaseRepository(types[dto_instance.type], self.db)
            data = {'transaction_id': transaction_id}

            if dto_instance.type == 'transfer':
                data['src_account_id'] = account_id
                data['dst_account_id'] = dto_instance.dst_account_id
            else:
                data['account_id'] = account_id

            instance = types[dto_instance.type](**data)

            repo.create(instance)
        except Exception as e:
            print(f'[-] Save Transaction Type Exc: {e}')
            raise HTTPException(status_code=500, detail='Internal Server Error')
