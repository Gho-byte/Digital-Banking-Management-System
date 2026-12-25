from pydantic import BaseModel, Field, ConfigDict, model_validator
from datetime import datetime
from typing import List
from Models import Models

class RoleCreate(BaseModel):
    name: str

class RoleUpdate(BaseModel):
    name: str | None = None

class RoleResponse(BaseModel):
    name: str

    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    email: str
    password: str = Field(min_length=8)

class UserRegister(UserLogin):
    first_name: str
    last_name: str

class UserCreate(UserRegister):
    role_id: int

class UserUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    password: str | None = Field(min_length=8, default=None)
    # email: str | None = None

class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str
    role_id: int

    model_config = ConfigDict(from_attributes=True)    

# class User(UserCreate):
#     id: int | None = None
#     role_id: int | None = None

class TransactionUser(BaseModel):
    first_name: str
    last_name: str

class AssignmentCreate(BaseModel):
    client_id: int
    manager_id: int

class AssignmentUpdate(BaseModel):
    client_id: int | None = None
    manager_id: int | None = None

class AssignmentResponse(BaseModel):
    client: TransactionUser
    manager: TransactionUser
    assigned_at: datetime

    model_config = ConfigDict(from_attributes=True)

class AccountInput(BaseModel):
    owner_id: int
    type: Models.AccountType

class AccountCreate(AccountInput):
    account_number: str = Field(min_length=32)

class AccountUpdate(BaseModel):
    owner_id: int | None = None
    solde: int | None = Field(default=None, ge=0)
    type: Models.AccountType | None = None

class AccountResponse(BaseModel):
    # owner: TransactionUser
    id: int
    owner_id: int
    account_number: str
    solde: int
    type: Models.AccountType

    model_config = ConfigDict(from_attributes=True)

class TransactionAccount(BaseModel):
    owner: TransactionUser
    account_number: str

class TransactionCreate(BaseModel):
    type: Models.TransactionType
    amount: int = Field(gt=0)
    reason: str | None = None
    account_id: int = Field(gt=0)
    dst_account_id: int | None = Field(gt=0, default=None)

    @model_validator(mode='after')
    def dst_account_id_val(self):
        if self.type == Models.TransactionType.TRANSFER and self.dst_account_id is None:
            raise ValueError('dst_account_id is required when transaction type is transfer')
        return self


class TransactionUpdate(BaseModel):
    type: Models.TransactionType | None = None
    amount: int | None = Field(default=None, gt=0)
    reason: str | None = None

class TransactionResponse(BaseModel):
    id: int
    type: Models.TransactionType
    amount: int = Field(gt=0)
    reason: str | None

    model_config = ConfigDict(from_attributes=True)

class WithdrawalCreate(BaseModel):
    transaction_id: int
    account_id: int

class WithdrawalUpdate(BaseModel):
    transaction_id: int | None = None
    account_id: int | None = None

class WithdrawalResponse(BaseModel):
    transaction: TransactionResponse
    account: TransactionAccount

    model_config = ConfigDict(from_attributes=True)

class DepositCreate(BaseModel):
    transaction_id: int
    account_id: int

class DepositUpdate(BaseModel):
    transaction_id: int | None = None
    account_id: int | None = None

class DipositResponse(BaseModel):
    transaction: TransactionResponse
    account: TransactionAccount

    model_config = ConfigDict(from_attributes=True)

class TransferCreate(BaseModel):
    transaction_id: int
    src_account_id: int
    dst_account_id: int

class TransferUpdate(BaseModel):
    transaction_id: int | None = None
    src_account_id: int | None = None
    dst_account_id: int | None = None

class TransferResponse(BaseModel):
    transaction: TransactionResponse
    stc_account: TransactionAccount
    dst_account: TransactionAccount

    model_config = ConfigDict(from_attributes=True)

class RefreshToken(BaseModel):
    refresh_token: str = Field(min_length=5)

class TokensResponse(RefreshToken):
    access_token : str

class AccessTokenResponse(BaseModel):
    access_token: str

class RegisterResponse(UserResponse, TokensResponse):
    pass
