import pytest
from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine
from dotenv import load_dotenv 
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone, timedelta
import os
from main import app
from database import get_db, Base
from fastapi.testclient import TestClient
from schema import AccountSchema, DriverSchema
from enums import Gender, Role,Verification
load_dotenv()

# r=redis.Redis(host=os.getenv("REDIS_HOST_NAME"),port= 6379)
test_engine=create_engine(os.getenv("TEST_DATABASE_URL"))
Base.metadata.create_all(bind=test_engine)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
def get_test_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()






@pytest.fixture
def test_client():
    app.dependency_overrides[get_db] = get_test_db
    db = TestingSessionLocal()
    client = TestClient(app)
    Base.metadata.create_all(test_engine)
    print("i am a random print")
    testuser1=AccountSchema(name="testuser1",email="testuser1",mobile="9876543210",gender=Gender.MALE,role=Role.USER,created_at=datetime.now(timezone.utc).isoformat())
    testadmin=AccountSchema(name="testadmin",email="testadmin",mobile="9876543211",gender=Gender.MALE,role=Role.ADMIN,created_at=datetime.now(timezone.utc).isoformat())
    testdriver1=AccountSchema(name="testdriver1",email="testdriver1",mobile="9876543212",gender=Gender.MALE,role=Role.USER,created_at=datetime.now(timezone.utc).isoformat())
    db.add(testuser1)
    db.add(testadmin)
    db.add(testdriver1)
    db.commit()
    testdriver=DriverSchema(account_id=testdriver1.id,car_number="random_shit",govt_id="randomshit",Verification_status=Verification.PENDING)
    db.add(testdriver)
    db.commit()



    yield client
    Base.metadata.drop_all(test_engine)
    app.dependency_overrides = {}

@pytest.fixture
def user_login(test_client):
     data={"mobile": "9876543210","otp": "string"}
     response=test_client.post("/login",json=data)
     otp=response.json()
     data2={"mobile": "9876543210","otp": otp}
     resp=test_client.post("/login-verify",json=data2)
     return resp.json()["access_token"]

@pytest.fixture
def admin_login(test_client):
     data={"mobile": "9876543211","otp": "string"}
     response=test_client.post("/login",json=data)
     otp=response.json()
     data2={"mobile": "9876543211","otp": otp}
     resp=test_client.post("/login-verify",json=data2)
     return resp.json()["access_token"]

def test_adminapproval(test_client,admin_login,db_session):
    data={
  "Verification_status": "pending"
}
    header={"Authorization": f"Bearer {admin_login}"}
    driver=db_session.query(DriverSchema).filter(DriverSchema.Verification_status==Verification.PENDING).first()
    
    data={
  "Verification_status": "approved"
}

    response=test_client.patch(f"/admin/drivers/{driver.id}/status",json=data,headers=header)

    assert response.status_code==200



def test_driverrole(test_client,user_login):
    data={
  "car_number": "string",
  "govt_id": "string"
}
    header={"Authorization": f"Bearer {user_login}"}
    response=test_client.post("/driver-reg",json=data,headers=header)
    assert response.status_code==200
    





    

def test_registerverify(test_client):
   data={
  "name": "test_user3",
  "email": "test_user3",
  "mobile": "9876543213",
  "gender": "male"
}
   regis=test_client.post("/register", json=data)
   otp=regis.json()
   data2= {
  "mobile": "9876543213",
  "otp": otp
}
   
   response=test_client.post("/verify-otp",json=data2)
   assert response.status_code==200
   assert "Your profile created" in response.json()

def test_login(test_client):
    data={
  "mobile": "9876543210",
  "otp": "string"}
    response=test_client.post("/login",json=data)
    otp=response.json()
    data1={
  "mobile": "9876543210",
  "otp": otp}
    
    response2=test_client.post("/login-verify",json=data1)
    assert response2.status_code==200
    assert "access_token" in response2.json()










# def test_home():
#     response=client.get("/")
#     assert response.status_code==200
#     assert response.json()=={"message":"hello world "}