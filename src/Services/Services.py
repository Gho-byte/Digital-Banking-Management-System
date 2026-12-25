from Schemas.Schemas import BaseModel as BaseSchemas, AccountCreate, TokensResponse, AccessTokenResponse, UserResponse, UserLogin, UserRegister, RegisterResponse, UserCreate, RefreshToken
from Models.Models import BaseModel, Account, Transaction, Withdrawal, Transfer, Deposit, User, UserStatus, Roles
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from Repository.BaseRepository import BaseRepository
from fastapi import HTTPException, Request, Depends
from datetime import datetime, timezone, timedelta
from sqlalchemy import select, func, exists
from typing import Generic, TypeVar
from Mapper.Mapper import Mapper
from base64 import b64encode
from core.database import database
from uuid import uuid4
from os import getenv
import bcrypt
import jwt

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
        instance = self.repo.find(id)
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

class UserService(BaseService):
    def check_role(self, user_id: int, user_role: str):
        user = self.repo.find(user_id)
        if user is None or user.role != user_role: return None
        return user

    def refresh(self, dto: RefreshToken):
        payload = JWTService().check_token_validation(dto.refresh_token, 'refresh_token')
        if payload is None: raise ValueError('Invalid refresh token')

        if self.check_role(payload['id'], payload['role']) is None: raise ValueError(f'You still not have {payload['role']} role.')

        new_acc_tok = JWTService().create_token(datetime.now(timezone.utf), payload['id'], payload['role'])
        new_ref_tok = JWTService().create_token(datetime.now(timezone.utf), payload['id'], payload['role'], 'refresh_token')

        return TokensResponse(refresh_token=new_ref_tok, access_token=new_acc_tok)

    def create(self, dto_instance: BaseSchemas, target_dto: type[BaseSchemas], isRegister: bool = True) -> BaseSchemas:
        data = dto_instance.model_dump(exclude_unset=True, exclude_none=True)

        data['password'] = self.hash_password(data['password'])
        data['role_id'] = 1

        dto_instance = UserCreate(**data)
        user = super().create(dto_instance, UserResponse)

        ref_acc_tokens = JWTService().register_tokens(user.id, user.role_id)
        
        return RegisterResponse(**user.model_dump(), **ref_acc_tokens.model_dump())


    def check_if_blocked(self, status: str) -> bool:
        return status == UserStatus.BLOCKED.value

    def hash_password(self, password: str):
        pass_bytes = password.encode('utf-8')
        return bcrypt.hashpw(
            pass_bytes,
            bcrypt.gensalt()
        ).decode('utf-8')

    def login(self, dto: UserLogin):

        user = self.repo.findBy('email', dto.email)
        if user is None: raise ValueError('No user found with this email')

        if not self.check_if_blocked(user.status): raise HTTPException(status_code=401, detail='Your account is blocked')

        inpt_pass = self.hash_password(dto.password)
        if inpt_pass != user.password: raise ValueError('Invalid password')

        new_acces_token = JWTService().create_token(datetime.now(timezone.utc), user.id, user.role)
        return AccessTokenResponse(access_token=new_acces_token)

# class AssignmentService(BaseService):
#     def create(self, dto_instance: BaseSchemas, target_dto: type[BaseSchemas], current_user_id: int) -> BaseSchemas:
#         if current_user_id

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
        stmt = select(func.sum(Transaction.amount)).join(Account.withdrawals).where(Transaction.created_at > today).where(Account.id == account_id)

        total = transaction_amount + (self.db.scalar(stmt) or 0)

        if (account_type == 'current' and total > 5000) or (account_type == 'saving' and total > 1000): return False
        return True
    
