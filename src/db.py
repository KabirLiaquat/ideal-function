from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

Base = declarative_base()

def make_engine(db_path: str):
    return create_engine(f"sqlite:///{db_path}", echo=False, future=True)

def make_session(engine):
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)()
