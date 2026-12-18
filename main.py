from fastapi import FastAPI, Depends
from sys import path
from src import *
from core.database import database

from Models import Models
from Repository import BaseRepository
from Services import Services
from Schemas import Schemas
from Mapper.Mapper import Mapper

app = FastAPI()

@app.get('/api/check')
def hello():
    return {'message': 'Hello World'}

@app.get('/api/role')
def get_roles(db = Depends(database.get_db)):
    repo = BaseRepository.BaseRepository(Models.Role, db)
    return [Mapper.to_dto(role, Schemas.RoleResponse) for role in repo.all()]

@app.post('/api/role')
def create_role(role: Schemas.RoleCreate, db = Depends(database.get_db)):
    repo = BaseRepository.BaseRepository(Models.Role, db)
    role_model = Mapper.to_model(role, Models.Role)
    role_model = repo.create(role_model)
    return role_model


@app.post('/api/user')
def create_user(user: Schemas.UserCreate, db = Depends(database.get_db)):

    role_id = 1
    user_data = user.model_dump(exclude_none=True, exclude_unset=True)
    user_data['role_id'] = role_id
    user = Schemas.User(**user_data)
    repo = BaseRepository.BaseRepository(Models.User, db)
    user_model = Mapper.to_model(user, Models.UserRes)
    user_model = repo.create(user_model)
    return user_model