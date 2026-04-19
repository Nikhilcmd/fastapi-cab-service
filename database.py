from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine
from dotenv import load_dotenv 
from sqlalchemy.orm import sessionmaker
import os
import redis
load_dotenv()

Base=declarative_base()
r=redis.Redis(host=os.getenv("REDIS_HOST_NAME"),port= 6379)
engine=create_engine(os.getenv("DATABASE_URL"))
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()