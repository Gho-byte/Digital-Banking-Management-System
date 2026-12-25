from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
Base = declarative_base()
from enum import StrEnum

# Enums
class Roles(StrEnum):
    USER = 'user'
    ADMIN = 'admin'
    MANAGER = 'manager'

class UserStatus(StrEnum):
    ACTIVATED = 'activated'
    BLOCKED = 'blocked'

class AccountType(StrEnum):
    CURRENT = 'current'
    SAVING = 'saving'

class AccountStatus(StrEnum):
    ACTIVATED = 'activated'
    BLOCKED = 'blocked'

class TransactionType(StrEnum):
    WITHDRAWAL = 'withdrawal'
    TRANSFER = 'transfer'
    DEPOSIT = 'deposit'

# Models
class BaseModel(Base):
    __abstract__ = True # katgol l sqlalchemy maykriyix table f db

    id = Column(Integer, primary_key=True, index=True, nullable=False)

    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=True)

class Role(BaseModel):
    __tablename__ = 'roles'
    
    
    name = Column(String, nullable=False)

    users = relationship('User', back_populates='role', cascade='all, delete-orphan')

class User(BaseModel):
    __tablename__ = 'users'

    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    status = Column(String, default=UserStatus.ACTIVATED.value)
    role_id = Column(Integer, ForeignKey('roles.id'), nullable=False)

    role = relationship('Role', back_populates='users')
    assignment = relationship('Assignment', back_populates='client', foreign_keys='Assignment.client_id')
    assignments = relationship('Assignment', back_populates='manager', foreign_keys='Assignment.manager_id')
    account = relationship('Account', back_populates='owner')

class Assignment(BaseModel):
    __tablename__ = 'assignments'

    client_id = Column(Integer, ForeignKey('users.id'), nullable=False, unique=True)
    manager_id = Column(Integer, ForeignKey('users.id'), nullable=False)

    client = relationship('User', back_populates='assignment', foreign_keys=[client_id]) # back_populates k tpointi 3la smay the relation f table lakhr
    manager = relationship('User', back_populates='assignments', foreign_keys=[manager_id])

class Account(BaseModel):
    __tablename__ = 'accounts'

    owner_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    account_number = Column(String(128), nullable=False, unique=True)
    solde = Column(Integer, nullable=False, default=0)
    type = Column(String, nullable=False, default=AccountType.CURRENT.value)
    status = Column(String, nullable=False, default=AccountStatus.ACTIVATED.value)

    owner = relationship('User', back_populates='account')
    withdrawals = relationship('Withdrawal', back_populates='account')
    diposits = relationship('Deposit', back_populates='account')

    src_transfers = relationship('Transfer', back_populates='src_account', foreign_keys='Transfer.src_account_id')
    dst_transfers = relationship('Transfer', back_populates='dst_account', foreign_keys='Transfer.dst_account_id')

class Transaction(BaseModel):
    __tablename__ = 'transactions'

    type = Column(String, nullable=False, default=TransactionType.WITHDRAWAL.value)
    amount = Column(Integer, nullable=False)
    reason = Column(String, nullable=True)

    __table_args__ = (
        CheckConstraint('amount > 0', name='check_transaction_amount_positive'),
    )

    withdrawal = relationship('Withdrawal', back_populates='transaction', cascade='all, delete-orphan')
    diposit = relationship('Deposit', back_populates='transaction', cascade='all, delete-orphan')
    transfer = relationship('Transfer', back_populates='transaction', cascade='all, delete-orphan')

class Withdrawal(BaseModel):
    __tablename__ = 'withdrawals'

    transaction_id = Column(Integer, ForeignKey('transactions.id'), nullable=False)
    account_id = Column(Integer, ForeignKey('accounts.id'), nullable=False)

    transaction = relationship('Transaction', back_populates='withdrawal')
    account = relationship('Account', back_populates='withdrawals')

class Transfer(BaseModel):
    __tablename__ = 'transfers'

    transaction_id = Column(Integer, ForeignKey('transactions.id'), nullable=False)
    src_account_id = Column(Integer, ForeignKey('accounts.id'), nullable=False)
    dst_account_id = Column(Integer, ForeignKey('accounts.id'), nullable=False)

    __table_args__ = (
        CheckConstraint('src_account_id != dst_account_id', name='check_dst_src_account_are_not_same'),
    )

    transaction = relationship('Transaction', back_populates='transfer')
    dst_account = relationship('Account', back_populates='dst_transfers', foreign_keys=[dst_account_id])
    src_account = relationship('Account', back_populates='src_transfers', foreign_keys=[src_account_id])

class Deposit(BaseModel):
    __tablename__ = 'deposits'

    transaction_id = Column(Integer, ForeignKey('transactions.id'), nullable=False)
    account_id = Column(Integer, ForeignKey('accounts.id'), nullable=False)

    transaction = relationship('Transaction', back_populates='diposit')
    account = relationship('Account', back_populates='diposits')