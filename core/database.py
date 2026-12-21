from sqlalchemy.orm import sessionmaker, declarative_base, Session
from sqlalchemy import create_engine, select
from contextlib import contextmanager
from dotenv import load_dotenv
from os import getenv
load_dotenv()

class Database():
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls.initialized = False
        return cls._instance

    def __init__(self):
        if not self.initialized:
            db_url = f'postgresql://{getenv('POSTGRES_USER')}:{getenv('POSTGRES_PASSWORD')}@{getenv('POSTGRES_HOST')}:{getenv('POSTGRES_PORT')}/{getenv('POSTGRES_DB')}'
            self.engine = create_engine(db_url)
            self.session = sessionmaker(bind=self.engine)
            self.Base = declarative_base()
    
    # @contextmanager
    def get_db(self) -> Session:
        db = self.session()
        try:
            yield db
        finally:
            db.close()

    def get_Base(self):
        return self.Base

database = Database()
