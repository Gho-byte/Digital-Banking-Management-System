import sys
from fastapi import Depends
import hashlib
sys.path.append('/home/mohamed/Documents/Github/Gho-byte/Digital-Banking-Management-System/core')
sys.path.append('../Schemas')
from database import database
import Schemas

class UserService:
    def register(user: Schemas.UserCreate, db = Depends(database.get_db)):
        try:
            user.password = hashlib.sha512(user.password.encode('utf-8')).hexdigest()
            role_id = db.sele
        except Exception:
            