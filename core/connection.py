import sys ; sys.path.append('/home/mohamed/Documents/Github/Gho-byte/Digital-Banking-Management-System/src/Models')
from sqlalchemy import select
from Models import User, database
import sys

with database.get_db() as session:
    stmt = select(User)
    print(session.scalars(stmt).all())




