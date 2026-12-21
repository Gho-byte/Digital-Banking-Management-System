from fastapi import APIRouter, Depends, HTTPException
from Services.Services import *
from Schemas.Schemas import *
from Models.Models import *
from core.database import database

class BaseController:
    def __init__(self, service, model, create_schema, update_schema, response_schema):
        self.response_schema = response_schema
        self.update_schema = update_schema
        self.service = service
        self.model = model
        self.create_schema = create_schema

    def router(self):
        router = APIRouter()

        @router.post('/')
        def create(dto: self.create_schema, db = Depends(database.get_db)):
            try:
                return self.service(self.model, db).create(dto, self.response_schema)
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @router.get('/')
        def all(db = Depends(database.get_db)):
            try:
                return self.service(self.model, db).all(self.response_schema)
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @router.get('/{id}')
        def find(id: int, db = Depends(database.get_db)):
            try:
                return self.service(self.model, db).find(id, self.response_schema)
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @router.patch('/{id}')
        def update(id: int, dto: self.update_schema, db = Depends(database.get_db)):
            try:
                return self.service(self.model, db).update(id, dto, self.response_schema)
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @router.delete('/{id}')
        def delete(id: int, db = Depends(database.get_db)):
            try:
                return self.service(self.model, db).delete(id)
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        return router


class TransactionController(BaseController):
    def __init__(self):
        service = TransactionService
        model = Transaction
        create_schema = TransactionCreate
        update_schema = TransactionUpdate
        response_schema = TransactionResponse

        super().__init__(service, model, create_schema, update_schema, response_schema)


class AccountController(BaseController):
    def __init__(self):
        service = AccountService
        model = Account
        create_schema = AccountInput
        update_schema = AccountUpdate
        response_schema = AccountResponse

        super().__init__(service, model, create_schema, update_schema, response_schema)


class UserController(BaseController):
    def __init__(self):
        service = BaseService
        model = User
        create_schema = UserCreate
        update_schema = UserUpdate
        response_schema = UserResponse

        super().__init__(service, model, create_schema, update_schema, response_schema)


class RoleController(BaseController):
    def __init__(self):
        service = BaseService
        model = Role
        create_schema = RoleCreate
        update_schema = RoleUpdate
        response_schema = RoleResponse

        super().__init__(service, model, create_schema, update_schema, response_schema)