class TransactionService(AccountService):
    def create(self, dto_instance: BaseSchemas, target_dto: type[BaseSchemas]) -> BaseSchemas:
        try:
            account_repo = BaseRepository(Account, self.db)
            account = account_repo.find(dto_instance.account_id, [Account.owner])

            if dto_instance.type == 'withdrawal':
                if not self.check_daily_limit(account.id, account.type, dto_instance.amount): raise ValueError("You can't do this transaction, revise your account daily max")

            data = dto_instance.model_dump(
                exclude={'account_id', 'dst_account_id'}
            )

            instance = self.base_type(**data)
            instance = self.repo.create(instance)

            self.save_transaction_type(dto_instance, instance.id, account.id)
            self.db.commit()

            return Mapper.to_dto(instance, target_dto)
        except Exception:
            self.db.rollback()
            raise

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

            instance = repo.create(instance)
        except Exception:
            raise

class JWTService:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls.initialized = False
        return cls._instance

    def __init__(self):
        if not self.initialized:
            self.key = getenv('JWT_KEY').encode()
            self.refresh_token_ttl = int(getenv('REFRESH_TOKEN_TTL'))
            self.access_token_ttl = int(getenv('JWT_TTL'))
            self.algorithm = 'HS256'
            self.initialized = True

    def create_token(self, now, user_id: int, user_role: str, token_type: str = 'access_token'):
        payload = {
            'role': user_role,
            'id': user_id,
            'iat': now,
            'type': token_type,
            'exp': now + timedelta(seconds=self.access_token_ttl if token_type == 'access_token' else self.refresh_token_ttl)
        }

        return jwt.encode(payload, self.key, algorithm=self.algorithm)

    def register_tokens(self, user_id: int, user_role : str) -> TokensResponse:

        now = datetime.now(timezone.utc)
        
        access_token = self.create_token(now, user_id, user_role)
        refresh_token = self.create_token(now, user_id, user_role, 'refresh_token')

        return TokensResponse(access_token=access_token, refresh_token=refresh_token)

    def check_token_validation(self, token: str, expected_type: str = 'access_token') -> dict | None:
        try:
            payload = jwt.decode(token, self.key, algorithms=[self.algorithm], options={'require': ['exp', 'iat', 'id', 'type']})
            if payload['type'] != expected_type: return None
            return payload
        except jwt.InvalidTokenError:
            return None

    def refresh_token(self, token: str) -> TokensResponse:
        payload = self.check_token_validation(token, 'refresh_token')
        if payload is None: raise jwt.InvalidTokenError('Invalid or expired refresh token')
        return self.register_tokens(payload['id'], payload['role'])

class JWTBeaer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super(JWTBeaer, self).__init__(auto_error=auto_error)

    async def __call__(self, request: Request, token: str):
        credentials: HTTPAuthorizationCredentials = await super(JWTBeaer, self).__call__(request)
        if credentials:
            if not credentials.scheme == "Bearer":
                raise HTTPException(status_code=403, detail="Invalid authentication scheme.")
            if not JWTService().check_token_validation(credentials.credentials):
                raise HTTPException(status_code=403, detail="Invalid token or expired token.")
                
            payload = JWTService().check_token_validation(
                credentials.credentials
            )

            if payload is None:
                raise HTTPException(
                    status_code=401,
                    detail="Invalid or expired token"
                )

            return payload
        else:
            raise HTTPException(status_code=403, detail="Invalid authorization code.")

class Permissions:
    def __init__(self, *roles: Roles):
        self.roles = roles

    def __call__(self, payload: dict = Depends(JWTBeaer()), db = Depends(database.get_db)):
        repo = BaseRepository(User, db)
        user = repo.find(payload['id'])

        if user is None: raise HTTPException(status_code=401, detail='User not found')
        if user.role not in self.roles: raise HTTPException(status_code=403, detail='Forbideen')

        return user
    
    def check_permession(self, payload: dict = Depends(JWTBeaer()), *role: Roles):
        id = payload['id']
        user = self.repo.find(id)
        if user is None: raise ValueError('User not found')
        if user.role not in role: raise HTTPException(status_code=401, detail='Permission Denied')
        return user
