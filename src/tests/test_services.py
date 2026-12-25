from Services.Services import *
from Schemas.Schemas import *
from Mapper.Mapper import Mapper
import pytest

import uuid
import pytest

from Services.Services import *
from Schemas.Schemas import *


@pytest.fixture
def user_service(db_session, monkeypatch):
    monkeypatch.setattr(
        JWTService,
        "register_tokens",
        lambda self, user_id, role_id: TokensResponse(
            access_token="test_access",
            refresh_token="test_refresh"
        )
    )

    return UserService(User, db_session)


@pytest.fixture
def user_data():
    return UserCreate(
        first_name="Mohamed",
        last_name="Test",
        email=f"{uuid.uuid4().hex}@gmail.com",
        password="12345678",
        role_id=1
    )


def test_create_user(user_service, user_data):
    result = user_service.create(user_data, UserResponse)

    assert isinstance(result, RegisterResponse)
    assert result.id is not None
    assert result.email == user_data.email


def test_get_all_users(user_service, user_data):
    user_service.create(user_data, UserResponse)

    result = user_service.all(UserResponse)

    assert len(result) >= 1
    assert any(user.email == user_data.email for user in result)


def test_get_user(user_service, user_data):
    created = user_service.create(user_data, UserResponse)

    result = user_service.find(created.id, UserResponse)

    assert isinstance(result, UserResponse)
    assert result.id == created.id


def test_update_user(user_service, user_data):
    created = user_service.create(user_data, UserResponse)

    updated = user_service.update(
        created.id,
        UserUpdate(first_name="Updated"),
        UserResponse
    )

    assert updated.id == created.id
    assert updated.first_name == "Updated"


def test_delete_user(user_service, user_data):
    created = user_service.create(user_data, UserResponse)

    user_service.delete(created.id)

    assert user_service.repo.find(created.id) is None

@pytest.fixture
def account_id(db_session):
    account = Account(
        owner_id=1,
        account_number='hdgprqhmlhqty_if5R2Tj',
        solde=0,
        type='current',
        status='activated'
    )

    db_session.add(account)
    db_session.commit()
    db_session.refresh(account)

    return account.id

@pytest.fixture
def transaction_service(db_session):
    return TransactionService(Transaction, db_session)


@pytest.fixture
def transaction_data(account_id):
    return TransactionCreate(
        type="withdrawal",
        amount=10,
        account_id=account_id
    )


def test_create_transaction(
    transaction_service,
    transaction_data
):
    result = transaction_service.create(
        transaction_data,
        TransactionResponse
    )

    assert isinstance(result, TransactionResponse)
    assert result.id is not None
    assert result.amount == 10


def test_get_all_transactions(
    transaction_service,
    transaction_data
):
    transaction_service.create(
        transaction_data,
        TransactionResponse
    )

    result = transaction_service.all(TransactionResponse)

    assert len(result) >= 1


def test_get_transaction(
    transaction_service,
    transaction_data
):
    created = transaction_service.create(
        transaction_data,
        TransactionResponse
    )

    result = transaction_service.find(
        created.id,
        TransactionResponse
    )

    assert isinstance(result, TransactionResponse)
    assert result.id == created.id


def test_update_transaction(
    transaction_service,
    transaction_data
):
    created = transaction_service.create(
        transaction_data,
        TransactionResponse
    )

    updated = transaction_service.update(
        created.id,
        TransactionUpdate(amount=20),
        TransactionResponse
    )

    assert updated.id == created.id
    assert updated.amount == 20


def test_delete_transaction(
    transaction_service,
    transaction_data
):
    created = transaction_service.create(
        transaction_data,
        TransactionResponse
    )

    transaction_service.delete(created.id)

    assert transaction_service.repo.find(created.id) is None