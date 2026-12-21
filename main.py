from fastapi import FastAPI, Depends, APIRouter
from sys import path
from src import *
from core.database import database

from Models import Models
from Repository import BaseRepository
from Services import Services
from Schemas import Schemas
from Mapper.Mapper import Mapper
from Controllers.Controllers import *

app = FastAPI()

app.include_router(
    TransactionController().router(),
    prefix='/transactions',
    tags=['Transaction']
)

app.include_router(
    router=AccountController().router(),
    prefix='/accounts',
    tags=['Account']
)

app.include_router(
    router=UserController().router(),
    prefix='/users',
    tags=['User']
)

app.include_router(
    router=RoleController().router(),
    prefix='/roles',
    tags=['Role']
)