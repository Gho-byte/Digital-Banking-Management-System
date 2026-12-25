from fastapi import FastAPI, Depends, APIRouter, Request
from sys import path
from src import *
from core.database import database

from Models import Models
from Repository import BaseRepository
from Services import Services
from Schemas import Schemas
from Mapper.Mapper import Mapper
from Controllers.Controllers import *

# async def hasJWT(request: Request, call_next, db = Depends(database.get_db)):
#     token = request.headers('Authrorization')
#     scheme, _, token = token.split(' ')
#     if scheme.lower() != 'bearer' or not token: raise HTTPException(status_code=401, detail="Invalid authorization header")

#     JWT_Service = JWT_Service(db)
    
#     if JWT_Service.check_token_validation(token) is None: raise ValueError('Invalid or expired refresh token')

#     return await call_next()

app = FastAPI()

app.include_router(
    TransactionController().router(Roles.USER),
    prefix='/transactions',
    tags=['Transaction'],
    # dependencies=[Depends(Permissions(Roles.USER))]
)

app.include_router(
    router=AccountController().router(Roles.MANAGER),
    prefix='/accounts',
    tags=['Account'],
    # dependencies=[Depends(Permissions(Roles.MANAGER))]
)

app.include_router(
    router=UserController().router(Roles.ADMIN, isUserController=True),
    prefix='/users',
    tags=['User'],
)

app.include_router(
    router=RoleController().router(Roles.ADMIN),
    prefix='/roles',
    tags=['Role'],
    # dependencies=[Depends(Permissions(Roles.ADMIN))]
)