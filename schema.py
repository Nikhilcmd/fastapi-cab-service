from database import Base
from sqlalchemy import Column, String, Integer, DECIMAL, Enum, DateTime, ForeignKey, Boolean
from enums import Gender, Role, Verification, status
class AccountSchema(Base):
    __tablename__="Account_table"
    id= Column(Integer,primary_key=True, index=True)
    name= Column(String(50))
    email= Column(String(50), unique=True)
    mobile=Column(String(255), unique=True) 
    gender= Column(Enum(Gender))
    role=  Column(Enum(Role),default=Role.USER)
    created_at= Column(DateTime)


class DriverSchema(Base):
    __tablename__="Driver_table"
    id= Column(Integer,primary_key=True)
    account_id=Column(ForeignKey(AccountSchema.id))
    car_number=Column(String(50))
    govt_id=Column(String(50))
    Verification_status=Column(Enum(Verification))

class RideSchema(Base):
    __tablename__="Ride_table"
    id= Column(Integer,primary_key=True)
    user_id=Column(ForeignKey(AccountSchema.id))
    driver_id=Column(ForeignKey(AccountSchema.id))
    source= Column(String(300))
    destination=Column(String(300))
    price=Column(DECIMAL)
    status=Column(Enum(status))
    requested_at=Column(DateTime)
    accepted_at=Column(DateTime)
    started_at=Column(DateTime)
    completed_at=Column(DateTime)
    cancelled_at=Column(DateTime)

class OtpSchema(Base):
    __tablename__="Otp_table"
    id= Column(Integer,primary_key=True)
    account_id =Column(ForeignKey(AccountSchema.id))
    otphash=Column(String(50))
    expiry=Column(DateTime)
    used=Column(Boolean)