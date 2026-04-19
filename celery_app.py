from celery import Celery
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv
from database import engine
from schema import DriverSchema
load_dotenv()
# app=Celery('cab',broker=f"redis://{os.getenv('REDIS_HOST_NAME')}:6379/0")
print(os.getenv("REDIS_URL"))
app=Celery('cab',broker=os.getenv("REDIS_URL"))

@app.task
def delete_id(id):
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        entry_driver=db.query(DriverSchema).filter(DriverSchema.id==id).one()
        db.delete(entry_driver)
        db.commit()
    
    finally:
        db.close()
