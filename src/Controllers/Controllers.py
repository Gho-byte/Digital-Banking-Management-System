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

    def router(self, *roles: Roles, isUserController: bool = False):
        if not roles:
            raise ValueError("At least one role must be specified")

        router = APIRouter()
        permission = Permissions(*roles)

        @router.post(
            '/register' if isUserController else '/',
            dependencies=[] if isUserController else [Depends(permission)]
        )
        def create(dto: self.create_schema, db=Depends(database.get_db)):
            try:
                return self.service(self.model, db).create(
                    dto, self.response_schema
                )
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @router.get('/', dependencies=[Depends(permission)])
        def all(db=Depends(database.get_db)):
            try:
                return self.service(self.model, db).all(self.response_schema)
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @router.get('/{id}', dependencies=[Depends(permission)])
        def find(id: int, db=Depends(database.get_db)):
            try:
                return self.service(self.model, db).find(
                    id, self.response_schema
                )
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @router.patch('/{id}', dependencies=[Depends(permission)])
        def update(id: int, dto: self.update_schema, db=Depends(database.get_db)):
            try:
                return self.service(self.model, db).update(
                    id, dto, self.response_schema
                )
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @router.delete('/{id}', dependencies=[Depends(permission)])
        def delete(id: int, db=Depends(database.get_db)):
            try:
                return self.service(self.model, db).delete(id)
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        if isUserController:

            @router.post('/login')
            def login(dto: UserLogin, db=Depends(database.get_db)):
                return self.service(self.model, db).login(dto)

            @router.post('/refresh_token')
            def refresh_token(dto: RefreshToken, db=Depends(database.get_db)):
                return self.service(self.model, db).refresh(dto)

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
        service = UserService
        model = User
        create_schema = UserRegister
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